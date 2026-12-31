"""Tests for commit workloads, actual on-disk checks and recorded samples."""

from copy import deepcopy
from dataclasses import replace
import os
from xml.etree import ElementTree
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import commit_cases as jobs
import commits
import plot
import run


def paired(x, y):
    result = []
    for i, (a, b) in enumerate(zip(x, y)):
        result.append({
            "phase": "measurement", "order": list(commits.LABELS[::1 if i % 2 else -1]),
            "samples": {"sqlite3": {"ns": a}, "blood-sqlite": {"ns": b}},
        })
    return result


class CommitStatistics(unittest.TestCase):
    def test_reproducible_balanced_order_for_every_case_and_phase(self):
        names = ["one", "two", "three"]
        order = list(commits.schedule(names, 91, 4, 24))
        self.assertEqual(order, list(commits.schedule(names, 91, 4, 24)))
        self.assertNotEqual(order, list(commits.schedule(names, 92, 4, 24)))
        for start in range(0, len(order), len(names) * 2):
            block = order[start:start + len(names) * 2]
            self.assertCountEqual([name for name, _ in block[::2]], names)
            for position, ((name, first), (other, second)) in enumerate(
                    zip(block[::2], block[1::2]), 1):
                self.assertEqual(name, other)
                self.assertEqual(first["position"], position)
                self.assertEqual(first["order"], second["order"][::-1])
        for name in names:
            for phase, count in (("warmup", 4), ("measurement", 24)):
                subset = [p for n, p in order if n == name and p["phase"] == phase]
                self.assertEqual([p["pair"] for p in subset], list(range(1, count + 1)))
                for a, b in zip(subset[::2], subset[1::2]):
                    self.assertEqual(a["order"], b["order"][::-1])
                    self.assertEqual(a["position"], b["position"])

    def test_bootstrap_keeps_the_pair_and_excludes_warmups(self):
        series = list(range(1, 25))
        samples = [{"phase": "warmup"}] + paired([2 * v for v in series], series)
        result = commits.summarize(samples, 19, "proportional")
        self.assertEqual(result["ci95"], [2, 2])
        self.assertEqual(result["timings"]["blood-sqlite"]["p95_ns"], 23)
        self.assertEqual(result["blood_faster"], 24)
        self.assertIn("long tail", result["flags"])

    def test_order_effect_and_disagreement_are_visible(self):
        samples = paired([200, 50] * 12, [100] * 24)
        result = commits.summarize(samples, 19, "order")
        self.assertIn("order split", result["flags"])
        self.assertEqual(result["ci95"], [1.25, 1.25])
        x = [1] * 6 + [100] * 6 + [200] * 8
        y = [2] * 6 + [101] * 6 + [50] * 8
        result = commits.summarize(paired(x, y), 19, "conflict")
        self.assertIn("opposite majority", result["flags"])
        self.assertIn("CI includes 1", result["flags"])
        self.assertEqual(result["blood_slower"], 12)
        self.assertEqual(result["sqlite_over_blood"], 2)

    def test_plan_has_matched_controls_and_no_timed_pragmas(self):
        fixtures, cases = jobs.plan(31)
        named = {c.name: c for c in cases}
        self.assertEqual(len(named), 30)
        self.assertEqual({f.page_size for f in fixtures.values()}, {1024, 4096, 8192, 16384})
        self.assertGreater(max(f.rows for f in fixtures.values()), 100000)
        self.assertTrue(all(b"pragma" not in c.script.lower() for c in cases))
        for op in ("point", "batch", "autocommit", "by-lane", "mixed", "batch-32", "autocommit-32"):
            self.assertEqual(named["plain/" + op].script, named["queue/" + op].script)
        for op in ("index-fixed", "index-wide"):
            self.assertEqual(named["wide-page/" + op].script, named["queue/" + op].script)
        for fixture in ("plain", "queue"):
            for suffix, count in (("", 5), ("-32", 32)):
                batch = named[f"{fixture}/batch{suffix}"]
                auto = named[f"{fixture}/autocommit{suffix}"]
                self.assertEqual(batch.script, b"BEGIN;\n" + auto.script + b"COMMIT;\n")
                self.assertEqual(batch.state, auto.state)
                self.assertEqual(len(set(auto.script.splitlines())), count)
                self.assertEqual(auto.actions, dict(inserted=0, deleted=0, updated=count, commits=count))
                self.assertEqual(batch.actions, dict(auto.actions, commits=1))
        self.assertNotEqual(jobs.plan(31, True)[0], jobs.plan(32, True)[0])

    def test_published_commit_results(self):
        root = Path(__file__).with_name("results")
        path = root / "commits-m4-pro.json"
        main = commits.read_report(root / "upstream-m4-pro.json")
        report = commits.read_report(path)
        self.assertEqual(report["kind"], "disk-commits")
        self.assertEqual(len(report["cases"]), 30)
        self.assertEqual(report["config"]["measurement_pairs"], 40)
        self.assertEqual(report["config"]["warmup_pairs"], 4)
        self.assertEqual(report["source"], main["source"])
        self.assertEqual(report["blood_compiler"], main["blood_compiler"])
        self.assertEqual(report["engines"], main["sections"][0]["engines"])
        self.assertEqual(report["scripts"], commits.sources())
        self.assertEqual(commits.markdown(report), path.with_suffix(".md").read_text(encoding="utf-8"))
        chart = plot.render(report)
        self.assertEqual(chart, path.with_suffix(".svg").read_text(encoding="utf-8"))
        dots = ElementTree.fromstring(chart).findall(".//{http://www.w3.org/2000/svg}circle")
        self.assertEqual(len(dots), len(report["cases"]))
        results = {case["name"]: case["summary"] for case in report["cases"]}
        lower = sum(s["sqlite_over_blood"] > 1 for s in results.values())
        for readme in [root / "README.md", root.parents[1] / "README.md"]:
            summary = readme.read_text(encoding="utf-8")
            self.assertIn(f"{lower} of {len(results)}", summary)
            for name in ("plain/autocommit-32", "plain/batch-32", "queue/autocommit-32",
                         "queue/batch-32", "new/indexed", "archive/point"):
                case = results[name]
                a, b = [case["timings"][key]["median_ns"] / 1e6 for key in commits.LABELS]
                low, high = case["ci95"]
                self.assertIn(
                    f"| {a:.3f} | {b:.3f} | {a / b:.2f}× | {low:.3f} to {high:.3f} |", summary
                )


@unittest.skipUnless(shutil.which("sqlite3"), "requires a native SQLite CLI")
class CommitChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        cls.ref = run.Engine("sqlite3", run.executable("sqlite3"), True)
        cls.specs, cls.cases = jobs.plan(11, True)
        cls.prepared = commits.fixtures(cls.ref, cls.specs, cls.root, 10)
        cls.engines = {cls.ref.label: cls.ref}

    def test_readback_checks_bytes_past_a_nul(self):
        path = self.root / "plain" / commits.DATABASE
        with TemporaryDirectory() as copy:
            target = Path(copy) / path.name
            shutil.copyfile(path, target)
            run.invoke(self.ref, target.name, b"UPDATE jobs SET note=note||char(0) WHERE id=1;",
                       target.parent, 10, "damage")
            with self.assertRaisesRegex(run.BenchmarkError, "ordered rows differ"):
                commits.audit(self.ref, target, self.specs["plain"].state, 10, "damaged")

    def test_same_final_values_with_coalesced_commits_fail(self):
        auto = next(c for c in self.cases if c.name == "plain/autocommit")
        changed = replace(auto, script=b"BEGIN;\n" + auto.script + b"COMMIT;\n")
        with self.assertRaisesRegex(run.BenchmarkError, "commit count"):
            commits.execute_pair(changed, [self.ref.label], self.engines,
                                 self.prepared, self.root, 10)

    def test_sustained_updates_require_one_or_32_commits_on_native_files(self):
        for fixture in self.specs.values():
            rows = jobs.generated_rows(11, fixture.rows)
            for operation, counter in (("batch-32", 2), ("autocommit-32", 33)):
                case = jobs.edit(11, fixture, rows, operation)
                result = commits.execute_pair(case, [self.ref.label], self.engines,
                                              self.prepared, self.root, 10)
                self.assertEqual(result[self.ref.label]["image"]["counter"], counter)

    def test_pair_launch_order_precedes_both_audits(self):
        case = self.cases[0]
        order = list(reversed(commits.LABELS))
        engines = {label: run.Engine(label, self.ref.executable, True) for label in order}
        with patch.object(run, "invoke", wraps=run.invoke) as invoke:
            commits.execute_pair(case, order, engines, self.prepared, self.root, 10)
        self.assertEqual(
            [(call.args[0].label, call.args[2]) for call in invoke.call_args_list],
            [(label, case.script) for label in order] + [(self.ref.label, jobs.AUDIT_SQL)] * 2,
        )

    def sample_report(self):
        # Use native file observations and synthetic paired durations for verifier tests.
        sqlite = run.engine_identity(self.ref, self.root, 10, identify_sqlite=True)
        report = {
            "kind": "commit-smoke", "format": commits.FORMAT,
            "source": {"git_revision": None, "working_tree_dirty": None},
            "started_at_utc": "2025-01-01T00:00:00+00:00", "scripts": commits.sources(),
            "blood_compiler": None, "blood_version": "1.0",
            "environment": {"os": "Test", "kernel_release": None, "architecture": "arm64",
                            "logical_cpus": 2, "python_version": "3.8"},
            "engines": [sqlite, {"label": "blood-sqlite", "executable_sha256": "a" * 64}],
            "arguments": {"sqlite3": ["-batch", "-bail", "-init", os.devnull, commits.DATABASE],
                          "blood-sqlite": [commits.DATABASE]},
            "sqlite_defaults": commits.sqlite_defaults(self.ref, self.root, 10),
            "fixtures": deepcopy(self.prepared),
            "config": {"seed": 11, "timeout": 10, "clock": "perf_counter_ns",
                       "measurement_pairs": 20, "warmup_pairs": 2,
                       "audit": run.describe_sql(jobs.AUDIT_SQL), "workload_version": jobs.VERSION,
                       "bootstrap_draws": commits.DRAWS},
        }
        observations = {}
        series = {}
        for case in self.cases:
            result = commits.execute_pair(case, [self.ref.label], self.engines,
                                          self.prepared, self.root, 10)
            observations[case.name] = result[self.ref.label]
            series[case.name] = []
        for name, p in commits.schedule(series, 11, 2, 20):
            p["samples"] = {key: dict(observations[name], ns=p["pair"] * 100)
                            for key in commits.LABELS}
            series[name].append(p)
        report["cases"] = [
            {**c.description(), "pairs": series[c.name],
             "summary": commits.summarize(series[c.name], 11, c.name)} for c in self.cases
        ]
        report["payload_sha256"] = run.payload_sha256(report)
        return report

    def test_replay_works_without_published_reports(self):
        report = self.sample_report()
        commits.replay(report, commits.verify_report(report), self.ref.executable)
        self.assertIn("0/20/0", commits.markdown(report))
        self.assertIn("smoke test", commits.markdown(report))
        report["cases"][0]["pairs"].pop()
        with self.assertRaisesRegex(run.BenchmarkError, "checksum"):
            commits.verify_report(report)

    def test_resealed_metadata_and_result_corruption_are_rejected(self):
        original = self.sample_report()
        for fields, value in (
            (("kind",), "disk-commits"),
            (("config", "measurement_pairs"), 18),
            (("config", "warmup_pairs"), 3),
            (("config", "workload_version"), 1),
            (("arguments", "blood-sqlite"), ["--sync", "full", "data.sqlite"]),
            (("fixtures", "queue", "image", "page_size"), 4096),
            (("cases", 0, "sql", "sha256"), "a" * 64),
            (("cases", 0, "summary", "ci95"), [0, 0]),
            (("cases", 0, "actions", "commits"), True),
            (("cases", 0, "pairs", 0, "pair"), True),
            (("cases", 0, "pairs", 0, "position"), 123),
            (("cases", 0, "pairs", 3, "order"), ["sqlite3", "sqlite3"]),
            (("cases", 0, "pairs", 0, "samples", "sqlite3", "integrity"), "bad"),
            (("cases", 0, "pairs", 2, "samples", "blood-sqlite", "ns"), 0),
            (("cases", 0, "pairs", 2, "samples", "blood-sqlite", "state_sha256"), "0" * 64),
            (("cases", 0, "pairs", 2, "samples", "sqlite3", "image", "counter"), 0),
            (("cases", 1, "pairs", 2, "samples", "sqlite3", "input_sha256"), None),
        ):
            with self.subTest(path=fields):
                report = deepcopy(original)
                target = report
                for key in fields[:-1]:
                    target = target[key]
                target[fields[-1]] = value
                report["payload_sha256"] = run.payload_sha256(report)
                with self.assertRaises(run.BenchmarkError):
                    commits.verify_report(report)


if __name__ == "__main__":
    unittest.main()

"""Compare text JSON syntax, storage classes and query results with the SQLite CLI."""

from itertools import zip_longest
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
BLOOD = os.environ.get("BLOOD_SQLITE", str(ROOT / "build" / "blood-sqlite"))
SQLITE = shutil.which(os.environ.get("SQLITE3", "sqlite3"))


def literal(text):
    return "'" + text.replace("'", "''") + "'"


def run(command, statements):
    return subprocess.run(
        [*command, ":memory:"],
        input=(";\n".join(statements) + ";\n").encode(),
        timeout=20,
        capture_output=True,
        check=False,
    )


@unittest.skipUnless(SQLITE, "requires the native SQLite CLI")
class JsonSQL(unittest.TestCase):
    sqlite = (SQLITE, "-batch", "-bail", "-init", os.devnull)

    def compare(self, expressions):
        # Hex keeps embedded NULs and newlines visible while typeof distinguishes SQL NULL.
        statements = [f"SELECT typeof({expr}), hex({expr})" for expr in expressions]
        expected = run(self.sqlite, statements)
        actual = run((BLOOD,), statements)
        self.assertEqual(expected.returncode, 0, expected.stderr)
        self.assertEqual(actual.returncode, 0, actual.stderr)
        pairs = zip_longest(expected.stdout.splitlines(), actual.stdout.splitlines())
        for i, (reference, observed) in enumerate(pairs):
            if reference != observed:
                sql = statements[i] if i < len(statements) else "unexpected output"
                self.fail(
                    f"{sql}\nSQLite returned {reference!r}\nBlood returned {observed!r}"
                )

    def test_paths_and_storage_classes(self):
        doc = literal(
            r' { "k" : [ 42, -7.25, true, false, null, "a\u0000b", "\ud83d\udc33",'
            r' {"deep":[1,2]} ], "a.b" : 9, "k": 55, "a\"b": 2, "": 1, "\u00e9":3 } '
        )
        expressions = [
            f"json({doc})",
            f"json_extract({doc},'$.k[0]','$.k[#-1]','$.k[2]','$.missing')",
            f"json_extract({doc},NULL,'$')",
            f"json_extract({doc})",
            f"json_array_length({doc})",
            f"json_type({doc})",
            "typeof(json_extract('9223372036854775808','$'))",
            "json_extract('9223372036854775808','$') = 9.223372036854776e18",
            "json_type('9223372036854775808')",
            "json_extract('1e999','$')",
            "json_valid(NULL)",
            "json_type(NULL)",
            "json_extract(NULL,'$')",
            "json_extract('[1]',NULL)",
            "json_array_length(NULL)",
        ]
        paths = (
            "$",
            "$.k",
            "$.missing",
            "$.k[999]",
            "$.k[#]",
            "$.k[#-0]",
            "$.k[#-1].deep[1]",
            "$.k[01]",
            "$.k[0].missing",
            '$."a.b"',
            '$.""',
            "$.é",
            r'$."\u00e9"',
            *(f"$.k[{i}]" for i in range(8)),
        )
        for path in map(literal, paths):
            for fn in ("json_type", "json_array_length", "json_extract"):
                expressions.append(f"{fn}({doc},{path})")
            expressions.extend((f"{doc} -> {path}", f"{doc} ->> {path}"))
        self.compare(expressions)

    def test_constructors_and_direct_nesting(self):
        self.compare(
            [
                "json_array()",
                "json_object()",
                "json_array(1, -2.5, NULL, TRUE, FALSE, '01','雪','🐳')",
                "json_quote(char(0,1,8,9,10,11,12,13,31,32,34,47,92,127))",
                "json_quote(NULL)",
                "json_quote(2.5)",
                "json_quote(json_array('a',1))",
                "json_object('k',1,'k',2,'quoted\"label',NULL)",
                "json_object('a','[1]','b',json('[1]'),'c',json_quote('abc'))",
                "json_array(json_object('x',NULL),json_array(1),json_array())",
                """json_array(json_extract('["[1]"]','$[0]'), json_extract('[[1]]','$[0]'))""",
                "json_array(json_extract('[1,null]','$[0]','$[1]'))",
                """json_array('{"a":[1]}' -> 'a','{"a":[1]}' ->> 'a')""",
                """'{"a.b":42}' ->> 'a.b'""",
                """'{"items":[{"n":2}]}' -> 'items' -> 0 ->> 'n'""",
                "'[true,2]' ->> 0",
                "'[true,2]' -> '[1]'",
                "'[null]' -> 0",
                "'[null]' ->> 0",
            ]
        )

    def check_feature(self, probe, cases):
        # SQLite 3.45 returns NULL for these forms. Always check Blood independently.
        actual = run((BLOOD,), [f"SELECT quote({expr})" for expr, _ in cases])
        self.assertEqual(actual.returncode, 0, actual.stderr)
        self.assertEqual(
            actual.stdout.splitlines(), [expected for _, expected in cases]
        )
        feature = run(self.sqlite, [f"SELECT ({probe}) IS NOT NULL"])
        self.assertEqual(feature.returncode, 0, feature.stderr)
        self.assertIn(feature.stdout, (b"0\n", b"1\n"))
        if feature.stdout == b"1\n":
            self.compare(expr for expr, _ in cases)

    def test_negative_operator_indexes(self):
        self.check_feature(
            "'[1]' ->> -1",
            [
                ("'[true,2]' ->> -1", b"2"),
                ("'[true,2]' -> -2", b"'true'"),
                ("'[true,2]' ->> -3", b"NULL"),
            ],
        )

    def test_quoted_key_with_escaped_quote(self):
        doc = literal(r'{"a\"b":2}')
        path = literal(r'$."a\"b"')
        self.check_feature(
            f"json_extract({doc},{path})",
            [
                (f"json_type({doc},{path})", b"'integer'"),
                (f"json_array_length({doc},{path})", b"0"),
                (f"json_extract({doc},{path})", b"2"),
                (f"{doc} -> {path}", b"'2'"),
                (f"{doc} ->> {path}", b"2"),
            ],
        )

    def test_generated_documents(self):
        rng = random.Random(9173)
        expressions = []
        atoms = [None, True, False, "", "漢字", '"q"\\', "🍐", "a\nb\tc", "a'b"]
        for i in range(100):
            values = [
                rng.choice(
                    atoms + [rng.randrange(-100000, 100000), rng.randrange(1000) / 4]
                )
                for _ in range(rng.randrange(1, 12))
            ]
            doc = {"values": values, "nested": {"copy": values}, "id": i}
            payload = literal(json.dumps(doc, ensure_ascii=i % 2 == 0, indent=1))
            offset = rng.randrange(len(values))
            expressions.extend(
                [
                    f"json_valid({payload})",
                    f"json({payload})",
                    f"json_array_length({payload},'$.values')",
                    f"json_extract({payload},'$.values[{offset}]')",
                    f"json_extract({payload},'$.nested.copy[#-1]','$.id','$.unknown')",
                    f"{payload} -> 'nested' -> 'copy' ->> {offset}",
                ]
            )
        self.compare(expressions)

    def test_invalid_documents_and_limits(self):
        cases = [
            "",
            " ",
            "nul",
            "TRUE",
            "[",
            "[1,]",
            "[1 2]",
            '{"x":}',
            "{a:1}",
            '{"k":2,}',
            '{"k" 2}',
            r'"\z"',
            r'"\u123"',
            r'"\udxxa"',
            '"line\nbreak"',
            "01",
            ".5",
            "+1",
            "-",
            "1.",
            "1e",
            "1e-",
            "1 false",
            "/*comment*/[]",
            "NaN",
            "Infinity",
            "[" * 1001 + "0" + "]" * 1001,
        ]
        self.compare(f"json_valid({literal(text)})" for text in cases)
        for expr in (
            "json('[')",
            "json_type('!')",
            "json_extract('[]','$[-1]')",
            "json_array_length('[]','wrong')",
            "json_object('a')",
            "json_object(42,1)",
            "json_array(x'ff')",
            "json_quote(x'ff')",
        ):
            with self.subTest(expr=expr):
                for cli in (self.sqlite, (BLOOD,)):
                    result = run(cli, [f"SELECT {expr}"])
                    self.assertGreater(result.returncode, 0)
                    self.assertNotIn(b"trap", result.stderr.lower())


if __name__ == "__main__":
    unittest.main()

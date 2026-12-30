"""Check deterministic date and time SQL functions against native SQLite."""

import calendar
from itertools import zip_longest
import os
from pathlib import Path
import random
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
BLOOD = os.environ.get("BLOOD_SQLITE", str(ROOT / "build" / "blood-sqlite"))
SQLITE = shutil.which(os.environ.get("SQLITE3", "sqlite3"))


def run(command, statements):
    script = ";\n".join(statements) + ";\n"
    return subprocess.run(
        [*command, ":memory:"],
        input=script.encode("utf-8"),
        capture_output=True,
        check=False,
        timeout=15,
    )


def string(value):
    return "||char(0)||".join(
        "'" + part.replace("'", "''") + "'" for part in value.split("\x00")
    )


def iso_probe(value):
    return (
        f"SELECT quote(date({value})), quote(time({value},'subsec')), quote(datetime({value},'subsec')), "
        f"CAST(ROUND(julianday({value})*86400000) AS INTEGER), "
        f"CAST(ROUND(unixepoch({value},'subsec')*1000) AS INTEGER)"
    )


@unittest.skipUnless(SQLITE, "requires the native SQLite CLI")
class DateTimeSQL(unittest.TestCase):
    sqlite = (SQLITE, "-batch", "-bail", "-init", os.devnull)
    blood = (BLOOD,)

    @classmethod
    def setUpClass(cls):
        version = run(cls.sqlite, ["SELECT sqlite_version()"])
        version.check_returncode()
        cls.sqlite_version = tuple(
            int(part) for part in version.stdout.strip().split(b".")
        )
        cls.has_calendar_modifiers = cls.sqlite_version >= (3, 46, 0)
        cls.has_strict_clock = cls.sqlite_version >= (3, 55, 0)

    def assert_rows(self, engine, statements, expected, observed):
        for index, (wanted, actual) in enumerate(zip_longest(expected, observed)):
            if wanted != actual:
                sql = (
                    statements[index]
                    if index < len(statements)
                    else "unexpected extra output"
                )
                self.fail(f"{sql}\nExpected {wanted!r}\n{engine} returned {actual!r}")

    def compare(self, statements, *, expected=None, reference_expected=None):
        statements = list(statements)
        reference = run(self.sqlite, statements)
        actual = run(self.blood, statements)
        self.assertEqual(reference.returncode, 0, reference.stderr)
        self.assertEqual(actual.returncode, 0, actual.stderr)
        reference_rows = reference.stdout.splitlines()
        if expected is not None:
            self.assert_rows(
                "SQLite",
                statements,
                expected if reference_expected is None else reference_expected,
                reference_rows,
            )
        self.assert_rows(
            "Blood",
            statements,
            reference_rows if expected is None else expected,
            actual.stdout.splitlines(),
        )

    def test_iso_values_and_validation(self):
        values = (
            "0000-02-29",
            "-0001-01-01",
            "2000-02-29",
            "2024-02-32",
            "2024-13-01",
            "2024-01-00",
            "2024-1-01",
            "2024-01-01T09:58:00.0004Z",
            "2024-01-01T09:58:00.0005Z",
            "2024-01-01T09:58:00.0004567Z",
            "2024-01-01T23:59:60",
            "2024-01-01T12:00+15:00",
            "2024-01-01T12:00+14:60",
            "2024-01-01T12:00-14:59",
            "2024-01-01T12:00+05:45",
            "2025-01-01T23:54:12-00:30",
            "01:02",
            "12:35:28.456",
            "00:00:00.001-04:00",
            "25:00",
            "04:78",
            "2024-01-01T04:30:00.",
            "2024-01-01 Z",
            "2024-01-01T 12:34",
            "2024-01-01T",
            " 2024-01-01",
            "2024-01-01   ",
            "",
            "not a date",
            "2024-01-01\x00ignore this suffix",
        )
        self.compare(iso_probe(string(value)) for value in values)

    def test_short_month_display_and_hour_24_across_versions(self):
        # SQLite 3.55 normalized the datetime display for short-month dates and tightened hour 24.
        short_months = (
            ("1900-02-29", "1900-03-01", 208662868800000, -2203891200000),
            ("2023-02-29", "2023-03-01", 212544388800000, 1677628800000),
            ("2024-04-31", "2024-05-01", 212581281600000, 1714521600000),
        )
        retained = [
            f"'{normalized}'|'00:00:00.000'|'{raw} 00:00:00.000'|{jd}|{epoch}".encode(
                "ascii"
            )
            for raw, normalized, jd, epoch in short_months
        ]
        normalized_rows = [
            f"'{normalized}'|'00:00:00.000'|'{normalized} 00:00:00.000'|{jd}|{epoch}".encode(
                "ascii"
            )
            for _, normalized, jd, epoch in short_months
        ]
        self.compare(
            (iso_probe(string(raw)) for raw, _, _, _ in short_months),
            expected=retained,
            reference_expected=normalized_rows if self.has_strict_clock else retained,
        )

        hours = ("2024-01-01 24:01", "2024-01-01 24:01+00:00", "24:59")
        legacy_hours = [
            b"'2024-01-01'|'24:01:00.000'|'2024-01-01 24:01:00.000'|212570913660000|1704153660000",
            b"'2024-01-01'|'24:01:00.000'|'2024-01-01 24:01:00.000'|212570913660000|1704153660000",
            b"'2000-01-02'|'24:59:00.000'|'2000-01-02 24:59:00.000'|211813534740000|946774740000",
        ]
        self.compare(
            (iso_probe(string(value)) for value in hours),
            expected=legacy_hours,
            reference_expected=[b"NULL|NULL|NULL||"] * len(hours)
            if self.has_strict_clock
            else legacy_hours,
        )

    def test_fractional_second_at_minute_boundary(self):
        # The 3.45 parser rounds .9999 into the next second. Later tested releases clamp the fraction.
        expected = b"'2024-12-31'|'23:10:59.999'|'2024-12-31 23:10:59.999'|212602446659999|1735686659999"
        rounded = b"'2024-12-31'|'23:11:00.000'|'2024-12-31 23:11:00.000'|212602446660000|1735686660000"
        self.compare(
            [iso_probe("'2025-01-01T00:10:59.9999+01:00'")],
            expected=[expected],
            reference_expected=[
                rounded if self.sqlite_version < (3, 51, 0) else expected
            ],
        )

    def test_numeric_julian_days_and_unix_seconds(self):
        julian_days = (
            "0",
            "0.00000002",
            "0.5",
            "1721059.5",
            "2440587.5",
            "2451545",
            "2451545.0102030405",
            "5373484.49999999",
            "5373484.5",
            "-0.0001",
            "'2451544.5 '",
            "' 2451544.5'",
            "'2.451545e6'",
        )
        unix_seconds = (
            "-210866760000",
            "-210866760001",
            "-86400.125",
            "-1.999",
            "-0.001",
            "0",
            "0.001",
            "1.23456",
            "253402300799.999",
            "253402300800",
            "'1748528160.25'",
            "'2024-01-01'",
        )
        self.compare(
            [
                f"SELECT datetime({value},'subsec'), strftime('%J',{value}), quote(unixepoch({value})), "
                f"quote(datetime({value},'julianday','subsec'))"
                for value in julian_days
            ]
            + [
                f"SELECT quote(datetime({value},'unixepoch','subsec')), quote(unixepoch({value},'unixepoch')), "
                f"quote(strftime('%s',{value},'unixepoch','subsec'))"
                for value in unix_seconds
            ]
            + [
                "SELECT typeof(date(0)), typeof(time(0)), typeof(datetime(0)), typeof(julianday(0)), typeof(unixepoch(0)), typeof(unixepoch(0,'subsec')), typeof(strftime('%s',0))"
            ]
        )

    def test_relative_modifiers(self):
        cases = (
            "'2024-01-31','+1 month'",
            "'2024-02-29','-4 years'",
            "'2024-02-29 12:34:59','start of month','+1 month','-1 day'",
            "'2024-12-31T23:59:59.999','start of year'",
            "'2024-01-01 00:30+01:00','weekday 1'",
            "'2024-01-04 10:00','weekday 1.0'",
            "'2024-01-04 10:00','weekday 0'",
            "'2024-01-04 10:00','weekday 7'",
            "'2024-01-04 10:00','weekday 1.5'",
            "'2024-01-01','-0.0005 seconds'",
            "'2024-01-01','0.0005 seconds'",
            "'2024-01-01','+1e0 day','-1.5 hours','+100 minutes'",
            "'9999-12-31','+2 days','-2 days'",
            "'9999-12-31','+1 day'",
            "'2024-01-01','+1  days'",
            "'2024-01-01','+1 day '",
            "'2024-01-01','+1day'",
            "'2024-01-01','bad modifier'",
            "'2024-01-01','+1 day','unixepoch'",
            "'2024-01-01','julianday'",
        )
        self.compare(f"SELECT quote(datetime({case},'subsec'))" for case in cases)

    def test_month_shift_disambiguation(self):
        cases = (
            ("'2024-01-31','+1.5 months','floor'", b"'2024-03-15 00:00:00.000'"),
            ("'2023-01-31','+1 month','floor'", b"'2023-02-28 00:00:00.000'"),
            ("'2024-03-31','-1.5 months','floor'", b"'2024-02-14 00:00:00.000'"),
            ("'2024-02-29','+1 year','ceiling'", b"'2025-03-01 00:00:00.000'"),
            ("'2020-02-29','+1.5 years','floor'", b"'2021-08-29 12:00:00.000'"),
        )
        expected = [output for _, output in cases]
        self.compare(
            (f"SELECT quote(datetime({case},'subsec'))" for case, _ in cases),
            expected=expected,
            reference_expected=expected
            if self.has_calendar_modifiers
            else [b"NULL"] * len(cases),
        )

    def test_modifiers_preserve_legacy_hour_24_behavior(self):
        expected = [b"'2024-01-01 00:00:00.000'", b"'2023-12-31 22:11:58.875'"]
        self.compare(
            [
                "SELECT quote(datetime('2024-01-01 24:01','start of day','subsec'))",
                "SELECT quote(datetime('2024-01-01','+24:12','-02:00:01.125','subsec'))",
            ],
            expected=expected,
            reference_expected=[b"NULL", b"NULL"]
            if self.has_strict_clock
            else expected,
        )

    def test_strftime_values_and_unknown_fields(self):
        self.compare(
            [
                "SELECT strftime('%Y-%m-%d %H:%M:%S|%f|%j|%w|%W|%s|%J|%%','2021-01-01 01:09:02.003')",
                "SELECT strftime('day %d α %%','2012-12-23')",
                "SELECT quote(strftime('%x','2024-01-01')), quote(strftime('%','2024-01-01'))",
                "SELECT quote(strftime('','2024-01-01')), quote(strftime()), quote(strftime('%Y',NULL))",
            ]
        )

    def test_strftime_week_fields_and_versioned_display(self):
        dates = (
            "2021-01-01 01:09:02.003",
            "2020-12-31 24:01",
            "2015-01-04 12:00",
            "-0001-01-01",
            "2000-01-01 00:00",
        )
        expected = [
            b"' 1| 1| 1|2021|2021-01-01|2020|20|53|00|00|01|AM|am|01:09|01:09:02|5'",
            b"' 1|24|12|2021|2021-01-01|2020|20|53|00|00|12|PM|pm|24:01|24:01:00|5'",
            b"' 4|12|12|2015|2015-01-04|2015|15|01|01|00|12|PM|pm|12:00|12:00:00|7'",
            b"' 1| 0|12|-001|-001-01-01|-002|-2|53|00|00|12|AM|am|00:00|00:00:00|5'",
            b"' 1| 0|12|2000|2000-01-01|1999|99|52|00|00|12|AM|am|00:00|00:00:00|6'",
        ]
        reference_expected = expected.copy()
        if not self.has_calendar_modifiers:
            reference_expected = [b"NULL"] * len(dates)
        elif self.has_strict_clock:
            # 3.55 rejects 24:01 and prints negative years with four digits after the sign.
            reference_expected[1] = b"NULL"
            reference_expected[3] = (
                b"' 1| 0|12|-0001|-0001-01-01|-0002|02|53|00|00|12|AM|am|00:00|00:00:00|5'"
            )
        pattern = "'%e|%k|%l|%Y|%F|%G|%g|%V|%U|%W|%I|%p|%P|%R|%T|%u'"
        self.compare(
            (f"SELECT quote(strftime({pattern},{string(value)}))" for value in dates),
            expected=expected,
            reference_expected=reference_expected,
        )

    def test_seeded_calendar_and_timezone_round_trips(self):
        rng = random.Random(821147)
        statements = []
        floor = ",'floor'" if self.has_calendar_modifiers else ""
        for _ in range(160):
            year, month = rng.randint(1, 9998), rng.randint(1, 12)
            day = rng.randint(1, calendar.monthrange(year, month)[1])
            hour, minute, second = (
                rng.randrange(24),
                rng.randrange(60),
                rng.randrange(60),
            )
            charge, zone_hour, zone_minute = (
                rng.choice("+-"),
                rng.randrange(15),
                rng.randrange(60),
            )
            fraction = rng.randrange(10000)
            raw = f"{year:04d}-{month:02d}-{day:02d}T{hour:02d}:{minute:02d}:{second:02d}.{fraction:04d}{charge}{zone_hour:02d}:{zone_minute:02d}"
            value = string(raw)
            shift = string(f"{rng.randint(-50, 50):+d} months")
            weekday = string(f"weekday {rng.randrange(7)}")
            statements.append(
                f"SELECT datetime({value},'subsec'), date({value},{shift}{floor},{weekday}), "
                f"strftime('%Y|%j|%w|%W|%f',{value}), CAST(ROUND(julianday({value})*86400000) AS INTEGER), "
                f"CAST(ROUND(unixepoch({value},'subsec')*1000) AS INTEGER)"
            )
        self.compare(statements)

    def test_rejects_clock_and_host_timezone_requests(self):
        for call in (
            "date()",
            "time('now')",
            "unixepoch('subsec')",
            "strftime('%Y')",
            "strftime('%Y','NOW')",
        ):
            with self.subTest(call=call):
                result = run(self.blood, [f"SELECT {call}"])
                self.assertGreater(result.returncode, 0)
                self.assertIn(b"supply an explicit date/time value", result.stderr)
        for modifier in ("localtime", "utc"):
            result = run(
                self.blood, [f"SELECT datetime('2024-01-02',{string(modifier)})"]
            )
            self.assertGreater(result.returncode, 0)
            self.assertIn(b"use an explicit UTC offset", result.stderr)
        result = run(
            self.blood,
            ["SELECT quote(date(NULL,'localtime')), quote(datetime('invalid','utc'))"],
        )
        self.assertEqual((result.returncode, result.stdout), (0, b"NULL|NULL\n"))


if __name__ == "__main__":
    unittest.main()

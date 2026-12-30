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


@unittest.skipUnless(SQLITE, "requires the native SQLite CLI")
class DateTimeSQL(unittest.TestCase):
    sqlite = (SQLITE, "-batch", "-bail", "-init", os.devnull)
    blood = (BLOOD,)

    def compare(self, statements):
        statements = list(statements)
        reference = run(self.sqlite, statements)
        actual = run(self.blood, statements)
        self.assertEqual(reference.returncode, 0, reference.stderr)
        self.assertEqual(actual.returncode, 0, actual.stderr)
        for index, (expected, observed) in enumerate(
            zip_longest(reference.stdout.splitlines(), actual.stdout.splitlines())
        ):
            if expected != observed:
                sql = (
                    statements[index]
                    if index < len(statements)
                    else "unexpected extra output"
                )
                self.fail(
                    f"{sql}\nSQLite returned {expected!r}\nBlood returned {observed!r}"
                )

    def test_iso_values_and_validation(self):
        values = (
            "0000-02-29",
            "-0001-01-01",
            "1900-02-29",
            "2000-02-29",
            "2023-02-29",
            "2024-04-31",
            "2024-02-32",
            "2024-13-01",
            "2024-01-00",
            "2024-1-01",
            "2024-01-01T09:58:00.0004Z",
            "2024-01-01T09:58:00.0005Z",
            "2024-01-01T09:58:00.0004567Z",
            "2024-01-01 24:01",
            "2024-01-01 24:01+00:00",
            "2024-01-01T23:59:60",
            "2024-01-01T12:00+15:00",
            "2024-01-01T12:00+14:60",
            "2024-01-01T12:00-14:59",
            "2024-01-01T12:00+05:45",
            "2025-01-01T00:10:59.9999+01:00",
            "2025-01-01T23:54:12-00:30",
            "01:02",
            "12:35:28.456",
            "00:00:00.001-04:00",
            "24:59",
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
        self.compare(
            f"SELECT quote(date({value})), quote(time({value},'subsec')), quote(datetime({value},'subsec')), "
            f"CAST(ROUND(julianday({value})*86400000) AS INTEGER), "
            f"CAST(ROUND(unixepoch({value},'subsec')*1000) AS INTEGER)"
            for value in map(string, values)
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
            "'2024-01-31','+1.5 months','floor'",
            "'2023-01-31','+1 month','floor'",
            "'2024-03-31','-1.5 months','floor'",
            "'2024-02-29','+1 year','ceiling'",
            "'2020-02-29','+1.5 years','floor'",
            "'2024-02-29','-4 years'",
            "'2024-01-01 24:01','start of day'",
            "'2024-02-29 12:34:59','start of month','+1 month','-1 day'",
            "'2024-12-31T23:59:59.999','start of year'",
            "'2024-01-01 00:30+01:00','weekday 1'",
            "'2024-01-04 10:00','weekday 1.0'",
            "'2024-01-04 10:00','weekday 0'",
            "'2024-01-04 10:00','weekday 7'",
            "'2024-01-04 10:00','weekday 1.5'",
            "'2024-01-01','+24:12','-02:00:01.125'",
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

    def test_strftime_values_and_unknown_fields(self):
        self.compare(
            [
                "SELECT strftime('%Y-%m-%d %H:%M:%S|%f|%j|%w|%W|%s|%J|%%','2021-01-01 01:09:02.003')",
                "SELECT strftime('day %d α %%','2012-12-23')",
                "SELECT strftime('%Y %m %d %H %j %w','2024-01-01 24:01')",
                "SELECT quote(strftime('%Y','-0001-01-01')), quote(strftime('%x','2024-01-01')), quote(strftime('%','2024-01-01'))",
                "SELECT quote(strftime('','2024-01-01')), quote(strftime()), quote(strftime('%Y',NULL))",
            ]
        )
        advanced = run(self.sqlite, ["SELECT strftime('%G','2021-01-01')"])
        if advanced.stdout.strip() == b"2020":
            pattern = "'%e|%k|%l|%Y|%F|%G|%g|%V|%U|%W|%I|%p|%P|%R|%T|%u'"
            self.compare(
                f"SELECT strftime({pattern},{value})"
                for value in (
                    "'2021-01-01 01:09:02.003'",
                    "'2020-12-31 24:01'",
                    "'2015-01-04 12:00'",
                    "'-0001-01-01'",
                    "'2000-01-01 00:00'",
                )
            )

    def test_seeded_calendar_and_timezone_round_trips(self):
        rng = random.Random(821147)
        statements = []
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
                f"SELECT datetime({value},'subsec'), date({value},{shift},'floor',{weekday}), "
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

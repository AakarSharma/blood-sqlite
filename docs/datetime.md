# Date and time functions

Blood SQLite supports deterministic calls to `date`, `time`, `datetime`, `strftime`, `julianday` and `unixepoch`. Supply an explicit time value before any modifiers. For `strftime`, put the format string first.

```sql
SELECT datetime('2024-02-29T23:30:00.125-02:00', 'subsec');
-- 2024-03-01 01:30:00.125
SELECT date('2024-01-31', '+1 month', 'floor');
-- 2024-02-29
SELECT strftime('%G-W%V-%u', '2021-01-01');
-- 2020-W53-5
SELECT unixepoch(-0.125, 'unixepoch', 'subsec');
-- -0.125
```

## Values and results

Use `YYYY-MM-DD` or a timestamp with `HH:MM` and optional seconds and fractional seconds. A space or `T` can separate the date and time. A time without a date uses `2000-01-01`. A timestamp may end in `Z` or a signed `HH:MM` offset. Offsets convert the result to UTC. Leap years use the Gregorian calendar, and a day from 1 through 31 can roll into the next month when the specified month is shorter. Leap seconds are outside the supported range.

A number or numeric string represents a Julian day by default. The first modifier can be `unixepoch` to interpret it as seconds since 1970-01-01 UTC, or `julianday` to require a numeric Julian day. Calculations use millisecond precision. `julianday` returns a real. `unixepoch` returns whole seconds rounded down, or a real number of seconds with `subsec`. The text results from `time` and `datetime` include three fractional digits with `subsec`.

## Modifiers

Modifiers apply from left to right. The following forms are supported.

- Signed or unsigned amounts in days, hours, minutes, seconds, months or years. A fractional month uses 30 days for its fractional part and a fractional year uses 365 days.
- Relative clock offsets in `HH:MM` or `HH:MM:SS` form with an optional sign and fractional seconds.
- `start of day`, `start of month`, `start of year` and `weekday N`. `weekday` advances to the specified day from Sunday (`0`) through Saturday (`6`) and keeps the time of day.
- `floor` and `ceiling` immediately after a month or year shift. For a day absent from the destination month, `floor` chooses that month's last day. The default `ceiling` rolls into the following month.
- `subsec` or `subsecond` for millisecond output.

`strftime` supports `%d`, `%e`, `%f`, `%F`, `%G`, `%g`, `%H`, `%I`, `%j`, `%J`, `%k`, `%l`, `%m`, `%M`, `%p`, `%P`, `%R`, `%s`, `%S`, `%T`, `%U`, `%u`, `%V`, `%w`, `%W`, `%Y` and `%%`. Use `%G-W%V-%u` for an ISO week date. `%Y` is the calendar year and can differ from `%G` near New Year's Day.

Malformed values, unknown format fields and other modifiers such as `auto` return NULL. Calls that request the current time, including `now` and an omitted time value, raise `SqlError`. Valid time values paired with `utc` or `localtime` also raise `SqlError` because those modifiers depend on the host timezone. Supply a timestamp with an explicit offset for deterministic conversion.

The [SQLite date and time reference](https://www.sqlite.org/lang_datefunc.html) describes the upstream behavior. Run `python3 tests/datetime_sql.py` after building the Blood CLI to compare this subset against the local SQLite CLI.

## Differences between SQLite builds

For ambiguous dates, Blood follows the behavior measured on Apple SQLite 3.51.0 and Homebrew SQLite 3.53.4. For example, `datetime('1900-02-29','subsec')` retains the supplied calendar fields in those builds, while the tested 3.55.0 normalizes the date to March 1. A clock value of `24:01` is accepted by Blood and those older builds and rejected by 3.55.0. Use valid calendar dates and hours from 00 through 23 for consistent results.

The tests exercise these differences with separate expected values for each behavior. They also check versions that predate the `floor` and `ceiling` modifiers or ISO week fields, fractional-second rounding near a minute boundary, and formatting for negative years.

# JSON text in Blood SQLite

The engine parses JSON in Blood and returns ordinary SQL values. Store a document in a TEXT column and use a CHECK constraint to validate writes.

```sql
CREATE TABLE events (
  id INTEGER PRIMARY KEY,
  body TEXT NOT NULL CHECK (json_valid(body))
);
INSERT INTO events VALUES
  (1, '{"user":{"name":"Asha"},"items":[{"sku":"tea"},{"sku":"rice"}]}');

SELECT body -> 'user' ->> 'name' AS customer,
       json_array_length(body, '$.items') AS item_count,
       json_extract(body, '$.items[#-1].sku') AS last_sku
FROM events;
```

The query returns `Asha|2|rice`. An unquoted JSON integer becomes an SQL integer when it fits in 64 signed bits. Larger integers and numbers with a decimal point or exponent become REAL. JSON strings become decoded SQL text, true and false become 1 and 0, and JSON null becomes SQL NULL.

## Functions

| Call | Result |
| --- | --- |
| `json_valid(doc)` | 1 for valid strict JSON, 0 for invalid input and SQL NULL for SQL NULL. The optional second argument accepts flag 1. |
| `json(doc)` | Compact JSON text. Whitespace between tokens is removed. String escapes, number spelling, object order and repeated keys are preserved. |
| `json_type(doc [, path])` | The text `null`, `true`, `false`, `integer`, `real`, `text`, `array` or `object`. A missing path gives SQL NULL. |
| `json_array_length(doc [, path])` | The number of elements in an array, 0 for any other JSON value and SQL NULL for a missing path. |
| `json_extract(doc, path)` | A scalar SQL value or compact JSON text for an object or array. A missing path gives SQL NULL. |
| `json_extract(doc, path, path, ...)` | A JSON array in path order. Missing values become JSON null. |
| `json_quote(value)` | JSON text for the SQL value. SQL NULL gives the text `null`. |
| `json_array(value, ...)` | JSON array text. Zero arguments produce `[]`. |
| `json_object(label, value, ...)` | JSON object text. Labels must be SQL text. Duplicate labels remain in insertion order. Zero arguments produce `{}`. |

Except for `json_valid`, functions that read a document report malformed JSON as an error. They return SQL NULL for a NULL document or path.

## Paths and operators

A path begins with `$` for the entire document. Use `.name` to select a member and `."a.b"` for a member whose name includes a period. Quoted labels support JSON escapes. Matching is case-sensitive and selects the first occurrence of a repeated key. Use `[0]` for the first array element, `[#-1]` for the last, or `[#-2]` for the one before it. `[#]` points just beyond the end.

`->` returns the selected value as JSON text, including quotes around strings. `->>` returns the SQL form. Both accept a full path, a text label or an integer array index. Negative integers count from the end.

```sql
SELECT '{"a":null}' -> 'a',        -- JSON text null
       '{"a":null}' ->> 'a',       -- SQL NULL
       json_type('{"a":null}', '$.a'),
       json_type('{"a":null}', '$.missing');
```

The last two columns distinguish the JSON value `null` from an absent member.

## Embedding JSON

Ordinary SQL text is quoted, even when it looks like JSON. A direct call to `json`, `json_array`, `json_object`, `json_quote` or `->` supplies an already encoded value. A direct `json_extract` does the same for arrays and objects, including multiple-path results.

```sql
SELECT json_object('literal', '[1,2]', 'items', json('[1,2]'));
```

The result is `{"literal":"[1,2]","items":[1,2]}`. This distinction is tracked at direct function and operator boundaries. Use `json(value)` to revalidate and embed a document read from a table or passed through another SQL expression.

## Extracting from a concatenated document

A constant forward path lets `json_extract` scan a text document once, including everything after the selected value. For a document assembled with `||`, the engine may also avoid creating the intermediate string.

```sql
WITH readings(temperature, humidity) AS (VALUES (23, 61), (-4, 91))
SELECT json_extract('{"samples":[' || temperature || ',' || humidity || ']}',
                    '$.samples[0]')
FROM readings;
```

This query returns 23 and −4. When binding the expression, the engine puts an empty array containing a raw newline in each column or parameter position. A raw newline is illegal inside a JSON string. If the entire document parses, every placeholder occupies a complete JSON value. The path must select the exact span of one placeholder. This check excludes static arrays, nested paths into an input, and positions within a quoted key, string or number.

The engine checks the current SQL types on every row. Replacing each placeholder with an integer preserves sibling paths and the number of values, and cannot increase nesting depth. The size check allows 20 bytes per signed integer. A NULL operand makes the concatenation NULL. Other types and unsupported shapes use the ordinary evaluator, so malformed input outside the requested path still raises an error. [Regression tests](../engine/json_template_tests.blood) cover duplicate keys, escaped names, changing parameter types and the nesting limit.

## Limits

- The input grammar is strict JSON text. JSON5, SQLite JSONB, path wildcards, mutation functions and JSON table-valued functions are outside this subset. A BLOB input is accepted as a document only if it decodes as UTF-8 JSON text. A BLOB used as a constructor value raises an error.
- Each parsed document is limited to 64 MiB, 1,000,000 values and 1,000 nested containers. A constructed result is limited to 64 MiB. Other SQLite builds can have different nesting limits. `json_valid` returns 0 when a document exceeds a parser limit.
- The general parser uses an explicit stack and a flat list of values. It reads the document once per function call, including calls with multiple paths. Lookups walk sibling nodes and skip nested subtrees. This preserves duplicate keys without sorting or converting objects to maps.
- Decoding combines UTF-16 surrogate pairs. A lone surrogate escape decodes to the replacement character U+FFFD because Blood strings require valid UTF-8. The compact form preserves the original escape.

Run `python3 tests/json_sql.py` after building the CLI. Set `BLOOD_SQLITE` and `SQLITE3` to compare specific binaries.

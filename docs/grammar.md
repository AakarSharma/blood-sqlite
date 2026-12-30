# SQL supported by Blood SQLite

The engine implements a subset of SQLite SQL. [File compatibility](file-format.md) also depends on whether the engine can parse every stored table, index and view definition.

## Example

```sql
CREATE TABLE orders (
  id INTEGER PRIMARY KEY,
  region TEXT NOT NULL,
  amount NUMERIC DEFAULT 0
);
CREATE INDEX by_region ON orders(region);
INSERT INTO orders(region, amount)
VALUES ('East', 8), ('West', 12), ('East', 7);

WITH totals AS (
  SELECT region, sum(amount) AS revenue
  FROM orders
  GROUP BY region
)
SELECT region, revenue FROM totals
UNION ALL
SELECT 'Total', sum(revenue) FROM totals
ORDER BY revenue DESC;
```

The query returns `Total | 27`, `East | 15` and `West | 12`, in that order.

## Statements

| Family | Supported forms |
| --- | --- |
| Schema | `CREATE TABLE`, `CREATE TABLE ... AS query`, `ALTER TABLE ... ADD [COLUMN]`, `CREATE [UNIQUE] INDEX`, `CREATE VIEW`, `DROP TABLE`, `DROP INDEX`, `DROP VIEW`. Creation accepts `IF NOT EXISTS` and removal accepts `IF EXISTS`. |
| Constraints | Column and table `PRIMARY KEY`, `UNIQUE` and `CHECK`, column `NOT NULL`, `DEFAULT` literals and parenthesized constant expressions. `INTEGER PRIMARY KEY` aliases the rowid and accepts `AUTOINCREMENT`. |
| Inserts | `INSERT [OR ABORT\|IGNORE\|REPLACE] INTO` with optional column names, followed by one or more `VALUES` rows, `DEFAULT VALUES` or a query. `REPLACE INTO` is a shorthand. |
| Other writes | `UPDATE table SET column = expression [, ...] [WHERE expression]` and `DELETE FROM table [WHERE expression]`. |
| Transactions | `BEGIN`, `COMMIT` or `END`, `ROLLBACK`, `SAVEPOINT name`, `RELEASE [SAVEPOINT] name`, `ROLLBACK TO [SAVEPOINT] name`. All three `BEGIN` modes use the same in-memory undo journal. |
| Plans | `EXPLAIN QUERY PLAN` or `EXPLAIN` on a simple SELECT returns the engine's scan and sort plan. |
| Metadata | `PRAGMA table_info(table)`, `index_list(table)`, `index_info(index)`, `encoding`, `schema_version`, `page_size`, `auto_vacuum`, `foreign_keys`, `foreign_key_list(table)`, `foreign_key_check`, `integrity_check`, `quick_check`, `user_version` and `application_id`. The connection flag `foreign_keys` and the two ID fields `user_version` and `application_id` accept assignment. See the file guide for the scope of integrity checks. |

In an ordinary table, a column may have no declared type, a simple name such as INTEGER, REAL, TEXT, BLOB or NUMERIC, or a multiword or sized type such as `DOUBLE PRECISION` or `DECIMAL(10,2)`. SQLite affinity rules govern conversions. Index keys are ascending column lists with binary comparison.

## Adding columns and copying query results

```sql
ALTER TABLE orders ADD COLUMN state TEXT NOT NULL DEFAULT 'open'
  CHECK (state IN ('open', 'closed'));
CREATE TABLE open_orders AS
  SELECT id, region, CAST(amount AS REAL) AS amount
  FROM orders WHERE state = 'open' ORDER BY id;
```

`ADD COLUMN` validates the new schema against existing rows and gives them the default value, or NULL if no default was supplied. A populated table requires a literal default for any new non-null column. Parenthesized arithmetic and function defaults require an empty table. The new column cannot be a primary key or have a UNIQUE constraint. Existing indexes, table constraints and STRICT typing remain in effect. Rolling back the change restores the old definition and row widths.

`CREATE TABLE ... AS` creates an ordinary table from a SELECT, WITH query or VALUES list. The rows get consecutive rowids starting at 1 in result order. The new table takes its column names from the result, adding numeric suffixes to repeated names. Aliases make these names predictable. Source columns and CAST expressions provide declared types even when a query returns no rows. The possible declarations are `INT`, `REAL`, `NUM`, `TEXT` or no type. Keys, constraints, indexes and defaults stay with the original table.

## Stored views

```sql
CREATE VIEW revenue_by_region(region, revenue) AS
  SELECT region, sum(amount) FROM orders GROUP BY region;
SELECT * FROM revenue_by_region ORDER BY revenue DESC;
```

A [view](https://www.sqlite.org/lang_createview.html) stores the query definition. New reads reflect changes to the source tables. The optional column list fixes the output names. A view can reference other views, CTEs and subqueries. An unresolved dependency, a cycle or a wrong column count fails on use. Each statement materializes the views it references once in dependency order, with a limit of 24 nested views. A filter outside the view applies after materialization.

Views are read-only and have no implicit rowid. Parameter slots and temporary views are unsupported. `DROP VIEW` and `CREATE VIEW` participate in transactions and savepoints. `PRAGMA table_info` describes a view without reading its result rows. The engine preserves direct column types and derives types for casts. Other computed expressions can have an empty type.

## Data validation

```sql
CREATE TABLE stock (
  sku TEXT PRIMARY KEY,
  minimum INT CHECK (minimum >= 0),
  quantity INT NOT NULL,
  source_id ANY,
  CONSTRAINT enough_stock CHECK (quantity >= minimum)
) STRICT;
INSERT INTO stock VALUES ('A', 2, 5, '004')
RETURNING sku, quantity, source_id, typeof(source_id);
```

The result keeps `'004'` as text. In a STRICT table each column must have one of six declared types, `INT`, `INTEGER`, `REAL`, `TEXT`, `BLOB` or `ANY`. The engine applies affinity before checking the stored type. An integral real or numeric text can become an integer. A fractional value cannot be stored in an integer column. `ANY` preserves the original storage class. A type mismatch aborts the statement even under `INSERT OR IGNORE`. Strict primary-key columns are implicitly non-null, with the usual generated key behavior for an `INTEGER PRIMARY KEY` receiving NULL.

A CHECK expression can reference multiple columns or the rowid. Give a constraint a name with `CONSTRAINT name CHECK (...)` to identify it in errors. The expression fails for numeric zero and passes for a nonzero value or NULL. Add `NOT NULL` if missing data must fail. `INSERT OR IGNORE` skips rows rejected by CHECK. `REPLACE` cannot bypass a failed CHECK.

CHECK expressions support ordinary operators and deterministic scalar functions. Parameters, subqueries, aggregates and connection-dependent functions such as `changes()` are unsupported. The engine resolves each expression against the complete schema, so a column constraint can reference columns declared later.

## Foreign keys

Inline `REFERENCES` and table-level `FOREIGN KEY` declarations support immediate `NO ACTION` checks. Enable them with `PRAGMA foreign_keys = ON` before opening the transaction. The setting defaults to off for each connection. Read the [foreign key guide](foreign-keys.md) for parent-key matching, inspection and limitations.

## Conflicts and returned rows

```sql
CREATE TABLE counts (
  item TEXT PRIMARY KEY,
  quantity INTEGER NOT NULL
);
INSERT INTO counts(item, quantity) VALUES ('pear', 2), ('pear', 3)
ON CONFLICT(item) DO UPDATE
SET quantity = quantity + excluded.quantity
WHERE excluded.quantity > 0
RETURNING item, quantity AS running_total;
```

The two rows return totals of 2 and 5. An unqualified column in `DO UPDATE` reads the existing row. `excluded.column` reads the proposed insert. An optional `AS` after the target table supplies its name within the update expressions. The assignment expressions read the same original row. If a column appears several times, the rightmost assignment wins.

- A conflict target names a primary key, rowid, UNIQUE constraint or unique index. Multiple `ON CONFLICT` clauses run in order. The first matching clause handles that row. The last clause can omit its target to catch any remaining uniqueness violation.
- `DO NOTHING` and an update whose WHERE condition is false skip the row. A constraint violation during `DO UPDATE` aborts the entire statement, including earlier input rows. UPSERT does not handle NOT NULL violations. `DEFAULT VALUES` cannot take an UPSERT clause.
- `RETURNING` accepts a list of expressions, aliases, and bare `*` on INSERT, UPDATE and DELETE. It reads the new row after insertion or update and the old row before deletion. Each changed row contributes one snapshot. Skipped rows are absent. A projection error aborts the write.
- Qualified wildcards, aggregates and subqueries are unsupported in RETURNING. The `excluded` qualifier belongs only to the UPSERT assignment and filter. UPSERT targets use column names and do not support index expressions or partial-index predicates.

## Query structure

In this outline square brackets mark optional clauses. Repetition uses an ellipsis.

```text
[WITH [RECURSIVE] name [(column, ...)] AS (query) [, ...]]
select-core [ (UNION [ALL] | INTERSECT | EXCEPT) select-core ... ]
[ORDER BY expression [ASC|DESC] [, ...]]
[LIMIT expression [OFFSET expression]]

select-core =
  SELECT [ALL|DISTINCT] item [, ...]
  [FROM source [join ...]]
  [WHERE expression]
  [GROUP BY expression [, ...]]
  [HAVING expression]
  [WINDOW name AS (window-spec) [, ...]]
  | VALUES (expression, ...) [, ...]
```

- Items can be expressions with an optional alias, `*` or `table.*`. Sources can be tables, common table expressions (CTEs) or parenthesized, uncorrelated queries. An alias may omit `AS`.
- Comma joins, `JOIN`, `INNER JOIN`, `LEFT [OUTER] JOIN` and `CROSS JOIN` accept either `ON expression` or `USING (column, ...)`. Prefix a join with `NATURAL` to match every shared column name automatically. A natural join takes no additional condition. With no shared names, every pair matches. Each matching key uses SQL equality, so two NULLs never match. For `USING` and `NATURAL`, an unqualified key and bare `*` keep the left value and its affinity. Qualified references such as `b.key` and `b.*` still expose the right side, including NULLs on unmatched left joins.
- `LIMIT offset, count` reverses the two arguments relative to `LIMIT count OFFSET offset`.
- Compound operators evaluate left to right. Each arm must have the same width. `UNION ALL` preserves duplicates. The other operators compare whole rows and treat two NULLs as equal. A final compound `ORDER BY` takes output names or one-based positions.
- Declare CTEs before referencing them. CTEs and subqueries in `FROM` are materialized in memory. A CTE shadows a physical table of the same name. Use `main.table_name` to read the physical table. The engine supports plans only for simple SELECTs.
- An uncorrelated scalar query in parentheses returns the first row of its single column, or NULL for an empty result. `IN (query)` also requires a single column. `EXISTS (query)` tests whether there is any row. These forms work inside SELECT expressions, including the query in `INSERT ... SELECT`. They are unsupported in update assignments, standalone insert tuples and column defaults.
- The engine materializes uncorrelated subqueries before evaluating the outer query. An inner expression can therefore raise an error even when an outer conditional would have skipped it.
- CTEs, derived tables, scalar subqueries and `IN (query)` retain the affinity of projected columns and casts. This affects comparisons while preserving each value's storage class. For example, `'01' IN (SELECT CAST(1 AS INT))` returns 1. In an ordinary expression list the right-hand terms have no affinity, so `'01' IN (CAST(1 AS INT))` returns 0. Use explicit casts for mixed-type compound queries when the output type matters.
- `VALUES` creates a table with columns named `column1`, `column2` and so on. To sort or limit it, wrap it in a SELECT, for example `SELECT * FROM (VALUES (2), (1)) ORDER BY 1`.

## Analytics

Use [window functions](windows.md) in a SELECT list or its ORDER BY. A filter on an ordinary aggregate or a window aggregate has the form `sum(amount) FILTER (WHERE amount > 0)`. An ordinary aggregate checks its filter before evaluating the argument and eliminating duplicates. Window functions evaluate arguments for the partition before applying the filter to each frame.

## Recursive CTEs

```sql
WITH RECURSIVE cnt(x) AS (
  VALUES (1)
  UNION ALL
  SELECT x + 1 FROM cnt WHERE x < 1000
)
SELECT sum(x) FROM cnt;
```

The result is `500500`. The seed can be a SELECT or VALUES. Follow it with `UNION` or `UNION ALL` and one ungrouped SELECT that directly references the CTE once. The recursive term can join other tables. The engine processes rows in first-in, first-out order. `UNION` filters duplicates across the whole traversal, which lets graph searches stop at previously visited nodes. `UNION ALL` keeps duplicate paths. The WITH clause can precede an INSERT or its source query.

Place a terminating condition in the recursive SELECT or a LIMIT inside the CTE. That limit includes seed rows. An outer LIMIT runs after materialization. The engine rejects more than 100,000 rows or 64 MiB of estimated value data per recursive CTE. This estimate counts eight bytes per numeric or NULL value and the payload size of text and blobs. It excludes container and index overhead. Recursive terms do not support aggregate functions, nested queries, ORDER BY or OFFSET.

## Expressions

The tokenizer recognizes UTF-8 identifiers, single-quoted strings with doubled quotes, double-quoted and backtick identifiers with doubled delimiters, bracketed names, `--` line comments and `/* ... */` block comments. Keywords and function names use ASCII case folding. Values include NULL, TRUE, FALSE, decimal and hexadecimal integers, decimal reals with optional exponents, text and `X'00FF'` blobs.

The [REAL formatter](../value.blood) uses up to 15 significant digits. Some recent SQLite builds print additional digits for fractions and averages. For example, `SELECT -1.0/3` printed `-0.333333333333333` in Blood and Apple SQLite 3.51.0, and `-0.33333333333333332` in the tested SQLite 3.53.4 and 3.55.0 shells. The embedding API returns the numeric value directly.

With headers enabled, an empty result such as `SELECT 33 AS n WHERE 0` prints nothing in Blood, Apple SQLite 3.51.0 and Homebrew SQLite 3.53.4. The tested upstream SQLite 3.55.0 shell prints the header `n`. The benchmark runs with headers disabled in both engines.

From strongest to weakest, the precedence levels are unary `+ - ~`, concatenation `||` and JSON lookup `->` or `->>`, multiplication `* / %`, addition `+ -`, bit operations `<< >> & |`, comparisons `< <= > >=`, equality and predicates, unary `NOT`, `AND` and `OR`. Parentheses override precedence. Predicates include `= == != <>`, `IS [NOT]`, `IS [NOT] DISTINCT FROM`, `ISNULL`, `NOTNULL`, and optionally negated `IN` lists, `BETWEEN`, `LIKE` and `GLOB`. Both forms of `CASE` and `CAST(expression AS type)` are supported.

| Function group | Names |
| --- | --- |
| Aggregation | `count`, `sum`, `total`, `avg`, `min`, `max`, `group_concat`, `string_agg`. `DISTINCT` takes one argument. |
| Numeric and comparison | `abs`, `sign`, `round`, multiargument `min` and `max` |
| Text and binary | `length`, `octet_length`, `substr`, `substring`, `instr`, `replace`, `trim`, `ltrim`, `rtrim`, `upper`, `lower`, `char`, `unicode`, `concat`, `concat_ws`, `like`, `glob`, `hex`, `unhex`, `zeroblob`, `quote` |
| [Date and time](datetime.md) | `date`, `time`, `datetime`, `julianday`, `unixepoch`, `strftime` with explicit inputs |
| [JSON text](json.md) | `json`, `json_type`, `json_valid`, `json_array_length`, `json_extract`, `json_array`, `json_object`, `json_quote`, `->`, `->>` |
| Conditional and metadata | `coalesce`, `ifnull`, `nullif`, `iif`, `if`, `typeof`, `changes`, `total_changes`, `last_insert_rowid` |

## Evaluation differences

- The engine materializes the entire source of `INSERT ... SELECT` before writing rows. A source query using `last_insert_rowid()` can see a different value from SQLite, which can interleave reads and inserts.
- With an existing maximum 64-bit rowid and no AUTOINCREMENT, automatic key allocation picks the first unused positive key. SQLite may choose a different available key.
- Ordering without an explicit `ORDER BY`, physical page numbers after repacking and the order of errors when a statement has multiple problems can differ.

## Parsing and limits

`prepare_next(sql, mut offset)` advances a byte cursor by one statement. Execute it with `db.execute(prepared, params)`. A semicolon separates statements and is optional at the end. A quoted or commented semicolon does not split the script. A subsequent syntax error can therefore occur after an earlier statement has executed.

Bind slots are one-based in SQL and zero-based in the Blood parameter array. `?N` selects slot N, `?` allocates the next slot after the highest one in use, and repeated `:name`, `@name` or `$name` tokens share the same slot. For example, `SELECT ?2, :x, ?, :x, ?1` reads array entries 1, 2, 3, 2 and 0. Slot allocation spans nested queries and restarts at each statement.

The parser limits expressions to 96 levels, nested queries to 24 levels, compound queries to 500 terms and parameters to 32,766 slots. The binder limits a join to 64 sources.

The subset excludes column removal, table and column renaming, temporary views, triggers, cascading or deferred foreign keys, generated columns, descending or expression indexes, custom collations, `WITHOUT ROWID`, correlated subqueries and `ATTACH`. Time-dependent defaults are unsupported.

# Inside Blood SQLite

The executable and the embedded API use the same engine. The [package lock](../package.lock) has no dependencies. The only C code in this repository is the [SQLite timing adapter](../bench/sqlite_timer.c), which runs in a separate process during benchmarks.

## From text to rows

Consider the following query on a table with an integer primary key `id` and an index on `team`.

```sql
SELECT id, score
FROM events
WHERE team = ?1 AND score > ?2
ORDER BY id
LIMIT 10;
```

1. [Parsing](../syntax.blood) advances a UTF-8 byte cursor one statement at a time. Expressions live in an array and refer to child expressions by position. Nested queries have their own arrays and share the outer statement's parameter slots. The result is a reusable `Prepared` value.
2. [Binding](../engine/bind.blood) resolves source names, columns, aliases, aggregates and type affinities. The binder records which inputs an expression needs. Each execution binds against the current catalog, so a schema change cannot leave a stale row or column pointer in the prepared statement.
3. [Planning](../engine/planner.blood) collects comparisons that bound a primary key or the leading column of an index. For this query the equality on `team` gives a contiguous run of index entries. Each entry ends in a rowid, so the run is already ordered by `id`. A predicate on `score` cannot narrow that index.
4. [Execution](../engine/select.blood) binary searches the bounds, looks up matching rows by rowid and applies the remaining conditions. After ten passing rows the scan can stop. If the requested order requires a sort, a bounded query keeps the best rows for small limits. Larger sorts materialize the result. Grouped queries use [hash aggregation](../engine/aggregate.blood).
5. The engine returns column labels and a matrix of [typed values](../value.blood). [The CLI](../main.blood) serializes them to delimited bytes. The embedding API keeps NULL, integers, reals, strings and blobs distinct.

[Stored views](../engine/views.blood) live separately from the rowid tables. The catalog follows only the dependencies of the current statement and resolves them in order. It rejects circular definitions on use. A separate query mode describes projected columns for view metadata without evaluating expressions or traversing result rows.

The planner is rule-based. Joins use nested loops in source order and can seek into the inner source using the current outer row. There is no cost model based on SQLite statistics. `EXPLAIN QUERY PLAN` shows Blood's decisions.

## Reducing work per row

The engine chooses execution paths from the bound expressions, table definitions and runtime values. It does not cache query answers. The same parser and evaluator serve the shell, batch mode and embedding API.

- [Filters](../engine/scan_filter.blood) combine compatible integer bounds and recognize simple text prefixes. [Reductions](../engine/column_stats.blood) share one pass for compatible counts, sums and extrema. [Groups](../engine/group_stats.blood) use a small lookup table for dense integer keys, compare the full key on every hit and keep collisions in a map. An unexpected type or arithmetic overflow can restart the reduction with ordinary SQL semantics.
- The planner can bind constant date modifiers and JSON paths once. Unix dates can group by signed day number before formatting. [Integer JSON templates](../engine/json_template.blood) can avoid constructing a document if every substitution is proven to occupy an entire numeric token. The [JSON reference](json.md) explains the runtime checks.
- A [primary-key join](../engine/probe_join.blood) can probe the inner table directly. Bounded sorts keep row positions until projecting the winners. A [bounded ROW_NUMBER query](../engine/window_top.blood) can maintain a short ordered list for each partition. The tie-breaker preserves the original scan order.
- [File scans](../engine/column_file.blood) can decode just the referenced fields into typed columns after checking the complete image. The rowid and its integer primary key alias share storage. Consecutive rowids need only a starting value and count until the first gap.
- The [literal VALUES parser](../syntax_literals.blood) collects rows directly and leaves the parser cursor unchanged if the statement needs expression parsing. A one-shot execution can transfer ownership of those rows. Reusable prepared statements retain their literals.

[Typed columns](../storage/column_values.blood) keep an initial run of small signed integers in 16 bits. From the first value outside that range onward, the column stores signed 64-bit integers. Text uses a shared UTF-8 buffer and an end offset per value. Imports that reserve space before the first row can use 32-bit offsets until the buffer reaches 4 GiB. Further offsets use 64 bits. Length reductions distinguish bytes from characters, including the different treatment of embedded NULs. For a small ordered limit, a known integer cutoff lets the engine skip worse leading keys. Ties and other storage classes use the full ordering rules.

### Bulk imports

Batch mode reads and validates the complete UTF-8 script before executing it. When the first 256 KiB fill up, the CLI checks for more input before reserving 4 MiB. This avoids repeated copies on large imports. Scripts just over 256 KiB may take more memory than before. A probe at the next capacity boundary avoids doubling the buffer when the script ends exactly there.

An [ordered import](../engine/bulk.blood) can build columns directly during an explicit transaction. The first insert must supply at least 64 literal rows to an empty table with an integer primary key, no indexes and compatible integer and text fields. The importer checks every value, requires increasing keys and records an undo boundary. It can build a nonunique integer index, answer supported scans and serialize the columns directly into ordinary SQLite pages.

An operation that needs ordinary rows converts the columns back before proceeding. That conversion can briefly hold both representations and raise peak memory. A reusable database has ordinary rows when setup returns. The public execution API also materializes any pending import before executing a prepared statement.

## Storage and transactions

In memory, a relation holds rows sorted by rowid. A general secondary index is an ordered array of key fields followed by rowid. This keeps lookups simple and makes random insertion into a large sorted array expensive. During eligible batch inserts, [non-unique indexes](../engine/index_batch.blood) collect new keys and merge them in sorted order. Unique indexes stay active so conflicts within the batch are visible. Large updates to non-unique keys replace affected index records in a single merge. Updates to unique keys and rowids remain incremental.

For non-unique indexes on one column of integers in a narrow range, Blood can use [posting lists](../engine/postings.blood). Each slot represents one integer key and holds the matching rowids in ascending order. A lookup can jump to one slot, and a change touches only the old and new lists. For long lists an update estimates the position of a rowid from the endpoints. It compares the estimate with the actual key and searches the remaining interval by binary search when necessary. The engine verifies a rowid offset before using it directly. If the rowid is missing at that offset it searches the sorted rows. A new key outside the supported range or a value of another type converts the index to general records. The [file writer](../storage/writer.blood) serializes either representation into ordinary SQLite index pages.

[Writes](../engine/mutate.blood) collect the changes needed to undo the statement. A failed statement reverses its own edits. A successful statement inside a transaction appends its revision to the [undo journal](../engine/journal.blood). A savepoint records a journal position, schema version and dirty flag. Rollback unwinds revisions in reverse order. Releasing the final savepoint or committing the transaction makes the changes eligible for persistence. This journal lives in memory.

After constraint checks, the journal can represent a contiguous run of tail inserts by the original row count. It keeps separate undo boundaries for active savepoints. Deletes from a posting list can remove several rowids in one ordered pass.

For ordinary file access, the CLI checks the main file and refuses SQLite sidecars. The [WAL snapshot reader](wal.md) can reconstruct a read-only image from a separate pair of copied files. A read-only batch of bounded queries can use the [B-tree range reader](../engine/seek.blood) to fetch selected pages. Other file queries can use typed columns or load the full catalog. For [bounded edits](file-format.md#bounded-file-edits), the reader keeps runs of untouched records in their original encoded form. Large edit batches can validate disjoint leaf ranges in parallel. The [page editor](../storage/page_patch.blood) can update a small set of validated pages per commit. The [on-disk journal](../engine/rollback_file.blood) saves their prior contents so SQLite can recover an interrupted update. Smaller pages can use an atomic copy-on-write replacement on macOS. The full image writer handles broad changes and unsupported page edits. See [file compatibility and limitations](file-format.md) before testing with a database from another application.

## Using the API

The [executable example](../examples/embedding.blood) creates a schema, executes an INSERT twice with different values, serializes the database, reopens it and checks an aggregate. Run the example with the pinned compiler after `make bootstrap`.

```sh
.local/toolchain/blood --frozen test --release -k 'prepare once'
```

| Operation | Contract |
| --- | --- |
| `Database.new()` | Creates an empty in-memory database. |
| `prepare_next(sql, mut offset)` | Yields the next prepared statement or `.None` at end of input. Start at offset zero. |
| `db.execute(prepared, params)` | Returns `Rows` or raises `SqlError`. Missing parameters become NULL. Excess parameters fail. |
| `db.to_image()` | Returns owned SQLite bytes. An active transaction or a read-only file format prevents export. |
| `Database.from_image(bytes)` | Loads a complete supported SQLite snapshot into memory. The caller manages persistence and exclusive access. |

`Prepared` caches the parsed statement. Binding and planning run on each call. The API returns the whole result. It has no streaming cursor or SQLite C ABI.

## Validation

- Native Blood tests check expressions, checks and constraints, query planning, rollback, B-tree records and snapshots. Property tests exercise varints and damaged pages.
- [CLI tests](../tests/cli.py) run the documented example and check output, errors and native SQLite interoperability.
- [File tests](../tests/storage_interop.py) use a separate SQLite implementation to create and inspect databases.
- [WAL tests](../tests/wal_snapshot.py) reconstruct SQLite-created offline snapshots and verify checksums and commit boundaries.
- [Foreign key tests](../tests/foreign_keys.py) compare immediate checks with native SQLite and verify rollback after failed writes.
- [Transaction tests](../tests/transactions.py) compare committed data and schema against the SQLite CLI across successful and failed statements.
- [Differential tests](../tests/differential.py) generate repeatable SQL scripts and compare outputs with SQLite. Their scope is the tested SQL subset.
- [Benchmark checks](../bench/README.md) validate each measured workload against SQLite. Performance results describe these particular datasets and timing boundaries.

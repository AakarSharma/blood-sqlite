# SQLite file compatibility

Use a local, offline copy of the database. Close every SQLite connection before opening the file in Blood and close Blood before reopening it in SQLite. Both engines can read the same file format, but they use different locks. Replacing a file while another process holds it open can lose writes or leave a journal associated with the wrong file. See [SQLite's locking and rename guidance](https://sqlite.org/howtocorrupt.html).

## Supported snapshots

Blood reads standalone, UTF-8 SQLite 3 main files with power-of-two page sizes from 512 through 65,536 bytes. The CLI reads and writes files up to 1 GiB and treats zero-length files as empty databases. The SQL engine must also understand every table, index and view definition in the file.

| Feature | Handling |
| --- | --- |
| Rowid tables | Signed 64-bit keys, including negative rowids, and integer primary key aliases |
| Records | NULL, signed integers, binary64 reals, UTF-8 text and arbitrary BLOBs |
| Indexes | Ordinary ascending indexes and automatic indexes for supported UNIQUE and PRIMARY KEY constraints |
| Views | Persistent [view definitions](grammar.md#stored-views) in the schema with no B-tree of their own |
| Large data | Multiple B-tree levels, multi-page schemas and overflow chains for table and index records |
| Metadata | Page size, zero-filled page reserves, change counter, schema cookie, persistent cache size, user version, application ID and AUTOINCREMENT state in `sqlite_sequence` |
| Read-only inputs | Auto-vacuum and incremental-vacuum databases, files with SQLite statistics tables, trailing physical pages or data in reserved header or page space |
| Copied WAL pairs | [Explicit read-only WAL snapshot mode](wal.md) for a matched, offline main file and write-ahead log |
| Unsupported inputs | Live SQLite connections, WAL writes, UTF-16, WITHOUT ROWID, virtual tables, triggers and unsupported SQL definitions |

SQLite's `ANALYZE` can create [statistics tables](https://sqlite.org/fileformat2.html#the_sqlite_stat1_table). Blood accepts the standard definitions for `sqlite_stat1` through `sqlite_stat4`. You can query these tables, run read-only PRAGMAs and read the application data. The planner does not use or maintain the statistics, so Blood refuses writes and image export for the entire database.

For a WAL database, use SQLite to create a separate rollback-mode copy or use the [offline WAL reader](wal.md) on a consistent copy of both files. Keep all live journal files with their original database. The ordinary CLI path refuses a database with a `-wal`, `-shm` or `-journal` sidecar.

## How a full load works

1. [reader.blood](../storage/reader.blood) checks the main header, then walks the schema tree rooted at page 1. It follows page numbers from the schema to collect table rows and index keys. Table interior cells contain separators. Index interior cells carry actual records, so the reader visits those records between their left and right children.
2. [record.blood](../storage/record.blood) decodes SQLite varints and the serial type of each field. Overflow payloads are assembled before field decoding. The reader checks cell extents, freeblocks, pointer ranges, duplicate page visits, depth, rowid ordering and payload lengths.
3. [image.blood](../engine/image.blood) parses stored CREATE statements and restores SQL values. An INTEGER PRIMARY KEY occupies a NULL field on disk and gets its value from the rowid. A REAL column may store an exact integer. Old, shorter records receive trailing column defaults. The loader enforces supported CHECK constraints and STRICT types on each restored row. In a STRICT table, an ANY column preserves the stored type. The loader checks the order, rowids and values of stored indexes against the table rows.
4. The [page ownership check](../storage/ownership.blood) tracks every page in the declared database. Each page must belong to one tree or overflow chain, the [freelist](https://sqlite.org/fileformat2.html#the_freelist), the pointer map or the lock-byte region. The reader rejects overlapping ownership, unreferenced pages, cycles, invalid pointers and incorrect freelist counts. A valid header may declare fewer pages than the physical file contains. Blood reads the declared pages and refuses to discard the extra pages by rewriting the file.

These checks do not replace SQLite's full integrity check. For example, the loader reserves pointer-map pages without verifying their reverse links.

## Selective reads

A batch of eligible SELECT statements can use the [range reader](../engine/seek.blood). The CLI opens the file without following a final symlink and checks the open descriptor against the inspected path. It reads the header and schema first, then uses the SQL binder and query planner to identify bounded searches. A [page source](../storage/page_source.blood) can fetch individual pages at their file offsets or borrow them from a memory snapshot. Short reads fail. The CLI rechecks the descriptor, path and sidecars before releasing any output. These checks require the same offline access as a full read.

- For [rowid lookups](../storage/seek.blood), the reader merges overlapping intervals, descends through table separators and decodes matching records. Negative keys and the two signed 64-bit endpoints are valid.
- For [secondary indexes](../storage/index_seek.blood), the reader compares the first key field against the requested intervals. It collects matching keys from leaves and interior pages, fetches the referenced table rows in rowid order and checks that each index entry agrees with its row.
- For joins with bounds on the first source, it loads later sources completely. Queries requiring different access paths on the same table can also load that table completely.

For a batch of [direct column projections](../engine/seek_columns.blood), the reader binds one statement at a time and keeps only its requested fields, output names and key bounds. It gathers the union of matching rows into typed columns. A secondary-index lookup checks each selected rowid and integer key before formatting any output. Only explicit equality qualifies for this shortcut. For instance, `k > 0 AND k < 2` might also match fractional keys. An eligible join looks up the second table by rowid and applies offsets and limits after matching.

The reduced catalog is private to the read-only batch. The ordinary evaluator applies all remaining predicates, projections, grouping and ordering. A query with no usable bound can use a whole-table scan. Unsupported query shapes and explicit integrity checks load the full catalog. A selective read skips the freelist and can succeed even if an unrelated page is damaged.

For secondary indexes over a narrow range of integer keys, the [decoder](../storage/entries.blood) stores ordered rowids together for each key. Full and selective reads both check ordering, rowids and agreement with the underlying table. A mixed or sparse index uses ordinary records.

## Whole-table scans

A batch of simple single-table queries without index bounds can use [typed columns](../storage/columns.blood). The binder identifies the fields needed by every query. The reader checks the complete image, including unused text fields and index entries, and gathers requested integer or text fields into vectors in rowid order. Unsupported records and query shapes use the ordinary evaluator. These vectors belong to one immutable input snapshot and contain no query results.

For a supported file query the reader fetches pages on demand. When consecutive siblings occur on adjacent pages it reads ahead up to 32 KiB. The first leaf gives an estimate of column storage, with an initial allocation budget shared across tables and capped at 8 MiB. Columns can grow beyond this initial budget. The reader tracks page ownership and checks freelist trunks even when it reads the main file in pieces.

## Bounded file edits

For a batch of writes, the [planner](../engine/overlay.blood) can determine every rowid the statements might touch before execution. Eligible operations include updates, deletes and reads bounded by integer primary key literals, inserts with explicit integer keys, and transaction controls. The planner combines the intervals across the entire batch. The engine executes against complete rows in that union and keeps the remaining cells in the immutable input bytes.

### Transactions that cannot commit a change

The CLI simulates transaction boundaries with the same savepoint logic used during execution. It treats every possible write as a change, even if the statement might match zero rows. If a change can reach a commit or the outermost savepoint can release it, the batch requires full validation. A final `ROLLBACK` cannot undo an earlier commit.

When no change can persist, the [selective reader](../engine/file.blood) can load just the rows that a bounded batch could change or query. Each statement still executes against those rows, including reads before and after rollback. The temporary database never reaches the file writer. This path checks the header, reserved bytes and accessed pages. As with bounded SELECTs, it can leave corruption in an unrelated index, freelist or table page undetected. Use a full integrity check when validating an offline copy.

### Transactions that can change the file

The [storage reader](../storage/overlay.blood) still walks every page, validates every record including UTF-8 and rowid aliases, and checks every index entry against its row. The optimization supports plain rowid tables with at most one nonunique integer index and small inline records. More complex constraints, implicit rowid allocation, changing a primary key, large working sets, overflow records and unsupported SQL use the ordinary loader. A later syntax error still allows earlier valid statements to commit.

For an indexed table, the reader first collects the ordered rowids for each integer key. As it walks the table in rowid order, each row must match the next rowid for its key. The reader checks that all lists are exhausted at the end. This detects stale, duplicated, missing and out-of-order entries without building a second copy of the keys.

The reader groups adjacent, validated table cells with consecutive rowids into runs within a single leaf page. For integer indexes, a contiguous run can also be checked as one region against the freeblocks and remaining cells. The reader checks each offset and record length, switching to the general cell reader at a gap or a long header. At each commit, the writer merges the current rows with the saved runs in rowid order and combines their index entries. It splits a run wherever a page fills and adjusts the cell pointers to their new positions. Rollbacks use the same transaction journal as other operations. No file pages are modified in place.

Untouched integer index entries stay in their original lists. The [exporter](../engine/image.blood) counts all preceding keys, smaller rowids with the same key, and prior edits to find each changed record's final position. The writer interleaves these records with the original lists. Changing one integer to text or a value far outside the old range no longer expands the entire index into individual records.

Many consecutive cells on an index leaf share a length, record header and integer key. For cells up to eight bytes long, the reader checks that entire prefix in one comparison and decodes the signed rowid at the end. The writer can reuse the same prefix when emitting sorted rowids. Changes in the key, cell width or encoding end the run. The same ordering and table agreement checks apply to each rowid.

## How saving works

The [writer](../storage/writer.blood) encodes short bulk records directly from the column buffers. The first completed leaf provides an allocation estimate, capped at 8 MiB. Large records use the regular overflow writer. Consecutive integer index entries can share a record layout until the rowid's serial type changes, an edit intervenes or a page fills. The writer still checks the order of every rowid.

[writer.blood](../storage/writer.blood) packs a fresh main file in memory, borrowing rows and sorted index records from the engine. A table page grows its pointer array from the front and its cell data from the back. When a table needs more than one leaf, the writer groups children into parent levels using the largest rowid in each left subtree. Index splits promote one record into the parent and omit it from the children. Large payloads spill into singly linked overflow pages using the thresholds in the [SQLite file format specification](https://sqlite.org/fileformat2.html).

New files use 4,096-byte pages, UTF-8 and schema format 4. Existing files retain their page size and the number of reserved bytes at the end of each page. The writer keeps those bytes zeroed, including the 12-byte reserve used by some Apple SQLite builds. The writer also preserves the [suggested cache size](https://sqlite.org/fileformat2.html#suggested_cache_size) at offset 48. Blood refuses to rewrite data in header bytes 72 through 91 or in page reserves.

Each file replacement increments the 32-bit change counter and writes the same value to the version-valid-for field. Successful schema changes increment the schema cookie. Rolling back restores its earlier value. Ordinary data changes leave the cookie alone.

Saving repacks the entire file and removes free pages. Physical page numbers, schema rowids and free space can change. The input, working catalog and new image must fit in memory. Batch writes inside an explicit transaction to avoid rebuilding the file after each statement.

## Flush policy

The default `--sync full` uses Blood's synced atomic replacement. It writes a private sibling file, requests a flush, renames the file over the target and flushes the parent directory. On macOS the Blood runtime requests `F_FULLFSYNC` with a fallback to `fsync`. SQLite exposes its own [fullfsync setting](https://sqlite.org/pragma.html#pragma_fullfsync). The SQL engines still use different locking, journaling and recovery protocols.

On macOS, `--sync fsync` opts into ordinary POSIX `fsync` on the staging file and parent directory. This gives up the extra request to flush the device cache. A power failure can lose a commit that has already returned. On Linux the default already uses `fsync`. The [macOS implementation](../engine/sync.blood) uses Blood's standard libc interface for file permissions and sync. A directory flush error can occur **after** replacement. Inspect the database before retrying a failed commit.

## Checking interoperability

After building the CLI, run the following from the repository root.

```sh
.local/toolchain/blood --frozen test storage
.local/toolchain/blood --frozen test engine/image_tests.blood engine/seek_tests.blood engine/overlay_tests.blood
python3 tests/storage_interop.py
```

Set `BLOOD_SQLITE` to test a different executable. The Python test uses temporary databases and Python's SQLite library as an independent reader and writer. It checks all eight page sizes, full row contents, SQLite's `PRAGMA integrity_check`, page reserves, freelist damage, commit counters, transactions, analyzed files, STRICT and CHECK constraints, read-only access and failure cases. SQLite is a test dependency only.

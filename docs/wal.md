# Reading an offline SQLite WAL snapshot

Use this mode only with a **matched, offline copy** of a SQLite main file and its write-ahead log (WAL). The two files must come from the same database at the same point in time. A WAL can contain the latest committed data, including the entire schema. Blood cannot prove that a pair belongs together. Matching page sizes, salts and checksums do not establish that relationship.

Use a consistent filesystem snapshot or a pair preserved while all database activity was stopped. Work in a separate directory. Copying the files one at a time while SQLite is writing or checkpointing can mix different states. Keep the original database and its sidecars together. Never remove live sidecars to satisfy the CLI checks. See [SQLite's guidance on backups](https://sqlite.org/howtocorrupt.html).

```sh
build/blood-sqlite --readonly --wal-snapshot copies/app.wal copies/app.db \
  'SELECT name FROM sqlite_schema ORDER BY name;'
```

Pass the WAL path first, then the main file. Supply SQL as the last argument or on stdin. The flag requires `--readonly` and a real main file with both SQLite format-version bytes set to WAL mode. Blood does not search for a WAL. The ordinary CLI path and `Database.from_image` continue to refuse WAL-mode main files.

## Inputs and safety

- Supply two separate, regular, single-link files. The CLI rejects symlinks at either file path and checks file identity, size and timestamps before and after reading. These checks cannot make a live database safe to read.
- The copy must have no `-shm` or `-journal` next to it. An adjacent `MAIN_PATH-wal` is allowed only when passed explicitly with that exact path. Other sidecars beside either input are refused.
- The two inputs together must fit in 1 GiB. The main file must consist of complete pages and its length must agree with any valid in-header page count. The reconstructed image, decoded catalog and query results must fit in memory.
- An explicitly supplied zero-byte WAL means the main file is already checkpointed. Only use that input when the snapshot actually contained an empty WAL. A missing WAL is an error. An empty replacement for a lost WAL can silently omit committed data.

Blood reads the pair into memory without creating locks, journals or shared-memory files. It does not checkpoint, recover or write back either input. SQL runs on a read-only database. The [ordinary SQL and file restrictions](file-format.md) apply to the resulting snapshot.

## Which changes are visible

The [WAL reader](../storage/wal.blood) follows the [SQLite WAL file format](https://sqlite.org/fileformat2.html#the_write_ahead_log). It verifies the 32-byte header, page size, salt values and cumulative checksums. It supports both checksum word orders. Only a complete, verified commit makes its transaction visible. Repeated writes use the last page version, and the size on each commit frame controls growth or truncation.

A partial final frame and complete frames without a commit are ignored. A valid WAL header with no committed frames contributes no changes. When SQLite reuses a WAL, old frames can remain after the current generation. A salt mismatch after a valid commit ends the usable prefix. A mismatch before the first commit, an invalid header, or a complete current-generation frame with a bad checksum fails the operation. The reader also rejects impossible page numbers and growth that would require inventing missing pages. It runs a full database load on the reconstructed bytes.

For verification, run `.local/toolchain/blood --frozen test storage/wal_tests.blood` and `python3 tests/wal_snapshot.py` after building the CLI. Set `BLOOD_SQLITE` to select a different binary.

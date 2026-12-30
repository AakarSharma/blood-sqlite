"""Exercise the Blood CLI against files created and checked by Python's SQLite."""

import os
from contextlib import closing
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CLI = os.environ.get("BLOOD_SQLITE", str(ROOT / "build" / "blood-sqlite"))


class StorageInterop(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "case.db"

    def blood(self, sql, *flags, success=True):
        run = subprocess.run(
            [CLI, *flags, str(self.path)], input=sql, text=True,
            capture_output=True, timeout=30, check=False,
        )
        if success:
            self.assertEqual(run.returncode, 0, run.stderr)
        else:
            self.assertGreater(run.returncode, 0, run.stderr)
            self.assertNotIn("blood trap", run.stderr)
        return run.stdout

    def test_ordered_import_and_file_scan_agree_on_widening_and_text_offsets(self):
        keys = [-32768, 32767, 0, 2**63 - 1, -(2**63), 32768, -32769, 4, 4]
        labels = ["", "café", "λ", "K", "🧭", "café", "猫", "a" * 32]
        rows = [(i * 3 - 700, keys[i % len(keys)], labels[i % len(labels)]) for i in range(1503)]
        values = ",".join(f"({i},{k},'{label}')" for i, k, label in rows)
        setup = (
            "BEGIN; CREATE TABLE t(id INTEGER PRIMARY KEY,k INTEGER,label TEXT);"
            f"INSERT INTO t VALUES{values}; COMMIT;"
        )
        queries = [
            "SELECT id,label,k FROM t ORDER BY k DESC,label,id DESC LIMIT 113 OFFSET 11",
            "SELECT id FROM t ORDER BY label DESC,k,id LIMIT 99 OFFSET 7",
            "SELECT length(label),id FROM t WHERE k<0 ORDER BY id LIMIT 19",
            "SELECT min(k),max(k),count(*) FROM t",
            "SELECT count(*),min(length(label)),sum(length(label)),max(length(label)) FROM t",
        ]
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript(setup)
            expected = "".join(
                "|".join(map(str, record)) + "\n"
                for query in queries for record in db.execute(query)
            )
        sql = ";".join(queries)
        self.assertEqual(self.blood(setup + sql), expected)
        self.assertEqual(self.blood(sql, "--readonly"), expected)
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
            self.assertEqual(db.execute("SELECT * FROM t ORDER BY id").fetchall(), rows)

    def test_cross_engine_schema_evolution(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript("""
                CREATE TABLE orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, item TEXT NOT NULL,
                    units INT CHECK(units>0), UNIQUE(item)
                ) STRICT;
                INSERT INTO orders(item,units) VALUES('tea',2),('coffee',4);
            """)
        self.blood("""
            BEGIN;
            ALTER TABLE orders ADD COLUMN state TEXT DEFAULT 'new' NOT NULL
                CHECK (state IN ('new', 'paid'));
            UPDATE orders SET state='paid' WHERE id=2;
            CREATE TABLE summary AS SELECT item AS "order", units AS n,
                CAST(units*2 AS INTEGER) AS total FROM orders ORDER BY id DESC;
            CREATE INDEX by_state ON orders(state);
            COMMIT;
        """)
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
            self.assertEqual(
                db.execute('SELECT "order", n, total FROM summary ORDER BY rowid').fetchall(),
                [("coffee", 4, 8), ("tea", 2, 4)],
            )
            self.assertEqual(
                [(c[1], c[2]) for c in db.execute("PRAGMA table_info(summary)")],
                [("order", "TEXT"), ("n", "INT"), ("total", "INT")],
            )
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("UPDATE orders SET state='invalid'")
            db.execute("INSERT INTO orders(item,units) VALUES('cocoa',3)")
            db.commit()
        self.assertEqual(
            self.blood("SELECT id,item FROM orders WHERE state='new' ORDER BY id; PRAGMA integrity_check;"),
            "1|tea\n3|cocoa\nok\n",
        )

    def test_persistent_views_keep_their_definitions_and_rebind_after_writes(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript("""
                PRAGMA page_size=512;
                CREATE TABLE items(id INTEGER PRIMARY KEY, item TEXT, qty INT);
                INSERT INTO items VALUES (1,'tea',3), (2,'tea',4), (3,'coffee',1);
                CREATE VIEW totals(name,units) AS
                  SELECT item, sum(qty) FROM items GROUP BY item;
                CREATE VIEW "top sellers" AS SELECT * FROM totals WHERE units > 2;
            """)
            original = dict(db.execute("SELECT name,sql FROM sqlite_schema WHERE type='view'"))
        self.assertEqual(self.blood('SELECT * FROM "top sellers";', "--readonly"), "tea|7\n")
        self.blood("""
            BEGIN;
            UPDATE items SET qty=8 WHERE item='coffee';
            CREATE VIEW IF NOT EXISTS main.popular AS
                SELECT name FROM "top sellers" WHERE units>=8;
            COMMIT;
        """)
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
            self.assertEqual(db.execute("SELECT * FROM popular").fetchall(), [("coffee",)])
            views = dict(db.execute("SELECT name,sql FROM sqlite_schema WHERE type='view' AND rootpage=0"))
            self.assertTrue(views.pop("popular").startswith("CREATE VIEW popular AS"))
            self.assertEqual(views, original)
            db.execute("UPDATE items SET qty=5 WHERE item='tea'")
            db.commit()
        self.assertEqual(self.blood("SELECT name FROM popular ORDER BY name;"), "coffee\ntea\n")
        before = self.path.read_bytes()
        self.blood("DELETE FROM popular;", success=False)
        self.assertEqual(self.path.read_bytes(), before)
        self.blood('DROP VIEW popular; DROP VIEW "top sellers";')
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
            self.assertEqual(db.execute("SELECT name FROM sqlite_schema WHERE type='view'").fetchall(), [("totals",)])

    def test_sqlite_pages_and_indexed_overflow_records(self):
        ids = [-(2**63), *range(-160, 161), 2**63 - 1]
        rows = [
            (n, f"{n}🧭" + "a" * (900 + i % 7 * 251), n / 8, bytes(range(256)) * (513 if i == 7 else 1))
            for i, n in enumerate(ids)
        ]
        for size in (512, 1024, 2048, 4096, 8192, 16384, 32768, 65536):
            with self.subTest(page_size=size):
                self.path = self.path.with_name(f"page-{size}.db")
                with closing(sqlite3.connect(self.path)) as db:
                    db.executescript(f"""
                        PRAGMA page_size={size};
                        PRAGMA user_version=-7;
                        PRAGMA default_cache_size=567;
                        PRAGMA application_id=921;
                        CREATE TABLE items(id INTEGER PRIMARY KEY, tag TEXT UNIQUE, score REAL, raw BLOB);
                        CREATE INDEX by_score ON items(score, tag);
                        CREATE TABLE empty(x);
                    """)
                    db.executemany("INSERT INTO items VALUES (?,?,?,?)", reversed(rows))
                    db.commit()
                    self.assertEqual(db.execute("PRAGMA page_size").fetchone(), (size,))

                self.assertEqual(self.blood("SELECT count(*) FROM items;"), f"{len(rows)}\n")
                probes = "SELECT id FROM items WHERE score BETWEEN -1.5 AND -1 ORDER BY id;"
                self.assertEqual(self.blood(probes), "-12\n-11\n-10\n-9\n-8\n")
                self.assertEqual(self.blood("SELECT id FROM items WHERE id=-9223372036854775808;"), "-9223372036854775808\n")
                original_cache = self.path.read_bytes()[48:52]
                self.blood("INSERT INTO items VALUES (777, 'new', -1.5, X'ff00');")
                self.assertEqual(self.path.read_bytes()[48:52], original_cache)
                with closing(sqlite3.connect(self.path)) as db:
                    self.assertEqual(db.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
                    self.assertEqual(db.execute("PRAGMA page_size").fetchone(), (size,))
                    self.assertEqual(db.execute("PRAGMA user_version").fetchone(), (-7,))
                    self.assertEqual(db.execute("PRAGMA application_id").fetchone(), (921,))
                    self.assertEqual(db.execute("SELECT count(*) FROM empty").fetchone(), (0,))
                    actual = db.execute("SELECT * FROM items ORDER BY id").fetchall()
                    self.assertEqual(actual, sorted(rows + [(777, "new", -1.5, b"\xff\x00")]))

    def test_blood_schema_and_sequence_survive_native_sqlite_writes(self):
        self.blood("""
            CREATE TABLE IF NOT EXISTS main."event log"(id INTEGER PRIMARY KEY AUTOINCREMENT, k TEXT);
            CREATE UNIQUE INDEX IF NOT EXISTS main.[event key] ON "event log"(k);
            INSERT INTO "event log" VALUES (100,'a'), (-1,'b');
            DELETE FROM "event log" WHERE id=100;
        """)
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
            row = db.execute('INSERT INTO "event log"(k) VALUES (?)', ("c",))
            self.assertEqual(row.lastrowid, 101)
            db.commit()
        before = self.path.read_bytes()
        sql = 'SELECT id FROM "event log" WHERE k=\'c\';'
        self.assertEqual(self.blood(sql, "--readonly"), "101\n")
        self.assertEqual(before, self.path.read_bytes())

    def test_header_versions_follow_commits_and_schema_changes(self):
        def versions():
            data = self.path.read_bytes()
            counter, cookie, valid_for = (int.from_bytes(data[i:i+4], "big") for i in (24, 40, 92))
            self.assertEqual(counter, valid_for)
            return counter, cookie

        self.blood("CREATE TABLE t(id INTEGER PRIMARY KEY);")
        self.assertEqual(versions(), (1, 1))
        initial = self.path.read_bytes()
        self.blood("CREATE TABLE IF NOT EXISTS t(id INTEGER); DROP INDEX IF EXISTS missing;")
        self.blood("BEGIN; CREATE INDEX ix ON t(id); INSERT INTO t VALUES(10); ROLLBACK;")
        self.assertEqual(self.path.read_bytes(), initial)
        self.blood("BEGIN; INSERT INTO t VALUES(1); INSERT INTO t VALUES(2); COMMIT;")
        self.assertEqual(versions(), (2, 1))
        self.blood("BEGIN; CREATE INDEX ix ON t(id); SAVEPOINT s; DROP INDEX ix; ROLLBACK TO s; COMMIT;")
        self.assertEqual(versions(), (3, 2))
        self.blood("DROP INDEX ix; DROP TABLE t;")
        self.assertEqual(versions(), (5, 4))
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("PRAGMA schema_version").fetchone(), (4,))
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))

    def test_zeroed_twelve_byte_page_reserves_survive_repacking(self):
        self.blood("PRAGMA user_version=1;")
        page = bytearray(self.path.read_bytes())
        self.assertEqual(len(page), 4096)
        page[20] = 12
        page[105:107] = (4096 - 12).to_bytes(2, "big")
        self.path.write_bytes(page)
        self.blood("CREATE TABLE t(id INTEGER PRIMARY KEY, s TEXT UNIQUE);")
        with closing(sqlite3.connect(self.path)) as db:
            db.executemany("INSERT INTO t(s) VALUES(?)", [(str(i) * 4000,) for i in range(30)])
            db.commit()
        self.blood("INSERT INTO t(s) VALUES ('more');")
        data = bytearray(self.path.read_bytes())
        self.assertEqual(data[20], 12)
        for end in range(4096, len(data) + 1, 4096):
            self.assertEqual(data[end - 12:end], bytes(12))
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
            self.assertEqual(db.execute("SELECT count(*) FROM t").fetchone(), (31,))
        data[-1] = 9
        self.path.write_bytes(data)
        self.assertEqual(self.blood("SELECT count(*) FROM t;"), "31\n")
        self.blood("DELETE FROM t;", success=False)
        self.assertEqual(self.path.read_bytes(), data)

    def test_native_freelist_repacking_and_damaged_page_ownership(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript("""
                PRAGMA page_size=512;
                PRAGMA auto_vacuum=NONE;
                CREATE TABLE live(id INTEGER PRIMARY KEY, code TEXT UNIQUE, data BLOB);
                INSERT INTO live VALUES(42, 'kept', zeroblob(7050));
                CREATE TABLE scratch(data BLOB);
                INSERT INTO scratch VALUES(zeroblob(650000));
                DROP TABLE scratch;
            """)
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
            self.assertGreater(db.execute("PRAGMA freelist_count").fetchone()[0], 1000)
            roots = dict(db.execute("SELECT name,rootpage FROM sqlite_schema"))
        original = self.path.read_bytes()

        def number(at):
            return int.from_bytes(original[at:at+4], "big")

        pages, head, count = number(28), number(32), number(36)
        trunk = (head - 1) * 512
        self.assertNotEqual(number(trunk), 0)
        populated = trunk if number(trunk + 4) >= 2 else (number(trunk) - 1) * 512
        leaves = number(populated + 4)
        self.assertGreaterEqual(leaves, 2)
        first_leaf = populated + 8
        cases = {
            "missing trunk": [(32, 0)],
            "trunk out of range": [(32, pages + 1)],
            "trunk cycle": [(trunk, head)],
            "invalid successor": [(trunk, pages + 1)],
            "short chain": [(trunk, 0)],
            "too many pointers": [(populated + 4, 127)],
            "invalid count": [(36, pages)],
            "zero page": [(first_leaf, 0)],
            "leaf out of range": [(first_leaf, pages + 1)],
            "schema page": [(first_leaf, 1)],
            "table page": [(first_leaf, roots["live"])],
            "index page": [(first_leaf, roots["sqlite_autoindex_live_1"])],
            "reused trunk": [(first_leaf, head)],
            "repeated leaf": [(first_leaf, number(first_leaf + 4))],
            "orphan page": [(36, count - 1), (populated + 4, leaves - 1)],
        }
        query = "SELECT code FROM live WHERE id=42;"
        for case, edits in cases.items():
            with self.subTest(case=case):
                damaged = bytearray(original)
                for at, value in edits:
                    damaged[at:at+4] = value.to_bytes(4, "big")
                self.path.write_bytes(damaged)
                if case == "trunk cycle":
                    self.assertEqual(self.blood(query, "--readonly"), "kept\n")
                self.blood("PRAGMA integrity_check;", success=False)
                self.blood("DELETE FROM live;", success=False)
                self.assertEqual(self.path.read_bytes(), damaged)

        trailing = original + bytes(512)
        self.path.write_bytes(trailing)
        self.assertEqual(self.blood("SELECT code FROM live;"), "kept\n")
        self.blood("DELETE FROM live;", success=False)
        self.assertEqual(self.path.read_bytes(), trailing)

        self.path.write_bytes(original)
        self.blood("INSERT INTO live VALUES(43,'new',NULL);")
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
            self.assertEqual(db.execute("PRAGMA freelist_count").fetchone(), (0,))
            self.assertEqual(db.execute("SELECT * FROM live ORDER BY id").fetchall(),
                             [(42, "kept", bytes(7050)), (43, "new", None)])

    def test_auto_vacuum_files_are_read_only(self):
        for mode in (1, 2):
            with self.subTest(auto_vacuum=mode):
                self.path = self.path.with_name(f"vacuum-{mode}.db")
                with closing(sqlite3.connect(self.path)) as db:
                    db.executescript(f"""
                        PRAGMA page_size=512;
                        PRAGMA auto_vacuum={mode};
                        CREATE TABLE t(n);
                        INSERT INTO t VALUES(9);
                        CREATE TABLE big(v);
                        INSERT INTO big VALUES(zeroblob(160000));
                        CREATE TABLE temp_data(v);
                        INSERT INTO temp_data VALUES(zeroblob(240000));
                        DROP TABLE temp_data;
                    """)
                    self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
                    self.assertGreater(db.execute("PRAGMA page_count").fetchone()[0], 300)
                    if mode == 2:
                        self.assertGreater(db.execute("PRAGMA freelist_count").fetchone()[0], 300)
                data = self.path.read_bytes()
                self.assertEqual(self.blood("PRAGMA auto_vacuum; SELECT * FROM t;"), f"{mode}\n9\n")
                self.blood("DELETE FROM t;", success=False)
                self.assertEqual(self.path.read_bytes(), data)

    def test_analyzed_files_allow_reads_and_reject_writes(self):
        stats = "SELECT tbl, idx, stat FROM sqlite_stat1 ORDER BY tbl, idx;"
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript("""
                CREATE TABLE t(id INTEGER PRIMARY KEY, tag TEXT);
                CREATE INDEX by_tag ON t(tag);
                CREATE TABLE u(n);
                INSERT INTO t VALUES(1, 'x'), (2, 'y'), (3, 'x');
                INSERT INTO u VALUES(2);
                ANALYZE;
            """)
            expected = "".join(f"{tbl}|{idx or ''}|{stat}\n" for tbl, idx, stat in db.execute(stats))
        original = self.path.read_bytes()
        self.assertEqual(self.blood(stats, "--readonly"), expected)
        self.assertEqual(self.blood("SELECT id FROM t WHERE tag='x' ORDER BY id;"), "1\n3\n")
        self.assertEqual(self.blood("SELECT name FROM sqlite_schema WHERE name='sqlite_stat1';"), "sqlite_stat1\n")
        self.assertEqual(self.blood("PRAGMA integrity_check;"), "ok\n")
        for sql in (
            "INSERT INTO t VALUES(4,'z');",
            "BEGIN; DELETE FROM u; COMMIT;",
            "DROP TABLE t;",
            "UPDATE sqlite_stat1 SET stat='false';",
            "PRAGMA user_version=2;",
        ):
            with self.subTest(sql=sql):
                self.blood(sql, success=False)
                self.assertEqual(self.path.read_bytes(), original)

    @unittest.skipIf(sqlite3.sqlite_version_info < (3, 37, 0), "requires SQLite STRICT tables")
    def test_strict_checks_and_storage_classes_survive_rewrites(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript("""
                CREATE TABLE t(id INTEGER PRIMARY KEY, n INT CHECK(n>id), x REAL, v ANY) STRICT;
                CREATE INDEX by_n ON t(n);
                INSERT INTO t VALUES(2,3,7,'004');
                ALTER TABLE t ADD COLUMN bonus REAL CHECK(bonus >= 1) DEFAULT 3;
            """)
        self.assertEqual(self.blood("SELECT typeof(x), typeof(v), v FROM t WHERE n=3;"), "real|text|004\n")
        self.blood("INSERT INTO t(id,n,x,v) VALUES(3,4,8,x'01ff');")
        valid = self.path.read_bytes()
        for sql in ("UPDATE t SET n=1;", "INSERT INTO t VALUES(4,'bad',9,10,1);"):
            self.blood(sql, success=False)
            self.assertEqual(self.path.read_bytes(), valid)
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
            self.assertEqual(db.execute("SELECT * FROM t ORDER BY id").fetchall(),
                             [(2, 3, 7.0, "004", 3.0), (3, 4, 8.0, b"\x01\xff", 3.0)])
            db.executescript("PRAGMA ignore_check_constraints=ON; INSERT INTO t VALUES(4,1,42,NULL,3);")
        invalid = self.path.read_bytes()
        for sql in ("SELECT * FROM t;", "SELECT * FROM t WHERE id=4;", "SELECT * FROM t WHERE n=1;",
                    "DELETE FROM t;"):
            with self.subTest(sql=sql):
                self.blood(sql, success=False)
                self.assertEqual(self.path.read_bytes(), invalid)

    def test_savepoint_and_rollback_survive_reopen(self):
        self.blood("""
            CREATE TABLE t(n INTEGER PRIMARY KEY);
            BEGIN;
            INSERT INTO t VALUES (1);
            SAVEPOINT nested;
            INSERT INTO t VALUES (2);
            ROLLBACK TO nested;
            RELEASE nested;
            COMMIT;
            BEGIN;
            DELETE FROM t;
            ROLLBACK;
        """)
        self.blood("BEGIN; INSERT INTO t VALUES (3); INSERT INTO t VALUES (1);", success=False)
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("SELECT n FROM t").fetchall(), [(1,)])

    def test_only_committed_statements_survive_later_errors_and_eof(self):
        self.blood("""
            CREATE TABLE t(n INTEGER PRIMARY KEY);
            INSERT INTO t VALUES (1);
            BEGIN;
            INSERT INTO t VALUES (2);
            COMMIT;
            INSERT INTO t VALUES (1);
        """, success=False)
        self.blood("BEGIN; INSERT INTO t VALUES (3);")
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("SELECT n FROM t ORDER BY n").fetchall(), [(1,), (2,)])

    def test_bounded_reads_preserve_noninteger_index_matches_and_statement_boundaries(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript("""
                CREATE TABLE t(id INTEGER PRIMARY KEY, k INTEGER, v TEXT);
                CREATE INDEX lookup ON t(k);
                INSERT INTO t VALUES (1,0.25,'a'),(2,1,'b'),(3,1.5,'c'),(4,2,'d'),(5,'abc','e');
            """)
            for predicate in ["k > 0 AND k < 2", "k > 9223372036854775806", "k = 1", "k IS 2"]:
                sql = f"SELECT id, v FROM t WHERE {predicate} ORDER BY id;"
                expected = "".join(f"{i}|{v}\n" for i, v in db.execute(sql))
                self.assertEqual(self.blood(sql, "--readonly"), expected)
        first = "SELECT v FROM t WHERE k = 1;"
        self.assertEqual(self.blood(first + " UPDATE t SET v='β' WHERE id=2;" + first), "b\nβ\n")
        self.blood(first + " UPDATE t SET v='kept' WHERE id=2; SELECT FROM;", success=False)
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute(first).fetchall(), [("kept",)])
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))

    def test_no_write_when_readonly_or_sidecars_present(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("CREATE TABLE t(n)")
        original = self.path.read_bytes()
        write = "INSERT INTO t VALUES (1);"
        self.blood(write, "--readonly", success=False)
        self.assertEqual(self.path.read_bytes(), original)
        for suffix in ("-wal", "-shm", "-journal"):
            with self.subTest(suffix=suffix):
                sidecar = Path(str(self.path) + suffix)
                sidecar.write_bytes(b"preserve")
                self.blood(write, success=False)
                self.assertEqual(self.path.read_bytes(), original)
                self.assertEqual(sidecar.read_bytes(), b"preserve")
                sidecar.unlink()

    @unittest.skipUnless(os.name == "posix", "requires POSIX links and flock")
    def test_refuses_aliased_and_locked_files(self):
        import fcntl

        with closing(sqlite3.connect(self.path)) as db:
            db.execute("CREATE TABLE t(n)")
        original = self.path.read_bytes()
        write = "INSERT INTO t VALUES (1);"
        database = self.path
        self.path = database.with_name("alias.db")
        self.path.symlink_to(database)
        self.blood(write, success=False)
        self.path.unlink()
        os.link(database, self.path)
        self.blood(write, success=False)
        self.path.unlink()
        self.path = database
        with database.with_name(f".{database.name}.lock").open("a+b") as sentinel:
            fcntl.flock(sentinel, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.blood(write, success=False)
        self.assertEqual(database.read_bytes(), original)

    def test_file_scans_handle_wildcards_aliases_hidden_rowids_and_empty_tables(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript("""
                CREATE TABLE t(id INTEGER PRIMARY KEY, a INTEGER, label TEXT, k INTEGER);
                CREATE TABLE plain(x TEXT);
                CREATE TABLE empty(n INTEGER);
                INSERT INTO plain(rowid,x) VALUES(-9,'red'), (4,'blue');
                CREATE INDEX i ON t(k);
            """)
            db.executemany("INSERT INTO t VALUES(?,?,?,?)", (
                (n, 2 * n, f"café-{n}", n % 7) for n in range(-900, 901)
            ))
            db.commit()
            queries = [
                "SELECT count(*),sum(a),min(a),max(a) FROM t",
                "SELECT x.* FROM t AS x ORDER BY a DESC LIMIT 3",
                "SELECT * FROM t ORDER BY id LIMIT 3",
                "SELECT label AS s, length(label) FROM t WHERE a>=1700 ORDER BY s LIMIT 4",
                "SELECT k, count(*), sum(a) FROM t GROUP BY 1 ORDER BY 1",
                "SELECT _rowid_,x FROM plain ORDER BY rowid",
                "SELECT count(*),sum(n) FROM empty",
            ]
            expected = "".join(
                "|".join("" if field is None else str(field) for field in row) + "\n"
                for query in queries for row in db.execute(query)
            )
        before = self.path.read_bytes()
        script = ";\n".join(queries) + ";"
        self.assertEqual(self.blood(script, "--readonly"), expected)
        self.assertEqual(self.blood(script), expected)
        self.assertEqual(before, self.path.read_bytes())

    def test_bounded_edits_keep_untouched_rows_across_savepoints_and_failures(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript("""
                PRAGMA page_size=512;
                CREATE TABLE t(id INTEGER PRIMARY KEY, k INTEGER, s TEXT, b BLOB);
                CREATE TABLE other(x);
                INSERT INTO other VALUES('kept');
                CREATE INDEX i ON t(k);
            """)
            db.executemany("INSERT INTO t VALUES (?,?,?,?)", (
                (n, n % 7, f"row-{n}", bytes([n % 251])) for n in range(-900, 901)
            ))
            db.commit()
        original = self.path.read_bytes()
        self.blood("BEGIN; DELETE FROM t WHERE id>=880; ROLLBACK;")
        self.blood("UPDATE t SET k=1 WHERE id=10000;")
        self.assertEqual(self.path.read_bytes(), original)
        self.blood("""
            SAVEPOINT batch;
            UPDATE t SET k=k+7 WHERE id BETWEEN 7 AND 21;
            SAVEPOINT inner_batch;
            DELETE FROM t WHERE id>=20;
            ROLLBACK TO inner_batch;
            RELEASE inner_batch;
            RELEASE batch;
            BEGIN;
            DELETE FROM t WHERE id=30;
            INSERT INTO t VALUES(1001,0,'new',NULL);
            COMMIT;
            UPDATE t SET k='text' WHERE id=1001;
            INSERT INTO t VALUES (11,42,NULL,NULL);
        """, success=False)
        with closing(sqlite3.connect(self.path)) as db:
            expected = [
                (n, n % 7 + (7 if 7 <= n <= 21 else 0), f"row-{n}", bytes([n % 251]))
                for n in range(-900, 901) if n != 30
            ] + [(1001, "text", "new", None)]
            self.assertEqual(db.execute("SELECT * FROM t ORDER BY id").fetchall(), expected)
            self.assertEqual(db.execute("SELECT * FROM other").fetchall(), [("kept",)])
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))

    def test_malformed_unselected_record_prevents_a_narrow_edit(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript("CREATE TABLE t(id INTEGER PRIMARY KEY, s TEXT);")
            db.executemany("INSERT INTO t VALUES (?,?)", ((i, f"payload-{i:04d}") for i in range(500)))
            db.commit()
        original = self.path.read_bytes()
        self.assertEqual(original.count(b"payload-0400"), 1)
        damaged = original.replace(b"payload-0400", b"pay\xffoad-0400")
        self.path.write_bytes(damaged)
        self.blood("SELECT count(*) FROM t;", "--readonly", success=False)
        self.blood("UPDATE t SET s='changed' WHERE id=4;", success=False)
        self.assertEqual(self.path.read_bytes(), damaged)

    def test_rejects_corrupt_files_and_unsupported_schema_without_replacing_them(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("CREATE TABLE t(a)")
            original = self.path.read_bytes()
            db.execute("CREATE TRIGGER log AFTER INSERT ON t BEGIN SELECT 1; END")
        unsupported = self.path.read_bytes()
        wal = original[:18] + b"\x02\x02" + original[20:]
        for image in (unsupported, original[:-1], wal, b"broken"):
            self.path.write_bytes(image)
            self.blood("CREATE TABLE u(x);", success=False)
            self.assertEqual(self.path.read_bytes(), image)


if __name__ == "__main__":
    unittest.main()

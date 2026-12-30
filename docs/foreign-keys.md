# Immediate foreign keys

Blood supports immediate `NO ACTION` foreign keys on ordinary rowid tables. Enable enforcement on each connection **before** starting a transaction. Each CLI invocation creates a new connection with enforcement off. The setting lives on the connection and changing it during a transaction has no effect.

```sql
PRAGMA foreign_keys = ON;
CREATE TABLE account(id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE invoice(
    id INTEGER PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES account(id)
);
INSERT INTO account VALUES (7, 'North');
INSERT INTO invoice VALUES (1, 7);
PRAGMA foreign_key_list(invoice);
PRAGMA foreign_key_check;
```

With these rows, `DELETE FROM account WHERE id=7` fails. Deleting the invoice first lets the account deletion succeed.

## Which keys match

Both column-level `REFERENCES` and table-level `FOREIGN KEY` declarations work. Omitting the parent column list selects the declared primary key in declaration order. An explicit target must name a primary key or all columns of one unique constraint or unique index. A hidden rowid is ineligible. An explicitly named INTEGER PRIMARY KEY is eligible.

For composite keys, any NULL child component satisfies the reference. Otherwise Blood applies the parent columns' affinities to the child values and checks the parent key with binary comparisons. Matching column types are the most portable choice. In testing, SQLite could accept a mixed-type parent deletion that left a violation visible to `foreign_key_check`. Blood checks parent removals with the same affinity rules it uses for inserts and reports.

## Checks and limits

- `PRAGMA foreign_keys` reports the current connection setting.
- `PRAGMA foreign_key_list(invoice)` lists each declared key, its component columns and its actions. IDs run in reverse declaration order, starting at zero.
- `PRAGMA foreign_key_check` reports the child table, rowid, parent name and key ID for each orphan. Supplying a table name limits the check to references declared by that child. The check also works when enforcement is off. A missing parent produces violations for non-NULL keys. An existing parent without the required unique key causes a mismatch error.

[The checker](../engine/foreign_keys.blood) uses the statement's undo records to identify changed child rows and removed parent keys. It validates the final statement state, so a multi-row insert can satisfy a self-reference in a later row. A violation reverses the whole statement even with `OR IGNORE`. Earlier successful statements remain in the transaction. Existing orphans do not block unrelated column updates. Repairing one orphan cannot excuse a new violation. Removing parent keys may require a scan of the referencing table.

For an UPSERT with multiple `DO UPDATE` branches, Blood rechecks an updated row if any branch assigns the child key. On a database with pre-existing orphans, this can reject an unrelated update to an orphan even when the chosen branch leaves its key alone.

Blood accepts omitted actions, explicit `ON UPDATE NO ACTION` or `ON DELETE NO ACTION`, and `NOT DEFERRABLE INITIALLY IMMEDIATE`. It rejects declarations requiring cascades, `RESTRICT`, `SET NULL`, `SET DEFAULT`, deferred checks or custom collations. Files whose stored schema requires unsupported syntax cannot be opened. Use [SQLite's foreign key documentation](https://sqlite.org/foreignkeys.html) for the full SQLite behavior and [file compatibility](file-format.md) for the offline access requirements.

Run `.local/toolchain/blood --frozen test engine/foreign_key_tests.blood` for engine checks and `python3 tests/foreign_keys.py` after building the CLI for interoperability tests.

BLOOD ?= $(firstword $(wildcard .local/bin/blood .local/toolchain/blood) blood)
PYTHON ?= python3
BINARY := build/blood-sqlite
SOURCES := $(wildcard *.blood engine/*.blood storage/*.blood examples/*.blood) package.lock

.PHONY: all bootstrap sqlite-reference check test unit integration bench bench-quick sanitize clean

all: $(BINARY)

bootstrap:
	./scripts/bootstrap.sh

sqlite-reference:
	$(PYTHON) scripts/build_sqlite.py

$(BINARY): $(SOURCES)
	mkdir -p build
	$(BLOOD) --frozen build --release --opt 3 -o $@

check:
	$(BLOOD) --frozen check
	$(BLOOD) --frozen lint

unit: check
	$(BLOOD) --frozen test --release
	$(PYTHON) -m unittest discover -s bench
	$(PYTHON) -m unittest discover -s tests

integration: $(BINARY)
	$(PYTHON) tests/cli.py
	$(PYTHON) tests/interactive.py
	$(PYTHON) tests/storage_interop.py
	$(PYTHON) tests/page_commits.py
	BLOOD="$(BLOOD)" $(PYTHON) tests/positioned_reads.py
	BLOOD="$(BLOOD)" $(PYTHON) tests/journal_recovery.py
	$(PYTHON) tests/wal_snapshot.py
	$(PYTHON) tests/window_sql.py
	$(PYTHON) tests/json_sql.py
	$(PYTHON) tests/datetime_sql.py
	$(PYTHON) tests/transactions.py
	$(PYTHON) tests/foreign_keys.py
	$(PYTHON) tests/differential.py

test: unit integration

sanitize:
	$(BLOOD) --frozen test --release --asan
	$(BLOOD) --frozen test --release --ubsan

bench: $(BINARY)
	$(PYTHON) bench/run.py

bench-quick: $(BINARY)
	$(PYTHON) bench/run.py --quick

clean:
	rm -f $(BINARY)

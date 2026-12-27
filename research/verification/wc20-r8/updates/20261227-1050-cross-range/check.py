"""Synthetic R8 split-index moves with one transaction for key and ID journal."""
from collections import Counter
from contextlib import closing
from itertools import product
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

SIZE = 160
SPLIT = 1 << (SIZE - 1)
KEYS = (0, SPLIT - 1, SPLIT, (1 << SIZE) - 1)
SCHEMA = """
create table low (key blob primary key);
create table high (key blob primary key);
create table journal (request text primary key, src blob, dst blob, outcome text);
"""


def key(value):
    return value.to_bytes(SIZE // 8, "big")


def table(value):
    return "low" if value < SPLIT else "high"


def initialize(db, values):
    db.executescript(SCHEMA)
    with db:
        for value in values:
            db.execute(f"insert into {table(value)} values (?)", (key(value),))


def apply(db, request, source, destination, interrupt=None):
    src, dst = key(source), key(destination)
    db.execute("begin immediate")
    old = db.execute("select src,dst,outcome from journal where request=?",
                     (request,)).fetchone()
    if old is not None:
        db.rollback()
        return old[2] if old[:2] == (src, dst) else "conflict"
    source_ok = db.execute(f"select 1 from {table(source)} where key=?", (src,)).fetchone()
    destination_used = db.execute(f"select 1 from {table(destination)} where key=?",
                                  (dst,)).fetchone()
    if source_ok is None or destination_used is not None:
        outcome = "refused"
    else:
        db.execute(f"delete from {table(source)} where key=?", (src,))
        if interrupt == "after_delete":
            db.rollback()
            return "unknown"
        db.execute(f"insert into {table(destination)} values (?)", (dst,))
        outcome = "moved"
    db.execute("insert into journal values (?,?,?,?)", (request, src, dst, outcome))
    db.commit()
    return "unknown" if interrupt == "after_commit" else outcome


def current(db):
    low = [int.from_bytes(row[0], "big") for row in db.execute("select key from low order by key")]
    high = [int.from_bytes(row[0], "big") for row in db.execute("select key from high order by key")]
    assert all(x < SPLIT for x in low) and all(x >= SPLIT for x in high)
    return low + high


def model(initial, moves):
    keys = set(initial)
    seen = {}
    outputs = []
    for request, source, destination in moves:
        if request in seen:
            old_source, old_destination, outcome = seen[request]
            outputs.append(outcome if (source, destination) == (old_source, old_destination) else "conflict")
            continue
        movable = source in keys and destination not in keys
        if movable:
            keys = keys.difference({source}).union({destination})
        outcome = "moved" if movable else "refused"
        seen[request] = source, destination, outcome
        outputs.append(outcome)
    return sorted(keys), outputs


move_domain = [(src, dst) for src, dst in product(KEYS, repeat=2) if table(src) != table(dst)]
counts = Counter()
for mask, first, second, same_id in product(range(16), move_domain, move_domain, (False, True)):
    initial = {value for i, value in enumerate(KEYS) if mask & (1 << i)}
    entries = [("one", *first), ("one" if same_id else "two", *second)]
    expected_keys, expected_results = model(initial, entries)
    with closing(sqlite3.connect(":memory:")) as db:
        initialize(db, initial)
        assert [apply(db, *entry) for entry in entries] == expected_results
        assert current(db) == expected_keys and len(expected_keys) == len(initial)
        counts.update(expected_results)
        counts["conditions"] += 1

for source, destination in move_domain:
    for point in ("after_delete", "after_commit"):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "test.db"
            with sqlite3.connect(path) as db:
                initialize(db, {source})
                assert apply(db, "one", source, destination, interrupt=point) == "unknown"
            db.close()
            with sqlite3.connect(path) as reopened:
                assert current(reopened) == ([source] if point == "after_delete" else [destination])
                assert apply(reopened, "one", source, destination) == "moved"
                assert current(reopened) == [destination]
            reopened.close()
        counts["reopen_conditions"] += 1
print(json.dumps(counts, sort_keys=True))

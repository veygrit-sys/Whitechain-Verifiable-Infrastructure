"""Synthetic SQLite WAL snapshot split with durable, idempotent publication."""
from contextlib import closing
import json
import os
from pathlib import Path
import random
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

SPACE = 1 << 160
CUT = SPACE // 2


def key(value):
    return value.to_bytes(20, "big")


def setup(db, base, updates, prefix):
    with closing(sqlite3.connect(db)) as c, c:
        c.execute("PRAGMA journal_mode=WAL")
        c.executescript("""
            CREATE TABLE live(k BLOB PRIMARY KEY);
            CREATE TABLE shadow(side INTEGER, k BLOB PRIMARY KEY);
            CREATE TABLE tail(seq INTEGER PRIMARY KEY, k BLOB, add_key INTEGER);
            CREATE TABLE head(name TEXT PRIMARY KEY, generation INTEGER, position INTEGER);
        """)
        c.executemany("INSERT INTO live VALUES (?)", [(key(k),) for k in base])
        c.executemany("INSERT INTO shadow VALUES (?,?)", [(k >= CUT, key(k)) for k in base])
        c.executemany("INSERT INTO tail VALUES (?,?,?)",
                      [(i, key(k), add) for i, (k, add) in enumerate(updates, 1)])
        c.executemany("INSERT INTO head VALUES (?,?,?)", [("active", 0, prefix), ("staged", 1, 0)])


def publish(db, interruption):
    with closing(sqlite3.connect(db, isolation_level=None)) as c:
        c.execute("PRAGMA synchronous=FULL")
        c.execute("BEGIN IMMEDIATE")
        generation, _ = c.execute("SELECT generation,position FROM head WHERE name='active'").fetchone()
        if generation == 1:
            c.execute("ROLLBACK")
            return
        position, = c.execute("SELECT position FROM head WHERE name='staged'").fetchone()
        updates = c.execute("SELECT seq,k,add_key FROM tail WHERE seq>? ORDER BY seq", (position,))
        for i, k, add in updates:
            if add:
                c.execute("INSERT OR IGNORE INTO shadow VALUES (?,?)", (k >= key(CUT), k))
            else:
                c.execute("DELETE FROM shadow WHERE k=?", (k,))
            position = i
        if interruption == "after_replay":
            os._exit(19)
        c.execute("UPDATE head SET position=? WHERE name='staged'", (position,))
        c.execute("UPDATE head SET generation=1,position=? WHERE name='active'", (position,))
        if interruption == "before_commit":
            os._exit(19)
        c.execute("COMMIT")
        if interruption == "after_commit":
            os._exit(19)


def visible(db):
    with closing(sqlite3.connect(db)) as c:
        c.execute("BEGIN")
        generation, position = c.execute("SELECT generation,position FROM head WHERE name='active'").fetchone()
        if generation == 0:
            return generation, position, c.execute("SELECT k FROM live ORDER BY k").fetchall()
        return generation, position, c.execute("SELECT k FROM shadow ORDER BY side,k").fetchall()


def reference(base, updates):
    final = set(base)
    for key_value, added in updates:
        if added:
            final.add(key_value)
        else:
            final.discard(key_value)
    return [(key(k),) for k in sorted(final)]


def evaluate():
    rng = random.Random(1450)
    keys = [0, CUT-1, CUT, CUT+1, SPACE-1] + [rng.randrange(SPACE) for _ in range(40)]
    patterns = [[], [(CUT, True), (CUT, False)]] + [
        [(rng.choice(keys), rng.choice((False, True))) for _ in range(120)] for _ in range(10)]
    trial = 0
    with TemporaryDirectory() as folder:
        for i, updates in enumerate(patterns):
            base = set(keys[::2])
            for phase in ("after_replay", "before_commit", "after_commit"):
                path = Path(folder) / f"{i}-{phase}.db"
                setup(path, base, updates, 0)
                first = visible(path)
                for _ in range(2):
                    result = subprocess.run([sys.executable, __file__, str(path), phase], check=False)
                    assert result.returncode == (19 if phase != "after_commit" or _ == 0 else 0)
                    target = (1, len(updates), reference(base, updates)) if phase == "after_commit" else first
                    assert visible(path) == target
                publish(path, "")
                assert visible(path) == (1, len(updates), reference(base, updates))
                publish(path, "")
                assert visible(path) == (1, len(updates), reference(base, updates))
                trial += 1
    print(json.dumps({"cases":trial,"reopen_after_exit_attempts":2*trial,
                      "process_exit_cases":60,"all_equal":True}))


if __name__ == "__main__":
    if len(sys.argv) == 3:
        publish(sys.argv[1], sys.argv[2])
    else:
        evaluate()

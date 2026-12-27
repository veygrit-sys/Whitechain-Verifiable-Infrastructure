"""Cross-range process death with a pinned concurrent reader."""
from contextlib import closing
from itertools import product
import json
from pathlib import Path
import select
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

prior = Path(__file__).with_name("prior.py")
scope = {}
exec(compile(prior.read_text().split("move_domain =", 1)[0], str(prior), "exec"), scope)
initialize, records, apply, table = (scope[k] for k in ("initialize", "current", "apply", "table"))


class Worker(sqlite3.Connection):
    def cut(self):
        print("cut", flush=True)
        sys.stdin.read(1)

    def execute(self, sql, parameters=()):
        result = super().execute(sql, parameters)
        if self.point == "before_commit" and sql.startswith("delete from"):
            self.cut()
        return result

    def commit(self):
        super().commit()
        if self.point == "after_commit":
            self.cut()


def work(path, source, destination, point):
    with closing(sqlite3.connect(path, factory=Worker)) as db:
        db.point = point
        apply(db, "move", source, destination)


def trial(path, source, destination, point):
    with closing(sqlite3.connect(path)) as reader:
        assert reader.execute("PRAGMA journal_mode=WAL").fetchone() == ("wal",)
        initialize(reader, {source})
        reader.execute("BEGIN")
        assert records(reader) == [source]
        with subprocess.Popen([sys.executable, "-B", __file__, str(path),
                               str(source), str(destination), point],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as child:
            try:
                assert select.select([child.stdout], [], [], 5)[0]
                assert child.stdout.readline().strip() == "cut"
                assert records(reader) == [source]
                assert reader.execute("SELECT count(*) FROM journal").fetchone() == (0,)
                child.kill()
                assert child.wait(5) == -9
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait(5)
        assert records(reader) == [source]
        with closing(sqlite3.connect(path)) as reopened:
            committed = point == "after_commit"
            assert records(reopened) == ([destination] if committed else [source])
            assert reopened.execute("SELECT count(*) FROM journal").fetchone() == (int(committed),)
            assert apply(reopened, "move", source, destination) == "moved"
            assert records(reopened) == [destination]
            assert reopened.execute("SELECT count(*) FROM journal").fetchone() == (1,)
            assert reopened.execute("PRAGMA quick_check").fetchone() == ("ok",)
        reader.rollback()
        assert records(reader) == [destination]


def main():
    count = 0
    for source, destination, point in product(scope["KEYS"], scope["KEYS"],
                                             ("before_commit", "after_commit")):
        if table(source) == table(destination):
            continue
        with TemporaryDirectory() as tmp:
            trial(Path(tmp) / "test.db", source, destination, point)
        count += 1
    print(json.dumps(dict(conditions=count, sqlite=sqlite3.sqlite_version, sigkill=count)))


if __name__ == "__main__":
    if len(sys.argv) == 5:
        work(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    else:
        main()

"""Offline walkthrough of restart.py with a disposable database per crash."""
import argparse
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

from restart import db, pay, snapshot

HERE = Path(__file__).resolve().parent
STOPS = ("record", "debit", "commit")


def require(ok, detail):
    if not ok:
        raise RuntimeError(detail)


def run_case(stop):
    with TemporaryDirectory(prefix="wc-resume-") as directory:
        path = str(Path(directory) / "demo.sqlite")
        con = db(path)
        try:
            require(con.execute("PRAGMA journal_mode=WAL").fetchone()[0] == "wal",
                    "SQLite WAL unavailable in the temporary directory")
            con.executescript("""
                CREATE TABLE paid(id TEXT PRIMARY KEY, amount INTEGER NOT NULL CHECK(amount>0));
                CREATE TABLE wallet(balance INTEGER NOT NULL CHECK(balance>=0));
                INSERT INTO wallet VALUES(10);
            """)
        finally:
            con.close()
        child = subprocess.run([sys.executable, str(HERE / "restart.py"), path, stop],
                               timeout=20)
        require(child.returncode == 73, f"{stop}: expected exit 73, got {child.returncode}")
        con = db(path)
        try:
            committed = stop == "commit"
            before = snapshot(con)
            require(before == ((6, {"A": 4}) if committed else (10, {})),
                    f"{stop}: unexpected recovered ledger {before}")
            expected = (6, {"A": 4})
            result = pay(con, "A", 4)
            require(result == ("retry" if committed else "accepted") and snapshot(con) == expected,
                    f"{stop}: incorrect retry result or balance")
            require(pay(con, "A", 5) == "conflict" and snapshot(con) == expected,
                    f"{stop}: a conflicting amount changed the ledger")
            require(pay(con, "B", 7) == "insufficient" and snapshot(con) == expected,
                    f"{stop}: insufficient funds check failed")
        finally:
            con.close()
        con = db(path)
        try:
            final = snapshot(con)
            require(final == expected, f"{stop}: unexpected state after second reopen")
        finally:
            con.close()
        return dict(stop=stop, recovered=before[0], resend=result, final=final[0],
                    payments=len(final[1]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stop", choices=STOPS, help="run just one crash point")
    parser.add_argument("--json", action="store_true", help="emit machine-readable results")
    args = parser.parse_args()
    cases = [run_case(s) for s in ((args.stop,) if args.stop else STOPS)]
    if args.json:
        print(json.dumps(dict(status="PASS", sqlite=sqlite3.sqlite_version, cases=cases)))
        return
    print("Offline SQLite demo | initial 10 | A pays 4 | synthetic units")
    print("stop     recovered  resend    final  payments")
    for row in cases:
        print("{stop:<8} {recovered:>9}  {resend:<8}  {final:>5}  {payments:>8}".format(**row))
    print("PASS | A charged once | conflict and insufficient funds rejected")


if __name__ == "__main__":
    main()

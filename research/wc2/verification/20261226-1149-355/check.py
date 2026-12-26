"""WCQ-355: projected fee and exact inclusive budget boundary."""
from itertools import product
from pathlib import Path
import base64
import gzip
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1] / "wc" / "r5"


def main():
    _, count, size, sha = next(x.split() for x in (ROOT / "manifest.txt").read_text().splitlines()
                               if x.startswith("fees "))
    blob = (ROOT / "fees.b64").read_bytes().rstrip(b"\n")
    raw = gzip.decompress(base64.b64decode(blob, validate=True))
    assert len(blob) == int(size) and hashlib.sha256(raw).hexdigest() == sha
    rows = json.loads(raw)
    assert len(rows) == int(count)
    tested = execution_only_false_admits = 0
    for _, _, gas, price, layer_one, explorer in rows:
        spent = gas * price
        assert spent + layer_one == explorer
        for budget in range(explorer - 1, explorer + 2):
            assert ((spent + layer_one) <= budget) == (budget >= spent and layer_one <= budget - spent)
            execution_only_false_admits += spent <= budget < explorer
            tested += 1
    for spent, l1, cap in product(range(10), repeat=3):
        assert (spent + l1 <= cap) == (spent <= cap and l1 <= cap - spent)
    print(json.dumps({"archived_rows": len(rows), "synthetic_limits": tested,
                      "execution_only_false_admits": execution_only_false_admits,
                      "other_exact_cases": 1000}))


if __name__ == "__main__":
    main()

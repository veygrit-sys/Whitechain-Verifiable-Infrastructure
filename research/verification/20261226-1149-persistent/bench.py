"""Recorded Whitechain fixtures only. Compare complete Python decode output."""
import base64
import gzip
import hashlib
import json
from pathlib import Path
import resource
from statistics import median
import subprocess
import sys
from time import perf_counter_ns

from codec import load, run

HERE = Path(__file__).resolve().parent
PROOF = HERE / "proof.py"
PYTHON = [sys.executable, "-B"]
PANEL = [["0x420000000000000000000000000000000000000f", [0]],
         ["0x4200000000000000000000000000000000000011", []]]


def data():
    items = {}
    for line in (HERE / "r5" / "manifest.txt").read_text().splitlines():
        name, count, size, digest = line.split()
        enc = (HERE / "r5" / f"{name}.b64").read_bytes().rstrip(b"\n")
        raw = gzip.decompress(base64.b64decode(enc, validate=True))
        assert len(enc) == int(size) and hashlib.sha256(raw).hexdigest() == digest
        items[name] = json.loads(raw)
        assert len(items[name]) == int(count)
    assert all(a[0] + 1 == b[0] and a[1] == b[2]
               for a, b in zip(items["blocks"], items["blocks"][1:]))
    return items


def prepare():
    items = data()
    module = load(PROOF)
    rows = [*items["active"], *items["proofs"][::5]]
    requests, expected = [], []
    for row in rows:
        args = {"root": row["header"]["stateRoot"], "panel": PANEL}
        packed = run(module, {**args, "op": "pack", "accounts": row["accounts"]})
        requests.append({**args, "op": "decode", "packet": packed["packet"]})
        expected.append(json.dumps(packed).encode() + b"\n")
    assert len({x["root"] for x in requests}) == len(rows)
    bad_bytes = base64.b64decode(requests[0]["packet"])[:-1]
    requests[1:1] = [{**requests[0], "root": requests[1]["root"]},
                     {**requests[0], "packet": base64.b64encode(bad_bytes).decode()}]
    expected[1:1] = [b"reject\n"] * 2
    (HERE / "requests.jsonl").write_bytes(b"".join(json.dumps(x).encode() + b"\n" for x in requests))
    (HERE / "expected.jsonl").write_bytes(b"".join(expected))
    return {"fixtures": list(items), "linked_blocks": len(items["blocks"]),
                      "decode_roots": len(rows), "bad_requests": 2}


def variant(name):
    rows = (HERE / "requests.jsonl").read_bytes().splitlines(keepends=True)
    start = perf_counter_ns()
    outputs = []
    if name == "launch":
        for line in rows:
            result = subprocess.run([*PYTHON, HERE / "codec.py", PROOF], input=line,
                                    capture_output=True, timeout=5)
            assert result.returncode in (0, 2)
            outputs.append(result.stdout if result.returncode == 0 else b"reject\n")
    else:
        with subprocess.Popen([*PYTHON, HERE / "worker.py", PROOF], stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE) as process:
            for line in rows:
                process.stdin.write(line)
                process.stdin.flush()
                output = process.stdout.readline()
                assert output
                outputs.append(output)
            process.stdin.close()
            assert process.wait(timeout=5) == 0
    elapsed = perf_counter_ns() - start
    assert b"".join(outputs) == (HERE / "expected.jsonl").read_bytes()
    print(json.dumps({"ns": elapsed, "max_child_rss_kib": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
                      "requests": len(rows), "input_bytes": sum(map(len, rows)), "output_bytes": sum(map(len, outputs))}))


def main():
    fixtures = prepare()
    samples = {k: [] for k in ("launch", "worker")}
    for i in range(6):
        for k in (("launch", "worker") if i % 2 == 0 else ("worker", "launch")):
            p = subprocess.run([*PYTHON, __file__, k], capture_output=True, check=True, timeout=90)
            samples[k].append(json.loads(p.stdout))
    return {"fixtures": fixtures, "rounds": 6, "results": samples,
            "speed_median_ratio": median(x["ns"] for x in samples["launch"]) /
                                  median(x["ns"] for x in samples["worker"])}


if __name__ == "__main__":
    if len(sys.argv) > 1:
        variant(sys.argv[1])
    else:
        print(json.dumps(main(), indent=2))

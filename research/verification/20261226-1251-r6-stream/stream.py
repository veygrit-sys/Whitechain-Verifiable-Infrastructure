"""WC R6: identical full offline decode with bounded or accumulated output."""
import base64
import hashlib
import json
import lzma
from pathlib import Path
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from codec import load, read_pinned, run


HERE = Path(__file__).resolve().parent
HASH = {"mixed": "c7d2d29bccb8b3cb51c8967ef8430bab4de89f8c6536647754947b556c386547",
        "series": "2181edaeba1e28f6928835b517977cdcccd6b0c602fa7ce8f39cd61aaebbec32"}


def load_projection(group):
    files = sorted((HERE / "r6").glob(group + ".*.b64"))
    raw = lzma.decompress(base64.b64decode(b"".join(f.read_bytes().strip() for f in files), validate=True))
    assert hashlib.sha256(raw).hexdigest() == HASH[group]
    return json.loads(raw)


def fixture(path, expected):
    read_pinned(HERE / "codec.py", "38d006ff08afbbbb39b048993db8590fbc65562f")
    mixed = load_projection("mixed")
    series = load_projection("series")
    assert len(series) == 10000 and len(mixed) == 50
    assert all(a[0] + 1 == b[0] and a[1] == b[2] and a[3] < b[3] for a,b in zip(series, series[1:]))
    proof = load(HERE / "proof.py")
    rows = []
    seen = set()
    for row in mixed:
        root = row["header"]["stateRoot"]
        assert root not in seen
        seen.add(root)
        panel = [[a["address"].lower(), []] for a in row["accounts"]]
        packed = run(proof, {"op": "pack", "root": root, "panel": panel, "accounts": row["accounts"]})
        rows.append(({"op": "decode", "root": root, "panel": panel, "packet": packed["packet"]}, packed))
    with path.open("wb") as source, expected.open("wb") as dest:
        for q, result in rows * 12:
            source.write(serialize(q))
            dest.write(serialize(result))
    return {"archived_roots": len(seen), "linked_blocks": len(series), "requests": len(rows) * 12,
            "input_bytes": path.stat().st_size, "output_bytes": expected.stat().st_size}


def serialize(row):
    return json.dumps(row).encode() + b"\n"


def decode(source, target, mode):
    read_pinned(HERE / "codec.py", "38d006ff08afbbbb39b048993db8590fbc65562f")
    proof = load(HERE / "proof.py")
    staged = target.with_suffix(".tmp")
    try:
        with source.open("rb") as src, staged.open("wb") as dst:
            pending = []
            for line in src:
                result = serialize(run(proof, json.loads(line)))
                if mode == "stream":
                    dst.write(result)
                else:
                    pending.append(result)
            dst.writelines(pending)
        staged.replace(target)
    finally:
        staged.unlink(missing_ok=True)
    print(next(int(line.split()[1]) for line in Path("/proc/self/status").read_text().splitlines() if line.startswith("VmHWM:")))


def full_digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    with TemporaryDirectory() as work:
        base = Path(work)
        src, expected, target = [base / x for x in ("source", "expected", "output")]
        context = fixture(src, expected)
        digest = full_digest(expected)
        runs = {m: [] for m in ("stream", "list")}
        for idx in range(6):
            for mode in (list(runs) if idx % 2 else list(reversed(runs))):
                before = perf_counter_ns()
                p = subprocess.run([sys.executable, "-B", __file__, mode, src, target],
                                   capture_output=True, check=True, timeout=60)
                elapsed = perf_counter_ns() - before
                assert target.stat().st_size == expected.stat().st_size and full_digest(target) == digest
                runs[mode].append({"ns": elapsed, "child_rss_kib": int(p.stdout)})
        target.write_bytes(b"previous complete output")
        with src.open("ab") as f:
            f.write(b"{\"op\": \"decode\"}\n")
        for mode in runs:
            p = subprocess.run([sys.executable, "-B", __file__, mode, src, target],
                               capture_output=True, timeout=60)
            assert p.returncode != 0
            assert target.read_bytes() == b"previous complete output"
            assert not target.with_suffix(".tmp").exists()
        print(json.dumps({"input": context, "hash": digest, "samples": runs, "atomic_failure_controls": 2,
                          "median_ms": {m: median(x["ns"] for x in r)/1e6 for m,r in runs.items()},
                          "max_child_rss_kib": {m: max(x["child_rss_kib"] for x in r) for m,r in runs.items()}}))


if __name__ == "__main__":
    if len(sys.argv) == 1:
        main()
    else:
        decode(Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[1])

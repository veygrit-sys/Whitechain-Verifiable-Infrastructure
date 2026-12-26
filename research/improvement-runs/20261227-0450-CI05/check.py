"""Synthetic ordered dictionary changes. None is deletion, absent key is no edit."""
import argparse
import json
import resource
import time

parser = argparse.ArgumentParser()
parser.add_argument("method", choices=("materialized", "sparse"))
parser.add_argument("--keys", type=int, default=100_000)
parser.add_argument("--edits", type=int, default=1000)
args = parser.parse_args()
size = args.keys
edits = args.edits
assert 0 <= edits <= size
base = {i: i+1 for i in range(size)}
steps = [
    {i: None for i in range(edits)},
    {i: i+1 for i in range(0, edits, 2)},
    {i: i+10 for i in range(1, edits, 4)},
]
expected = {i: (None if i % 2 else i+1) for i in range(edits)}
expected.update(steps[2])
expected = {key: value for key, value in expected.items() if base.get(key) != value}

start = time.perf_counter()
if args.method == "materialized":
    latest = dict(base)
    for step in steps:
        for key, value in step.items():
            if value is None:
                latest.pop(key, None)
            else:
                latest[key] = value
    delta = {key: latest.get(key) for key in base.keys() | latest.keys()
             if base.get(key) != latest.get(key)}
else:
    delta = {}
    for step in steps:
        for key, value in step.items():
            if base.get(key) == value:
                delta.pop(key, None)
            else:
                delta[key] = value
elapsed = (time.perf_counter() - start) * 1000
assert delta == expected
print(json.dumps({"method": args.method, "keys": size, "initial_edits": edits,
                  "output_edits": len(delta), "ms": elapsed,
                  "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}))

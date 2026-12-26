"""Synthetic 160-bit index: updates, reads and materialization are timed separately."""
from bisect import bisect_left
from collections import defaultdict
from itertools import product
from random import Random
from statistics import median
from time import perf_counter_ns
from tracemalloc import start, stop, get_traced_memory
import json


LIMIT = 1 << 160


def has(run, key):
    i = bisect_left(run, key)
    return i < len(run) and run[i] == key


def make_delta(changes):
    last = dict(changes)
    return (tuple(sorted(k for k, add in last.items() if add)),
            tuple(sorted(k for k, add in last.items() if not add)))


def visible(base, inserts, deletes, key):
    return not has(deletes, key) and (has(inserts, key) or has(base, key))


def reference(base, changes):
    expected = set(base)
    for k, add in changes:
        if add:
            expected.add(k)
        else:
            expected.discard(k)
    return tuple(sorted(expected))


def atomic_cutover(old, snapshot, changes, cut):
    """Pure model of one publication: replay after the initial snapshot."""
    before = set(reference(old, changes[:snapshot]))
    children = (tuple(sorted(k for k in before if k < cut)),
                tuple(sorted(k for k in before if k >= cut)))
    replay = ([e for e in changes[snapshot:] if e[0] < cut],
              [e for e in changes[snapshot:] if e[0] >= cut])
    return tuple(k for part, tail in zip(children,replay,strict=True)
                 for k in reference(part, tail))


def finite():
    keys = (0, (1 << 159)-1, 1 << 159, LIMIT-1)
    cases = stale = 0
    actions = tuple(product(keys,(False,True)))
    for mask in range(16):
        base = tuple(k for i,k in enumerate(keys) if mask >> i & 1)
        for updates in product(actions, repeat=3):
            expected = reference(base, updates)
            inserts, deletes = make_delta(updates)
            assert tuple(k for k in keys if visible(base,inserts,deletes,k)) == expected
            for boundary in (0, keys[2], LIMIT):
                for snap in range(4):
                    assert atomic_cutover(base,snap,updates,boundary) == expected
                    stale += reference(base, updates[:snap]) != expected
                    cases += 1
    return cases, stale


def bench():
    rnd = Random(1346)
    base = tuple(range(120000))
    changes = [(rnd.randrange(130000), bool(i % 3)) for i in range(5000)]
    queries = tuple(rnd.randrange(131000) for _ in range(8192))
    methods = {"stage": lambda: make_delta(changes), "materialize": lambda: reference(base,changes)}
    delta = methods["stage"]()
    rebuilt = methods["materialize"]()
    probes = {"lookup_overlay": lambda: [visible(base,*delta,k) for k in queries],
              "lookup_single": lambda: [has(rebuilt,k) for k in queries]}
    assert probes["lookup_overlay"]() == probes["lookup_single"]()
    methods.update(probes)
    times = defaultdict(list)
    peak = {}
    for r in range(10):
        for name in (list(methods) if r % 2 == 0 else reversed(methods)):
            at = perf_counter_ns()
            methods[name]()
            times[name].append(perf_counter_ns()-at)
    for name, run in methods.items():
        start()
        run()
        peak[name] = get_traced_memory()[1]
        stop()
    return {"base_keys": len(base), "updates": len(changes), "lookup_queries": len(queries),
            "median_ns": {k: median(v) for k,v in times.items()}, "python_peak_bytes": peak}


if __name__ == "__main__":
    total, faulty = finite()
    print(json.dumps({"split_replay_conditions": total, "stale_cutover_mismatches": faulty,
                      "measurement": bench()}))

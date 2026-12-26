"""WCQ-455: intersection of half-open integer windows."""
from itertools import product
import json

windows = tuple((start, end) for start, end in product(range(5), repeat=2) if start <= end)
n = bad = 0
for a, b, c in product(windows, repeat=3):
    begin = max(a[0], b[0], c[0])
    end = min(a[1], b[1], c[1])
    for duration in range(1,6):
        possible = end - begin >= duration
        reference = any(all(start <= t and t+duration <= stop for start,stop in (a,b,c))
                        for t in range(5))
        assert possible == reference
        bad += not possible
        n += 1
print(json.dumps({"synthetic_conditions": n, "insufficient": bad}))

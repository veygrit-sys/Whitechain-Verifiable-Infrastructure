"""Synthetic WCQ-455 checks for a full service window."""
from itertools import product
import json

windows = [(lo, hi) for lo in range(5) for hi in range(lo + 1, 6)]
cases = overlap_only = feasible = 0
for rows in product(windows, repeat=3):
    for duration in range(1, 6):
        left = max(lo for lo, _ in rows)
        right = min(hi for _, hi in rows)
        predicted = left + duration <= right
        observed = any(all(lo <= start and start + duration <= hi for lo, hi in rows)
                       for start in range(6))
        assert predicted == observed
        cases += 1
        overlap_only += left < right and not observed
        feasible += observed
print(json.dumps({"cases": cases, "positive_overlap_without_fit": overlap_only,
                  "feasible": feasible}))

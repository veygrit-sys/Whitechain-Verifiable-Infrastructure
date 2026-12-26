from collections import Counter
from itertools import product
import json

intervals = [(left, left + width) for left in range(-2, 3) for width in range(1, 5)]


def exists_start(l1, r1, l2, r2, duration, x, y):
    return any(l1 + x <= start and l2 + y <= start and
               start + duration <= min(r1 + x, r2 + y)
               for start in range(min(l1 + x, l2 + y), max(r1 + x, r2 + y) + 1))


counts = Counter()
examples = {}
for (l1, r1), (l2, r2), d, c, e1, e2 in product(
    intervals, intervals, range(1, 4), range(3), range(3), range(3)
):
    shifts = [(common + x, common + y) for common, x, y in
              product(range(-c, c+1), range(-e1, e1+1), range(-e2, e2+1))]
    adaptive = all(exists_start(l1, r1, l2, r2, d, x, y) for x, y in shifts)
    fixed = any(all(max(l1+x, l2+y) <= s <= min(r1+x, r2+y)-d for x, y in shifts)
                for s in range(min(l1,l2)-5, max(r1,r2)+6))
    adaptive_formula = (l1+d <= r1 and l2+d <= r2 and
                        l1+e1+d <= r2-e2 and l2+e2+d <= r1-e1)
    fixed_formula = max(l1+c+e1,l2+c+e2)+d <= min(r1-c-e1,r2-c-e2)
    independent_total = (l1+d <= r1 and l2+d <= r2 and
                         l1+c+e1+d <= r2-c-e2 and l2+c+e2+d <= r1-c-e1)
    assert (adaptive, fixed) == (adaptive_formula, fixed_formula)
    assert not fixed or adaptive
    counts["conditions"] += 1
    counts["adaptive"] += adaptive
    counts["fixed"] += fixed
    counts["adaptive_only"] += adaptive and not fixed
    counts["wrongly_rejected_by_independent_total"] += adaptive and not independent_total
    if adaptive and not fixed and not independent_total:
        examples.setdefault("separation", [l1, r1, l2, r2, d, c, e1, e2])
print(json.dumps({"counts": dict(counts), "examples": examples}, indent=2))

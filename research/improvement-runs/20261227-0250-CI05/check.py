from itertools import product

intervals = [(lo, hi, e) for lo in range(3) for hi in range(lo + 1, 5) for e in range(3)]
cases = adaptive_only = feasible = 0
for a, b, duration in product(intervals, intervals, range(1, 5)):
    l1, r1, e1 = a
    l2, r2, e2 = b
    criterion = (
        l1 + duration <= r1 and l2 + duration <= r2
        and l1 + e1 + duration <= r2 - e2
        and l2 + e2 + duration <= r1 - e1
    )
    oracle = all(any(
        l1 + x <= s and l2 + y <= s and s + duration <= r1 + x and s + duration <= r2 + y
        for s in range(-2, 7)
    ) for x in range(-e1, e1 + 1) for y in range(-e2, e2 + 1))
    assert criterion == oracle
    fixed = max(l1 + e1, l2 + e2) + duration <= min(r1 - e1, r2 - e2)
    assert not fixed or criterion
    cases += 1
    feasible += criterion
    adaptive_only += criterion and not fixed
print(f"conditions={cases}, adaptive feasible={feasible}, adaptive but no common fixed start={adaptive_only}")

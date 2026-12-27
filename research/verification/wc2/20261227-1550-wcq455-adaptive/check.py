"""WCQ-455: adaptive start after clock offsets are observed."""
from itertools import product
import json


def permits(a, b, d, offsets):
    x, y = offsets
    lo = max(a[0] + x, b[0] + y)
    hi = min(a[1] + x, b[1] + y)
    return any(s >= a[0] + x and s >= b[0] + y
               and s + d <= a[1] + x and s + d <= b[1] + y
               for s in range(lo - 1, hi + 1))


def main():
    cases = separated = stronger_adaptive = 0
    windows = [(start, start + length) for start, length in product(range(5), range(1, 6))]
    for a, b, d, bound in product(windows, windows, range(1, 6), range(4)):
        shifts = range(-bound, bound + 1)
        shared = all(permits(a, b, d, (e, e)) for e in shifts)
        independent = all(permits(a, b, d, pair) for pair in product(shifts, repeat=2))
        shared_formula = max(a[0], b[0]) + d <= min(a[1], b[1])
        independent_formula = (a[1] - a[0] >= d and b[1] - b[0] >= d
                               and a[0] + 2 * bound + d <= b[1]
                               and b[0] + 2 * bound + d <= a[1])
        fixed = max(a[0], b[0]) + 2 * bound + d <= min(a[1], b[1])
        assert shared == shared_formula
        assert independent == independent_formula
        assert not fixed or independent
        separated += shared and not independent
        stronger_adaptive += independent and not fixed
        cases += 1
    print(json.dumps(dict(conditions=cases, common_only=separated,
                          adaptive_independent_not_fixed=stronger_adaptive)))


if __name__ == "__main__":
    main()

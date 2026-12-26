"""WCQ-494: two fractional increases with per-period flooring."""
from fractions import Fraction
from itertools import product
from math import floor
import json

rates = sorted({Fraction(n, d) for d in range(1, 9) for n in range(d, 3*d+1)})
counts = {"tests":0, "same":0, "different":0, "integral_first_comparisons":0}
for start,a,b in product(range(25),rates,rates):
    left = floor(b * floor(a*start))
    right = floor(a * floor(b*start))
    ideal = a*b*start
    assert 0 <= ideal-left < 1+b
    assert 0 <= ideal-right < 1+a
    if a.denominator == 1:
        assert left >= right
        counts["integral_first_comparisons"] += 1
    counts["tests"] += 1
    counts["same" if left == right else "different"] += 1
assert floor(Fraction(5,4)*floor(Fraction(3,2)*3)) == 5
assert floor(Fraction(3,2)*floor(Fraction(5,4)*3)) == 4
print(json.dumps(counts))

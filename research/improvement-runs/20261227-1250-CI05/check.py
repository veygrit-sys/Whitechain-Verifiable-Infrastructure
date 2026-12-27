from fractions import Fraction
from itertools import product
from math import ceil, floor, prod
import json

multipliers = (Fraction(1, 2), Fraction(2, 3), Fraction(1), Fraction(3, 2), Fraction(2), Fraction(3))
trials = gaps = 0
for principal, rates in product(range(1, 21), product(multipliers, repeat=3)):
    stage = principal
    residuals = []
    for a in rates:
        exact = stage * a
        stage = floor(exact)
        residuals.append(exact - stage)
    tail = [prod(rates[i+1:]) for i in range(len(rates))]
    ideal = principal * prod(rates)
    assert ideal - stage == sum(a*b for a, b in zip(residuals,tail))
    gap = floor(ideal) - stage
    # The final residual has a denominator-dependent inclusive upper bound.
    strict_bound = sum(tail[:-1]) + Fraction(rates[-1].denominator - 1, rates[-1].denominator)
    assert 0 <= gap <= ceil(strict_bound) - 1
    gaps += gap > 0
    trials += 1
print(json.dumps(dict(trials=trials, positive_gap=gaps)))

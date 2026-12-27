"""Reproduce the period of disagreement under two successive roundings."""
from fractions import Fraction
from itertools import product
from math import floor
import json


def ordered(n, p, q, r, s):
    return ((n * p // q) * r // s, (n * r // s) * p // q)


def main():
    pairs = cases = disagree = 0
    for q, s, extra_p, extra_r in product(range(1, 9), range(1, 9), range(8), range(8)):
        p, r = q + extra_p, s + extra_r
        a, b = Fraction(p, q), Fraction(r, s)
        period = q * s
        pairs += 1
        for n in range(period):
            found = ordered(n, p, q, r, s)
            assert found == (floor(b * floor(a * n)), floor(a * floor(b * n)))
            disagree += found[0] != found[1]
            for multiplier in (1, 7):
                shifted = ordered(n + period * multiplier, p, q, r, s)
                assert shifted == tuple(x + multiplier * p * r for x in found)
            cases += 1
    print(json.dumps(dict(multiplier_pairs=pairs, residue_cases=cases, disagreements=disagree,
                          shifts_per_case=2)))


if __name__ == "__main__":
    main()

from fractions import Fraction
from itertools import product
from math import ceil, floor

factors = [Fraction(1), Fraction(5, 4), Fraction(3, 2), Fraction(2), Fraction(3)]
trials = tight = 0
largest_slack = 0
for start, multipliers in product(range(1, 41), product(factors, repeat=4)):
    exact, rounded, bound = Fraction(start), start, 0
    for b in multipliers:
        p, q = b.numerator, b.denominator
        exact *= b
        rounded = floor(rounded * b)
        bound = ceil(Fraction(p * (bound + 1) + q - 1, q)) - 1
        error = floor(exact) - rounded
        assert 0 <= error <= bound
    trials += 1
    tight += error == bound
    largest_slack = max(largest_slack, bound - error)
print(f"four-stage schedules={trials}, final bound attained={tight}, maximum slack={largest_slack}")

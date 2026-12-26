from fractions import Fraction
from itertools import product
from math import ceil, floor, gcd
import json


def bound(p, q):
    return ceil(Fraction(p + q - 1, q)) - 1


rates = [(p, q) for q in range(1, 17) for p in range(q, 4*q+1) if gcd(p,q) == 1]
checks = tight = 0
for p, q in rates:
    b = Fraction(p, q)
    maximum = bound(p, q)
    i = next(i for i in range(1, q + 1) if p*i % q == q-1)
    f = 1 - min(Fraction(1, 2), (b + Fraction(q-1, q) - maximum)/(2*b))
    a = i + f
    assert a >= 1 and floor(b*a) - floor(b*floor(a)) == maximum
    tight += 1
    for whole, frac_num in product(range(1, 25), range(32)):
        x = whole + Fraction(frac_num, 32)
        expected = (p*x.numerator)//(q*x.denominator) - (p*whole)//q
        assert 0 <= expected == floor(b*x)-floor(b*floor(x)) <= maximum
        checks += 1
print(json.dumps({'rates': len(rates), 'cases': checks, 'tight_witnesses': tight,
                  'integer_rate_3_max':bound(3,1), 'rate_3_over_2_max':bound(3,2)}))

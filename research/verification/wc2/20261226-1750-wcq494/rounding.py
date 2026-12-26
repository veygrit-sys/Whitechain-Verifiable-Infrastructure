"""WCQ-494: exact two-period compounding with per-period integer rounding."""
from fractions import Fraction
from itertools import product
import json

factors = tuple(sorted({Fraction(a,b) for b in range(1,7) for a in range(b,3*b+1)}))
cases = different = first_steps_integral = 0
for n,a,b in product(range(101),factors,factors):
    exact_a,exact_b = n*a,n*b
    ab,ba = int(int(exact_a)*b),int(int(exact_b)*a)
    p,q,r,s = a.numerator,a.denominator,b.numerator,b.denominator
    assert ab == ((n*p)//q*r)//s
    assert ba == ((n*r)//s*p)//q
    if exact_a.denominator == exact_b.denominator == 1:
        assert ab == ba == int(n*a*b)
        first_steps_integral += 1
    different += ab != ba
    cases += 1
assert int(int(3*Fraction(3,2))*Fraction(5,4)) == 5
assert int(int(3*Fraction(5,4))*Fraction(3,2)) == 4
print(json.dumps(dict(cases=cases,factors=len(factors),different=different,first_steps_integral=first_steps_integral)))

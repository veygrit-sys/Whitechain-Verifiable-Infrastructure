from fractions import Fraction
from itertools import product
from math import gcd
import json

cases = trials = sharper = 0
for p,q,r in product(range(1,20),range(1,10),range(1,13)):
    if p < q or gcd(p,q) != 1:
        continue
    expected = (r*(q-1) + p*(r-1)) // (q*r)
    old_bound = (p+q-2) // q
    w = 0 if q == 1 else ((q-1)*pow(p,-1,q)) % q
    outcomes = []
    for i,j in product(range(q),range(r)):
        b = Fraction(p,q)
        x = i + Fraction(j,r)
        outcomes.append(int(b*x)-int(b*i))
    assert max(outcomes)==expected==outcomes[w*r+r-1]
    assert expected <= old_bound
    trials += len(outcomes)
    sharper += expected < old_bound
    cases += 1
print(json.dumps(dict(cases=cases,inputs=trials,strictly_tighter=sharper),indent=2))

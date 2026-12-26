from itertools import product
import json

# f first, credit c in between, then g; credit is assumed spendable at that point.
def sequential(balance, f, c, g):
    if balance < f:
        return False
    return balance-f+c >= g

cases = relaxed = wrong_credit_first = 0
for balance,f,c,g in product(range(16), repeat=4):
    exact = balance>=max(f,f+g-c)
    assert exact==sequential(balance,f,c,g)
    relaxed += balance >= f+g-c and not exact
    wrong_credit_first += balance+c>=f+g and not exact
    cases+=1
assert sequential(2,2,3,3) and not sequential(2,3,3,2)
print(json.dumps(dict(cases=cases,final_only_false_pass=relaxed,credit_first_false_pass=wrong_credit_first)))

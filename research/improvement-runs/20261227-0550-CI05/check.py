from collections import Counter
from itertools import product

def execute(initial, debits, credit):
    balance = list(initial)
    for i, row in enumerate(debits):
        if any(have < cost for have, cost in zip(balance, row)):
            return False
        balance = [have - cost for have, cost in zip(balance, row)]
        if i == 0:
            balance = [have + amount for have, amount in zip(balance, credit)]
    return True

states = Counter()
vectors = list(product(range(3), repeat=2))
for cash, first, last, credit in product(vectors, repeat=4):
    expected = execute(cash, (first,last), credit)
    criterion = all(have >= max(fee1, fee1 + fee2 - reward)
                    for have, fee1, fee2, reward in zip(cash, first, last, credit))
    assert criterion == expected
    pooled = sum(cash) >= max(sum(first), sum(first) + sum(last) - sum(credit))
    terminal_only = all(have + reward >= fee1 + fee2
                        for have, fee1, fee2, reward in zip(cash, first, last, credit))
    states["cases"] += 1
    states["pool_false_accepts"] += pooled and not expected
    states["terminal_false_accepts"] += terminal_only and not expected
print(dict(states))

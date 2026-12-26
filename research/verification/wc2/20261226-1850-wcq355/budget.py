"""WCQ-355: finite same-asset, no-credit two-layer mock budget."""
from itertools import product
import json

cases = split_false_yes = 0
for balance,a,b in product(range(51), range(21), range(21)):
    combined = a+b <= balance
    # Separate settlement emulator, only debit when sufficient.
    first = balance-a if balance>=a else None
    second = first-b if first is not None and first>=b else None
    assert combined == (second is not None)
    assert combined == (b<=balance and a<=balance-b)
    split_false_yes += a<=balance and b<=balance and not combined
    cases += 1
print(json.dumps(dict(cases=cases,split_false_yes=split_false_yes)))

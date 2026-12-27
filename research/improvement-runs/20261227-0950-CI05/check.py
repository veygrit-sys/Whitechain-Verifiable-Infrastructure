from itertools import product
from collections import Counter
import json

counts=Counter()
for initial,first,second,refund in product(range(9),range(9),range(9),range(9)):
    # The credit is posted after the first debit and before the second.
    balance=initial
    ok=True
    for delta in (-first,refund,-second):
        balance+=delta
        ok=ok and balance>=0
    need=max(first,first+second-refund)
    assert ok == (initial>=need)
    counts["conditions"]+=1
    counts["net_only_false_acceptance"]+=(initial>=first+second-refund) and not ok
    counts["gross_only_false_rejection"]+=(initial<first+second) and ok
print(json.dumps(dict(counts),indent=2))

from itertools import product
import json


def count_at_most_two(amounts, target):
    dp = [1] + [0]*target
    for amount in amounts:
        for total in range(target, amount-1, -1):
            dp[total] = min(2, dp[total]+dp[total-amount])
    return dp[target]


def enumerate_matches(amounts, target):
    return sum(sum(a for a,b in zip(amounts,mask) if b)==target
               for mask in product((False,True),repeat=len(amounts)))


cases=ambiguous=0
for amounts in product(range(1,5),repeat=5):
    for target in range(1,16):
        oracle=enumerate_matches(amounts,target)
        assert count_at_most_two(amounts,target)==min(2,oracle)
        ambiguous+=oracle>=2
        cases+=1
assert count_at_most_two((2,2),2)==2
assert count_at_most_two((2,),4)==0
print(json.dumps({'cases':cases,'ambiguous':ambiguous}))

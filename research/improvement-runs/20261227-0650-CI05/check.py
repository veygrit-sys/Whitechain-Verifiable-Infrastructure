from itertools import product, combinations
from math import gcd
from functools import reduce

def capped(amounts, target):
    counts = [1] + [0] * target
    for value in amounts:
        for position in range(target,value-1,-1):
            counts[position] = min(2, counts[position] + counts[position-value])
    return counts[-1]

def rescaled(amounts, target):
    divisor = reduce(gcd,amounts)
    if target % divisor:
        return 0
    return capped([v//divisor for v in amounts],target//divisor)

if __name__ == "__main__":
    trials = rejected = 0
    for amounts,target in product(product(range(1,7),repeat=4),range(1,18)):
        oracle = min(2,sum(sum(c)==target for n in range(5) for c in combinations(amounts,n)))
        assert capped(amounts,target) == rescaled(amounts,target) == oracle
        trials += 1
        rejected += target % reduce(gcd,amounts) != 0
    print(f"cases={trials}, divisor-rejected={rejected}")

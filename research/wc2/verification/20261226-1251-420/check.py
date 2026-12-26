"""WCQ-420 distinct labelled fragments and reference ambiguity."""
from itertools import combinations, product
import json


def counts(amounts, target):
    ways = [0] * (target + 1)
    ways[0] = 1
    for a in amounts:
        for s in range(target, a - 1, -1):
            ways[s] += ways[s - a]
    return ways[-1]


def audit():
    statuses = [0, 0, 0]
    for amounts in product(range(1, 5), repeat=4):
        for target in range(1, 17):
            obtained = counts(amounts, target)
            expected = sum(sum(amounts[i] for i in group) == target
                           for length in range(5) for group in combinations(range(4), length))
            assert obtained == expected
            statuses[min(2, obtained)] += 1
    assert counts((1, 2, 3, 6), 3) == 2
    print(json.dumps({"conditions": sum(statuses), "no_solution": statuses[0],
                      "single_candidate": statuses[1], "ambiguous": statuses[2]}))


if __name__ == "__main__":
    audit()

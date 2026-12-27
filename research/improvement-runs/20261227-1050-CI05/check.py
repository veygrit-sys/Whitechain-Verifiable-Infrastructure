from collections import Counter
from itertools import combinations, combinations_with_replacement
import json


def exact_subsets(amounts):
    return Counter(sum(subset) for size in range(len(amounts) + 1)
                   for subset in combinations(amounts, size))


def grouped(amounts, limit):
    counts = {0: 1}
    for amount, copies in Counter(amounts).items():
        next_counts = {}
        for total, count in counts.items():
            for take in range(min(copies, (limit - total) // amount) + 1):
                reached = total + take * amount
                ways = 1 if take in (0, copies) else 2
                next_counts[reached] = min(2, next_counts.get(reached, 0) + count * ways)
        counts = next_counts
    return counts


def single_item(amounts, limit):
    counts = [1] + [0] * limit
    for amount in amounts:
        for total in range(limit, amount - 1, -1):
            counts[total] = min(2, counts[total] + counts[total - amount])
    return counts


fixtures = comparisons = repeated_amount_traps = 0
for length in range(8):
    for amounts in combinations_with_replacement(range(1, 6), length):
        limit = sum(amounts) + 1
        exact = exact_subsets(amounts)
        groups = grouped(amounts, limit)
        items = single_item(amounts, limit)
        for target in range(limit + 1):
            assert groups.get(target, 0) == items[target] == min(2, exact[target])
            comparisons += 1
        fixtures += 1
        if len(set(amounts)) == 1 and len(amounts) > 1:
            assert groups[amounts[0]] == 2
            repeated_amount_traps += 1
print(json.dumps(dict(fixtures=fixtures, comparisons=comparisons,
                      repeated_amount_traps=repeated_amount_traps)))

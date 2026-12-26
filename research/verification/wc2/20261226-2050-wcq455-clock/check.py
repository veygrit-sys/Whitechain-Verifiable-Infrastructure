import itertools
import json


def proven(windows, duration):
    start = max(lo + radius for lo, _, radius in windows)
    latest_end = min(hi - radius for _, hi, radius in windows)
    return set(range(start, latest_end - duration + 1))


def oracle(windows, duration):
    return {start for start in range(-2, 7)
            if all(all(lo + delta <= start and start + duration <= hi + delta
                       for (lo, hi, _), delta in zip(windows, offsets))
                   for offsets in itertools.product(*(range(-r, r + 1) for _, _, r in windows)))}


if __name__ == '__main__':
    windows = [(lo, hi, radius) for lo in range(5) for hi in range(lo, 6) for radius in range(3)]
    cases = lost = 0
    for pair in itertools.product(windows, repeat=2):
        for duration in (1, 2, 3, 4):
            certified = proven(pair, duration)
            assert certified == oracle(pair, duration)
            nominal = proven([(lo, hi, 0) for lo, hi, _ in pair], duration)
            assert certified <= nominal
            lost += bool(nominal and not certified)
            cases += 1
    assert proven([(0, 3, 1), (1, 4, 1)], 2) == set()
    print(json.dumps({'cases': cases, 'nominal_feasible_robust_empty': lost}))

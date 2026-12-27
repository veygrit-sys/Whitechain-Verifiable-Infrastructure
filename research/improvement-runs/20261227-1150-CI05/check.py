from itertools import product
import json

cases = adaptive_only = shared_only = 0
for l1, l2, w1, w2, e1, e2, duration in product(range(3), range(3), range(1,6), range(1,6), range(3), range(3), range(1,5)):
    intervals = [(l1,l1+w1,e1),(l2,l2+w2,e2)]
    shifts = list(product(*(range(-e,e+1) for _,_,e in intervals)))
    starts = range(-2, 10)
    def works(start, pair):
        return all(lo + delta <= start and start + duration <= hi + delta
                   for (lo,hi,_), delta in zip(intervals, pair))
    adaptive = all(any(works(start, pair) for start in starts) for pair in shifts)
    fixed = any(all(works(start,pair) for pair in shifts) for start in starts)
    shared = all(any(works(start,(z,z)) for start in starts)
                 for z in range(-min(e1,e2), min(e1,e2)+1))
    assert adaptive == all(hi - lo - duration >= (0 if i == j else ei + ej)
                           for i,(lo,_,ei) in enumerate(intervals)
                           for j,(_,hi,ej) in enumerate(intervals))
    assert shared == (max(l1,l2)+duration <= min(l1+w1,l2+w2))
    adaptive_only += adaptive and not fixed
    shared_only += shared and not adaptive
    cases += 1
print(json.dumps(dict(cases=cases, adaptive_only=adaptive_only, shared_not_independent=shared_only)))

from itertools import product
import json

def count_capped(parts,target):
    counts={0:1}
    for part in parts:
        next_counts=counts.copy()
        for value,paths in counts.items():
            if value+part<=target:
                next_counts[value+part]=min(2,next_counts.get(value+part,0)+paths)
        counts=next_counts
    return counts.get(target,0)

conditions=ambiguous=0
for parts in product(range(1,5),repeat=5):
    values=[sum(x*d for x,d in zip(parts,mask)) for mask in product(range(2),repeat=5)]
    for target in range(21):
        count=count_capped(parts,target)
        assert count==min(2,values.count(target))
        conditions+=1
        ambiguous+=count==2
print(json.dumps(dict(conditions=conditions, ambiguous=ambiguous, fixed_labels=True)))

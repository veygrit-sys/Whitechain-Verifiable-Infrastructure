from itertools import product
from json import dumps

def difference(a,b):
    return {i:y for i,(x,y) in enumerate(zip(a,b)) if x!=y}

def apply(a,delta):
    return tuple(delta.get(i,x) for i,x in enumerate(a))

states=list(product((None,0,1),repeat=3))
cases=redundant=0
for a,b,c in product(states,repeat=3):
    merged=difference(a,b)|difference(b,c)
    minimal={i:y for i,y in merged.items() if a[i]!=y}
    target=difference(a,c)
    assert apply(a,merged)==c and apply(a,minimal)==c
    assert minimal==target
    redundant+=len(merged)>len(minimal)
    cases+=1
print(dumps({'histories':cases,'composed_delta_had_redundancy':redundant}))

from itertools import product
import json

ABSENT=-1
KEEP=None
cases=conflicts=0
for base,first,second in product(product((ABSENT,0,1),repeat=2),
                                  product((KEEP,ABSENT,0,1),repeat=2),
                                  product((KEEP,ABSENT,0,1),repeat=2)):
    def apply(state, edit):
        return tuple(old if new is KEEP else new for old,new in zip(state,edit))
    left=apply(apply(base,first),second)
    right=apply(apply(base,second),first)
    compatible=all(a is KEEP or b is KEEP or a==b for a,b in zip(first,second))
    assert (left==right)==compatible
    cases+=1
    conflicts+=not compatible
print(json.dumps(dict(cases=cases, incompatible=conflicts)))

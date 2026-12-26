"""WCQ-410: dictionary delta with deletions and exact decode."""
from itertools import product
from random import Random
from statistics import median
from time import perf_counter_ns
import struct
import json

def difference(old,new):
    return {k:new.get(k) for k in old.keys()|new.keys() if old.get(k)!=new.get(k)}

def apply(old, delta):
    model=old.copy()
    for key,value in delta.items():
        if value is None:
            model.pop(key,None)
        else:
            model[key]=value
    return model

def frame(items):
    return b"".join(struct.pack(">II",i,0xFFFFFFFF if v is None else v)
                    for i,v in items.items())

def parse(data):
    return {i:None if v==0xFFFFFFFF else v for i,v in struct.iter_unpack(">II",data)}

def full(old,new):
    data=frame(new)
    return data,parse(data)

def adapted(old,new):
    data=frame(difference(old,new))
    return data,apply(old,parse(data))

def main():
    states=[{i:v for i,v in enumerate(r) if v is not None} for r in product((None,0,1),repeat=5)]
    for a,b in product(states,repeat=2):
        edits=difference(a,b)
        assert apply(a,edits)==b
        assert len(edits)==sum(a.get(i)!=b.get(i) for i in range(5))
        # Repeating the same delta cannot create new keys or change values.
        assert apply(apply(a,edits),edits)==b
    rng=Random(1950)
    old={i:rng.randrange(500) for i in range(8000)}
    summary=[]
    for n in (0,100,3000,7900):
        new=old.copy()
        for i in range(n):
            if i%3:
                new[i]=old[i]+1
            else:
                del new[i]
                new[8000+i]=i
        times={fn.__name__:[] for fn in (full,adapted)}
        sizes={}
        for i in range(11):
            for fn in ((full,adapted) if i%2 else (adapted,full)):
                start=perf_counter_ns()
                data,out=fn(old,new)
                times[fn.__name__].append(perf_counter_ns()-start)
                assert out==new
                sizes[fn.__name__]=len(data)
        summary.append(dict(touched=n,bytes=sizes,median_ns={k:median(v) for k,v in times.items()}))
    print(json.dumps(dict(cases=len(states)**2,results=summary)))
if __name__ == "__main__":
    main()

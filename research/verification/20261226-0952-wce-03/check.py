"""Independent precedence and response checker for synthetic payment histories."""
from functools import cache
from itertools import permutations, product
import json

def reference(history, cash):
    for order in permutations(range(len(history))):
        ix={j:i for i,j in enumerate(order)}
        if any(e[1]<f[0] and ix[i]>ix[j] for i,e in enumerate(history)
               for j,f in enumerate(history) if i!=j):
            continue
        deposits={}
        available=cash
        for j in order:
            _,_,key,amount,reported=history[j]
            found=deposits.get(key)
            expected=("retry" if amount==found else "conflict") if found is not None else (
                       "ok" if amount<=available else "denied")
            if expected!=reported:
                break
            if expected=="ok":
                deposits[key]=amount
                available-=amount
        else:
            return True
    return False

def checker(history,cash):
    before=[sum(1<<i for i,e in enumerate(history) if e[1]<f[0]) for f in history]
    @cache
    def visit(mask,available,a,b):
        if mask==(1<<len(history))-1:
            return True
        for i,(_,_,key,amount,actual) in enumerate(history):
            if mask>>i&1 or before[i]&~mask:
                continue
            old=(a,b)[key]
            verdict="conflict" if old and old!=amount else "retry" if old else "denied" if amount>available else "ok"
            if verdict!=actual:
                continue
            if verdict=="ok":
                if visit(mask|(1<<i),available-amount,amount if key==0 else a,amount if key==1 else b):
                    return True
            elif visit(mask|(1<<i),available,a,b):
                return True
        return False
    return visit(0,cash,0,0)

cases=passed=0
for times in (((0,1),(2,3),(4,5)),((0,4),(1,2),(3,5)),((0,4),(0,4),(1,2))):
    for keys,amounts,results in product(product((0,1),repeat=3),product((1,2),repeat=3),
                                       product(("ok","retry","conflict","denied"),repeat=3)):
        h=[(*t,k,a,r) for t,k,a,r in zip(times,keys,amounts,results)]
        x=checker(h,2)
        assert x==reference(h,2)
        cases+=1
        passed+=x
print(json.dumps({"synthetic_complete_histories":cases,"linearizable":passed,"rejected":cases-passed}))

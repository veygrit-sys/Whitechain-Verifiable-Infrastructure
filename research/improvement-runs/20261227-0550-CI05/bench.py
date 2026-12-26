import json
import resource
import sys
import time

mode = sys.argv[1]
pairs = [(n % 29,(n // 29) % 31) for n in range(100_000)]
first, last, credit = (13,9),(4,18),(2,1)
reference = [x >= 13 and y >= 9 and x-13+2 >= 4 and y-9+1 >= 18 for x,y in pairs]
begin = time.perf_counter_ns()
if mode == "sequential":
    actual = [x >= first[0] and y >= first[1] and x-first[0]+credit[0] >= last[0]
              and y-first[1]+credit[1] >= last[1] for x,y in pairs]
else:
    minimum = tuple(max(a,a+b-c) for a,b,c in zip(first,last,credit))
    actual = [x >= minimum[0] and y >= minimum[1] for x,y in pairs]
elapsed = time.perf_counter_ns()-begin
assert actual == reference
print(json.dumps({"mode":mode,"ms":elapsed/1e6,"rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"rows":len(actual),"accepted":sum(actual)}))

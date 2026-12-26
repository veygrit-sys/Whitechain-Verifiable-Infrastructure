import json
import resource
import sys
import time
from check import capped,rescaled

mode = sys.argv[1]
cohort = sys.argv[2] if len(sys.argv) > 2 else "mixed"
function = capped if mode=="base" else rescaled
amounts = [12 * n for n in range(1,65)]
targets = list(range(5500,5590))
if cohort == "divisible":
    targets = [k for k in targets if k % 12 == 0]
elif cohort == "coprime":
    amounts[0] += 1
    targets = targets[::9]
expected = [capped(amounts,k) for k in targets]
start=time.perf_counter_ns()
answers = [function(amounts,k) for k in targets]
ms=(time.perf_counter_ns()-start)/1e6
assert answers==expected
print(json.dumps({"mode":mode,"cohort":cohort,"count":len(targets),"nonzero":sum(v>0 for v in answers),
                  "ms":ms,"rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}))

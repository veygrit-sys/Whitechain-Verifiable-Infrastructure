from space import *
import subprocess,random,tempfile
from pathlib import Path
rng=random.Random(1875)
inputs=[key(rng.getrandbits(160)) for _ in range(500000)]
for b in range(160):inputs.extend([key(1<<b),key((1<<b)-1)])
inputs.extend([key(0),key(LIMIT-1),*inputs[:1000]])
with tempfile.TemporaryDirectory(dir='r8') as d:
 dest=Path(d)/'index'
 subprocess.run(['r8/index','build',dest],input=b''.join(inputs),check=True)
 expected=sorted(set(inputs));actual=(dest/'keys').read_bytes()
 assert actual==b''.join(expected) and actual[:20]==bytes(20) and actual[-20:]==bytes([255])*20
 print('full-width external sort',len(inputs),len(expected),'exact, both endpoints included')

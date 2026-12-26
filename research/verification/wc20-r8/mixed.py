from grow import *
def key(i):return i.to_bytes(20,'big')
d=Path('r8/interleaved')
d.mkdir()
# Transpose the 10M fixture into even keys, leaving internal gaps.
base=d/'evens'
with base.open('xb') as f:
 for i in range(10000000):f.write(key(i*2))
x=d/'unsorted'
with x.open('xb') as f:
 for i in range(100000):
  v=(i*7919)%100000
  f.write(key(200*v+(i%10!=0)))
for i in range(4):
 full=d/f'full{i}';delta=d/f'delta{i}';merged=d/f'merged{i}'
 def inc():
  t=time.perf_counter();build(delta,[x])
  subprocess.run(['r8/interleave',base,delta/'keys',merged],check=True)
  return time.perf_counter()-t
 if i%2:t2=inc();t1=build(full,[base,x])
 else:t1=build(full,[base,x]);t2=inc()
 h=digest([merged])
 assert h==digest([full/'keys']) and merged.stat().st_size==10090000*20
 print(json.dumps(dict(full_s=t1,incremental_s=t2,speed=t1/t2,sha256=h)),flush=True)

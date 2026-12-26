from grow import *
d=Path('r8/interleaved')
base=d/'evens'
for i in range(4):
 changes=d/f'changes{i}';out=d/f'new{i}';mat=d/f'compact{i}'
 def full():return build(d/f'baseline{i}',[base,d/'unsorted'])
 def add():
  t=time.perf_counter();build(changes,[d/'unsorted'])
  subprocess.run(['r8/overlay',base,changes/'keys',out],check=True)
  return time.perf_counter()-t
 if i%2:t2=add();t1=full()
 else:t1=full();t2=add()
 assert out.stat().st_size==90000*20
 t=time.perf_counter()
 subprocess.run(['r8/interleave',base,out,mat],check=True)
 compact=time.perf_counter()-t
 assert digest([mat])==digest([d/f'baseline{i}'/'keys'])
 print(json.dumps(dict(full_s=t1,overlay_s=t2,compaction_s=compact,overlay_speed=t1/t2,materialized_speed=t1/(t2+compact))),flush=True)

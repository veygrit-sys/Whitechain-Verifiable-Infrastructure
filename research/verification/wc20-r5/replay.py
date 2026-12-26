from verify import *
import collections,random,time,statistics
vs=views()+[m.View(r,range(2)) for r in read('active')]
vs.sort(key=lambda v:v.height)
assert len(set(v.root for v in vs))==140
rng=random.Random(1875)
# Requests for the fixed panel across immutable, observed roots. No real calls.
for width in (1,16,140):
 rng.seed(1875)
 cache=collections.OrderedDict()
 mismatches=miss=payload=0
 start=time.perf_counter()
 for t in range(1000000):
  v=vs[rng.randrange(len(vs))]
  key=(1875,v.height,v.root,tuple((a,tuple(k)) for a,k in v.panel))
  if key not in cache:
   miss+=1;payload+=len(v.full)
   if len(cache)>=width:cache.popitem(last=False)
   cache[key]=v
  cache.move_to_end(key)
  assert cache[key].answers==v.answers
 print('capacity,logical,miss,full_packet_bytes,simulation_s',width,1000000,miss,payload,time.perf_counter()-start,flush=True)
def resume(frame,v,cache):
 try: return m.decode(frame,v.root,v.panel,cache),0
 except (ValueError,AssertionError,IndexError,StopIteration):
  return m.decode(v.full,v.root,v.panel,{}),1
pairs=list(itertools.combinations(vs,2))
rng.shuffle(pairs)
for mode in ('warm','lost','wrongRoot','truncated'):
 n=changed=0
 for a,b in pairs[:2500]:
  frame=m.packet(b,[a]); changed+=a.answers!=b.answers
  if mode=='wrongRoot':frame=a.full
  if mode=='truncated':frame=frame[:-1]
  result,f=resume(frame,b,{} if mode=='lost' else a.cache)
  assert result==b.answers
  n+=f
 if mode!='lost': assert n==(0 if mode=='warm' else 2500)
 print(mode,2500,'changed',changed,'fallback',n)

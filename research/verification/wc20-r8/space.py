"""Sparse routing primitives. The right-exclusive sentinel is an integer, never a key."""
LIMIT=1<<160
def key(x):
 if not 0<=x<LIMIT:raise ValueError('address')
 return x.to_bytes(20,'big')
def interval(prefix,bits):
 if not 0<=bits<=160 or not 0<=prefix<1<<bits:raise ValueError('prefix')
 step=1<<(160-bits)
 return prefix*step,(prefix+1)*step
def route(addr,bits):
 if len(addr)!=20 or not 0<=bits<=160:raise ValueError('width')
 return int.from_bytes(addr,'big')>>(160-bits)
def split(prefix,bits):
 if bits==160:raise ValueError('singleton')
 interval(prefix,bits)
 return [(2*prefix+i,bits+1) for i in (0,1)]
def plan(addresses,capacity,prefix=0,bits=0):
 """Reference split policy for a sorted unique sample, with no empty children."""
 from bisect import bisect_left
 if capacity<1:raise ValueError('capacity')
 lo,hi=interval(prefix,bits)
 i,j=bisect_left(addresses,lo),bisect_left(addresses,hi)
 if i==j:return
 if j-i<=capacity:
  yield prefix,bits,i,j
 else:
  for p,b in split(prefix,bits):yield from plan(addresses,capacity,p,b)
if __name__=='__main__':
 import random
 rng=random.Random(1875)
 for bits in range(161):
  for x in [0,1,LIMIT-1,LIMIT-2,1<<159,(1<<159)-1,rng.getrandbits(160)]:
   p=route(key(x),bits);l,h=interval(p,bits)
   assert l<=x<h and h-l==1<<(160-bits)
   if bits<160:
    (a,b),(c,d)=[interval(*t) for t in split(p,bits)]
    assert a==l and b==c and d==h
 for x in [-1,LIMIT]:
  try:key(x)
  except ValueError:continue
  raise AssertionError()
 print('161 depths, 1127 probes, two invalid endpoints rejected')
 for keys in [list(range(100000)),[LIMIT-1-i for i in reversed(range(100000))],sorted({rng.getrandbits(160) for _ in range(100000)})]:
  groups=list(plan(keys,1000))
  cursor=0
  for p,b,i,j in groups:
   assert cursor==i and 0<j-i<=1000 and route(key(keys[i]),b)==p==route(key(keys[j-1]),b)
   cursor=j
  assert cursor==len(keys)
  print('count',cursor,'shards',len(groups),'max prefix bits',max(t[1] for t in groups))

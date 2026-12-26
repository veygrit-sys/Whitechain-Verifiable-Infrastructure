from data import *
from verify import wire
import subprocess,io,concurrent.futures as cf
vs=[verify(r) for r in load('roots')]
def test(k):
 src=io.BytesIO();ref=io.BytesIO();n=0
 for j in range(k,min(k+10,len(vs))):
  b=vs[j]
  for a in vs[:j]:
   wire(src,ref,a,a.full);wire(src,ref,b,m.packet(b,[a]));n+=1
 buf=src.getvalue()
 out=subprocess.run(['fast/target/release/reader'],input=buf,stdout=subprocess.PIPE,check=True)
 assert out.stdout==ref.getvalue()
 return n,len(buf),ref.tell()
with cf.ThreadPoolExecutor(2) as pool:
 res=list(pool.map(test,range(0,len(vs),10)))
print('native pairs, input, output',list(map(sum,zip(*res))))

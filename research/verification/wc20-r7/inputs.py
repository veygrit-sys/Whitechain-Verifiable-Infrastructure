import sys,json,subprocess
sys.path.insert(0,'r6')
from data import load,read,m
def row(r):
 h={k:r['header'][k] for k in ('number','hash','stateRoot')}
 return dict(chain=1875,afterChain=1875,header=h,after=h.copy(),tag=h['number'],panel=m.panel_of(r['accounts']),accounts=r['accounts'])
def dump(x):return json.dumps(x,separators=(',',':')).encode()+b'\n'
def sources():
 return {'active':read('active'),'mixed':load('mixed'),'wide':load('roots')}
cmd=['r7/target/release/native']
ref=['node','r7/ref.ts']
if __name__=='__main__':
 for k,rs in sources().items():
  x=b''.join(dump(row(r)) for r in rs[:5])
  a,b=[subprocess.check_output(c,input=x).splitlines() for c in (cmd,ref)]
  for i,j in zip(a,b,strict=True):
   u,v=map(json.loads,[i,j])
   assert u==v, (k,str(u)[:100],[key for key in v if u.get(key)!=v[key]])
  print(k,len(a))

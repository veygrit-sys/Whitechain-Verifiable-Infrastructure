from data import *
from mixed import addresses
from verify import wire
import itertools,io,subprocess
def collect():
 rows=[]
 for i in range(0,50,5):
  z=ordered(P/('newmix'+str(i)))
  for j in range(0,35,7):
   h,*ac=z[j:j+7];h.pop('transactions',None);rows.append(dict(header=h,accounts=ac))
 save('mixed',rows)
def check():
 rows=load('mixed')
 heights=sorted(set(r[0] for r in load('charges')),reverse=True)[:50]
 vs=[]
 for n,r in zip(heights,rows,strict=True):
  h=r['header'];header(h)
  v=m.View(r,range(6)); assert v.height==n and v.panel==[(a,[]) for a in addresses]
  assert m.verify_each(v.root,r['accounts'])==6
  assert codec.checked_accounts(m,v.root,v.panel,r['accounts']).answers==v.answers
  vs.append(v)
 vs.sort(key=lambda v:v.height)
 print('distinct',len(set(v.root for v in vs)),len(set(tuple(v.answers) for v in vs)))
 assert len(set(v.root for v in vs))==50
 print('individual', [len(set(v.answers[j] for v in vs)) for j in range(6)])
 out=io.BytesIO();ans=io.BytesIO()
 total=raw=delta=changed=worse=0
 for a,b in itertools.combinations(vs,2):
  frame=m.packet(b,[a]);assert m.decode(frame,b.root,b.panel,a.cache)==b.answers
  total+=1;raw+=len(b.full);delta+=len(frame);changed+=a.answers!=b.answers;worse+=len(frame)>=len(b.full)
  wire(out,ans,a,a.full);wire(out,ans,b,frame)
 print('pairs changed full delta reduction nonimproved',total,changed,raw,delta,1-delta/raw,worse)
 for cmd in [['fast/target/release/reader'],['node','r4/wasm.mjs','fast/w-simd128.wasm'],['node','r4/wasm.mjs','fast/w+simd128.wasm']]:
  assert subprocess.check_output(cmd,input=out.getvalue())==ans.getvalue()
  print(cmd[-1],'exact')
if __name__=='__main__':
 if '--collect' in sys.argv:collect()
 check()

from data import *
from multiprocessing import get_context
import time
def work(i):
 b=vs[i]; size=changed=worse=0
 for a in vs[:i]:
  f=m.packet(b,[a])
  assert m.decode(f,b.root,b.panel,a.cache)==b.answers
  changed+=a.answers!=b.answers
  size+=len(f);worse+=len(f)>=len(b.full)
 return [i,i*len(b.full),size,changed,worse]
if __name__=='__main__':
 t=time.time()
 vs=[verify(r) for r in load('roots')]
 assert len(vs)==len(set(v.root for v in vs))==450
 with get_context('fork').Pool(5) as p:
  result=list(p.imap(work,range(len(vs))))
 Path('r6/pairs.json').write_text(json.dumps(result)+'\n')
 print(list(map(sum,zip(*result))),time.time()-t)

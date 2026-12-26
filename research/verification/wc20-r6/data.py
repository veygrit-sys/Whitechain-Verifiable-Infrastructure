import json,base64,lzma,hashlib,sys
from pathlib import Path
sys.path.insert(0,'r5')
from verify import m,codec,header,read
from sample import panel,P,old
def ordered(path):
 z=sorted(json.load(open(path)),key=lambda r:r['id'])
 assert all(x['id']==i and x['jsonrpc']=='2.0' for i,x in enumerate(z))
 return [x['result'] for x in z]
def save(n,z):
 b=json.dumps(z,sort_keys=True,separators=(',',':')).encode()
 raw=base64.b64encode(lzma.compress(b))
 print(n,len(z),len(raw),hashlib.sha256(b).hexdigest(),flush=True)
 for i in range(0,len(raw),85000):
  Path(f'r6/{n}.{i//85000:02}.b64').write_bytes(raw[i:i+85000]+b'\n')
def load(n):
 raw=b''.join(f.read_bytes().strip() for f in sorted(Path('r6').glob(n+'.*.b64')))
 return json.loads(lzma.decompress(base64.b64decode(raw)))
def rows(n):
 for i in reversed(range(n)):
  z=ordered(P/('p'+str(i)))
  for j in range(45,-1,-5):
   h,*a=z[j:j+5];h.pop('transactions')
   assert int(h['number'],16)==56230068-(i*10+j//5)*21
   yield dict(header=h,accounts=a)
def verify(row):
 h=row['header'];header(h)
 v=m.View(row,range(4))
 assert v.panel==panel
 assert codec.checked_accounts(m,v.root,panel,row['accounts']).answers==v.answers
 assert m.verify_each(v.root,row['accounts'])==24
 return v
if __name__=='__main__':
 data=list(rows(int(sys.argv[1])))
 vs=[verify(r) for r in data]
 assert len(set(v.root for v in vs))==len(data)
 print(len(vs),vs[0].height,vs[-1].height,'answers',len(set(tuple(v.answers) for v in vs)),'paths',len(vs)*24)
 if len(vs)==450:save('roots',data)

"""Compare saved branch samples with independent R6 reference and R7 CLI."""
from pathlib import Path
import json,sys,subprocess,re
sys.path.insert(0,'r7')
from inputs import m,dump,ref,cmd
def hx(x):return '0x'+x.hex()
def accounts(n):
 d=Path('r8/d'+str(n))
 for i in range(256):
  for line in (d/f'sample{i}').read_text().splitlines():
   k,a,p=line.split()
   assert bytes.fromhex(a)==b'WC8-fixture!'+int(k).to_bytes(8,'big')
   assert m.digest(bytes.fromhex(a))[0]==i and int(k)<n
   raw=bytes.fromhex(p)
   # Wrap the stream of RLP strings in a list, then parse with the Python codec.
   z=m.scalar(len(raw)); nodes=m.unrlp(bytes([247+len(z)])+z+raw)
   yield dict(address='0x'+a,nonce='0x1',balance=hex(int(k)+1),accountProof=list(map(hx,nodes)),storageProof=[],storageHash=hx(m.digest(bytes([128]))),codeHash=hx(m.digest(b'')))
def check(n):
 log=Path(f'r8/run{n}.log').read_text()
 assert f'verified={n} ' in log
 root='0x'+re.search(r'root=(\w{64})',log)[1]
 h=dict(number='0x1',hash='0x'+'11'*32,stateRoot=root)
 a=list(accounts(n));assert len(set(x['address'] for x in a))==len(a)==512
 rows=[dict(chain=1875,afterChain=1875,header=h,after=h,tag='0x1',panel=m.panel_of(a[i:i+64]),accounts=a[i:i+64]) for i in range(0,512,64)]
 data=b''.join(map(dump,rows))
 def run(c,x):return list(map(json.loads,subprocess.check_output(c,input=x).splitlines()))
 r=run(cmd+['8'],data)
 assert r==run(ref+['2'],data) and len(r)==8
 assert all(x['status']=='root-verified' for x in r)
 assert [v['balance'] for x in r for v in x['values']]==[x['balance'] for x in a]
 bad=[]
 for i in range(4):
  b=json.loads(dump(rows[i]));v=b['accounts'][0]
  if i==0:v['balance']='0x0'
  if i==1:v['accountProof'].pop()
  if i==2:b['header']['stateRoot']=b['after']['stateRoot']='0x'+'00'*32
  if i==3:b['accounts'].reverse()
  bad.append(dump(b))
 assert run(cmd+['8'],b''.join(bad)+data)==[{'error':'invalid'}]*4+r
 print(n,root,'512 sample accounts, 8 panels, Python and Rust match, 4 rejects, recovery OK')
if __name__=='__main__':
 for n in sys.argv[1:]:check(int(n))

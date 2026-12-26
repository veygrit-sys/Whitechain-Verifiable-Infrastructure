import consensus as c,sys,json
from pathlib import Path
sys.path.insert(0,'r6')
from data import load,m,header,codec
def collect():
 entries=[]
 for i in range(0,100,5):
  z=sorted(json.load(open('/tmp/l7/game'+str(i))),key=lambda x:x['id'])
  assert [x['id'] for x in z]==list(range(10))
  entries.extend([[x['result'],y['result']] for x,y in zip(z[::2],z[1::2])])
 c.save('games',entries)
def check(checkpoint):
 e,votes=c.verify(c.load('beacon'),checkpoint)
 root=c.raw(e['state_root'])
 rows=load('outputs')
 records=c.load('games')
 assert len(rows)==len(records)==100
 seen=set()
 for (i,r,t,claim,local,b),(a,code) in zip(rows,records,strict=True):
  addr='0x'+r[-40:];assert addr not in seen;seen.add(addr)
  codec.checked_accounts(m,root,[(addr,[])],[a])
  code=m.binary(code)
  assert m.digest(code)==c.raw(a['codeHash'])
  header(b)
  out=m.digest(bytes(32)+c.raw(b['stateRoot'])+c.raw(b['withdrawalsRoot'])+c.raw(b['hash']))
  seq=int(t,16).to_bytes(8,'big');assert int(t,16)==int(b['timestamp'],16)
  payload=b'\x01'+seq+(1875).to_bytes(32,'big')+out
  assert out==c.raw(local) and m.digest(payload)==c.raw(claim)
  assert len(code)==301 and code[118:150]==c.raw(claim) and code[186:259]==payload
 print('L1',e['block_number'],'committee',votes,'unique address/code proofs',len(seen),'R6 claim and payload bytes matched')
 a=records[0][0]
 for bad in [bytes(32),c.raw(e['block_hash'])]:
  try:codec.checked_accounts(m,bad,[(a['address'].lower(),[])],[a])
  except (AssertionError,ValueError):continue
  raise AssertionError('wrong state accepted')
 print('2 wrong execution roots rejected')
if __name__=='__main__':
 if '--collect' in sys.argv:collect()
 check(sys.argv[1])

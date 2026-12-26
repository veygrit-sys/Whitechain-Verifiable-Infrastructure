from pathlib import Path
import sys,json,gzip,hashlib,base64,itertools,struct
sys.path.insert(0,'sdk')
import codec
m=codec.load('benchmarks/replay/proof.py')
def read(n):
 b=gzip.decompress(base64.b64decode(Path('r5/'+n+'.b64').read_bytes()))
 return json.loads(b)
def header(h):
 # Rebuild execution header with canonical field order (also handles pre-requestsHash).
 core='parentHash sha3Uncles miner stateRoot transactionsRoot receiptsRoot logsBloom difficulty number gasLimit gasUsed timestamp extraData mixHash nonce'.split()
 opts='baseFeePerGas withdrawalsRoot blobGasUsed excessBlobGas parentBeaconBlockRoot requestsHash blockAccessListHash slotNumber'.split()
 nums='difficulty number gasLimit gasUsed timestamp baseFeePerGas blobGasUsed excessBlobGas slotNumber'.split()
 for i,k in enumerate(opts):
  if h.get(k) is None:
   assert not any(h.get(x) is not None for x in opts[i:]);break
  core.append(k)
 assert m.digest(m.rlp([int(h[k],16) if k in nums else m.binary(h[k]) for k in core]))==m.binary(h['hash'],32)
def views():
 vs=[]
 for i,row in enumerate(read('proofs')):
  h=row['header'];header(h)
  if i:assert h['parentHash']==last
  last=h['hash']
  v=m.View(row,range(2));assert v.height==56230069+i and v.panel==[('0x420000000000000000000000000000000000000f',[0]),('0x4200000000000000000000000000000000000011',[])]
  assert m.verify_each(v.root,row['accounts'])==3
  assert codec.checked_accounts(m,v.root,v.panel,row['accounts']).answers==v.answers
  vs.append(v)
 assert len(vs)==len(set(v.root for v in vs))==100
 return vs
def wire(out,ans,v,f):
 p=m.canonical(v.panel);out.write(struct.pack('<II',len(p),len(f))+v.root+p+f)
 for item in v.answers:ans.write(struct.pack('<I',len(item))+item)
if __name__=='__main__':
 vs=views()
 print('distinct answers',len(set(tuple(v.answers) for v in vs)),flush=True)
 with open('stream.bin','wb') as out,open('answer.bin','wb') as ans:
  for i,v in enumerate(vs):wire(out,ans,v,m.packet(v,vs[i-1:i] if i else []))
 with open('/tmp/pairs5','wb') as out,open('/tmp/ans5','wb') as ans:
  counts=[]
  for a,b in itertools.combinations(vs,2):
   f=m.packet(b,[a]);assert m.decode(f,b.root,b.panel,a.cache)==b.answers
   wire(out,ans,a,a.full);wire(out,ans,b,f)
   counts.append([b.height-a.height,len(b.full),len(f)])
  for low,hi in [(1,99),(1,1),(2,10),(11,50),(51,99)]:
   x=[(a,b) for i,a,b in counts if low<=i<=hi]
   print(low,hi,len(x),sum(a for a,b in x),sum(b for a,b in x),sum(b>=a for a,b in x))

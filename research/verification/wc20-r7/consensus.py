"""Single Fulu period light-client witness. Requires explicit checkpoint trust."""
import sys,json,hashlib,base64,lzma
from pathlib import Path
import pyblst as bls
D=Path('r7')
def need(x):
 if not x:raise ValueError('invalid witness')
def raw(s,n=32):
 need(s.startswith('0x'));b=bytes.fromhex(s[2:]);need(len(b)==n);return b
def sha(x):return hashlib.sha256(x).digest()
def number(x,bits=64):
 v=int(x);need(0<=v<1<<bits);return v.to_bytes(32,'little')
def root(v):
 v=list(v);need(v and all(len(x)==32 for x in v))
 v+=[bytes(32)]*((1<<(len(v)-1).bit_length())-len(v))
 while len(v)>1:v=[sha(a+b) for a,b in zip(v[::2],v[1::2])]
 return v[0]
def beacon(h):
 return root([number(h['slot']),number(h['proposer_index'])]+[raw(h[k]) for k in ('parent_root','state_root','body_root')])
def branch(node,proof,gindex,expected):
 need(len(proof)==gindex.bit_length()-1)
 for item in proof:
  sibling=raw(item);node=sha(sibling+node if gindex&1 else node+sibling);gindex>>=1
 need(gindex==1 and node==raw(expected))
def execution(h):
 e=h['execution'];bloom=raw(e['logs_bloom'],256)
 extra=bytes.fromhex(e['extra_data'][2:]);need(len(extra)<=32)
 chunks=[raw(e['parent_hash']),raw(e['fee_recipient'],20).ljust(32,b'\0'),raw(e['state_root']),raw(e['receipts_root']),root([bloom[i:i+32] for i in range(0,256,32)]),raw(e['prev_randao'])]
 chunks+=[number(e[k]) for k in ['block_number','gas_limit','gas_used','timestamp']]
 chunks+=[sha(extra.ljust(32,b'\0')+number(len(extra))),number(e['base_fee_per_gas'],256),raw(e['block_hash']),raw(e['transactions_root']),raw(e['withdrawals_root']),number(e['blob_gas_used']),number(e['excess_blob_gas'])]
 branch(root(chunks),h['execution_branch'],25,h['beacon']['body_root'])
def pubkey(key):
 p=bls.BlstP1Element.uncompress(raw(key,48))
 need(p.compress()!=bytes([192])+bytes(47));return p
def verify(w,checkpoint):
 b,u=w
 need(b['version']==u['version']=='fulu')
 b=b['data'];u=u['data']
 bh=b['attested_header']['beacon'];a=u['attested_header']['beacon'];f=u['finalized_header']['beacon']
 need(beacon(bh)==raw(checkpoint))
 st,fin,att,sig=map(int,[bh['slot'],f['slot'],a['slot'],u['signature_slot']])
 need(15941697==st<fin<=att<sig and sig//8192==att//8192==fin//8192==st//8192+1==1947)
 c=b['next_sync_committee'];pk=c['pubkeys'];need(len(pk)==512)
 def kroot(s):
  x=raw(s,48);return sha(x+bytes(16))
 branch(sha(root(map(kroot,pk))+kroot(c['aggregate_pubkey'])),b['next_sync_committee_branch'],87,bh['state_root'])
 for h in (b['attested_header'],u['attested_header'],u['finalized_header']):execution(h)
 branch(beacon(f),u['finality_branch'],169,a['state_root'])
 ag=u['sync_aggregate'];bits=int.from_bytes(raw(ag['sync_committee_bits'],64),'little')
 need(bits.bit_count()*3>=1024)
 keys=[pubkey(key) for i,key in enumerate(pk) if bits>>i&1]
 key=keys[0]
 for x in keys[1:]:key=key+x
 need(key.compress()!=bytes([192])+bytes(47))
 genesis=bytes.fromhex('4b363db94e286120d76eb905340fdd4e54bfe9f06bf33ff6cf5ad27f511bfe95')
 domain=bytes.fromhex('07000000')+sha(bytes([6])+bytes(31)+genesis)[:28]
 msg=sha(beacon(a)+domain)
 point=bls.BlstP2Element.hash_to_group(msg,b'BLS_SIG_BLS12381G2_XMD:SHA-256_SSWU_RO_POP_')
 generator=pubkey('0x97f1d3a73197d7942695638c4fa9ac0fc3688c4f9774b905a14e3a3f171bac586c55e83ff97a1aeffb3af00adb22c6bb')
 signature=bls.BlstP2Element.uncompress(raw(ag['sync_committee_signature'],96))
 need(bls.final_verify(bls.miller_loop(key,point),bls.miller_loop(generator,signature)))
 return u['finalized_header']['execution'],bits.bit_count()
def save(name,w):
 b=json.dumps(w,sort_keys=True,separators=(',',':')).encode()
 z=base64.b64encode(lzma.compress(b));print(name,len(z),hashlib.sha256(b).hexdigest())
 for i in range(0,len(z),80000):(D/f'{name}.{i//80000:02}.b64').write_bytes(z[i:i+80000]+b'\n')
def load(name):
 return json.loads(lzma.decompress(base64.b64decode(b''.join(x.read_bytes().strip() for x in sorted(D.glob(name+'.*.b64'))))))
if __name__=='__main__':
 import copy
 checkpoint=sys.argv[1]
 if '--collect' in sys.argv:
  def pair(n):
   a,b=[json.load(open('/tmp/l7/'+n+s)) for s in ('','2')]
   need(json.dumps(a,sort_keys=True).lower()==json.dumps(b,sort_keys=True).lower());return a
  need(pair('first')['data']['root']==checkpoint)
  save('beacon',[pair('old')[0],pair('up')[0]])
 w=load('beacon');e,count=verify(w,checkpoint);print('signers',count,e['block_number'],e['block_hash'])
 for path in [(0,'data','next_sync_committee_branch',0),(1,'data','finality_branch',1),(1,'data','finalized_header','execution','block_hash'),(1,'data','sync_aggregate','sync_committee_bits')]:
  case=copy.deepcopy(w);r=case
  for k in path[:-1]:r=r[k]
  s=r[path[-1]];r[path[-1]]='0x'+('1' if s[2]=='0' else '0')+s[3:]
  try:verify(case,checkpoint)
  except ValueError:continue
  raise AssertionError(path)
 print('4 witness mutations rejected')

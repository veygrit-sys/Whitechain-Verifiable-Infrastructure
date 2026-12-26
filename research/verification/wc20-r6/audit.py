from data import *
import csv,itertools
def readq(p,sha):
 b=Path(p).read_bytes()
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==sha
 return list(csv.DictReader(b.decode().splitlines(),delimiter='\t'))
q=readq('research/questions.tsv','87ba17a6a4ea1584951e74bf0141bdee49a15132')+readq('wc2/additional.tsv','8819b03020560df384bd1797df2d74bde721d15f')
assert len(q)==600
bx=load('series')
assert len(bx)==10000 and len(set(a[1] for a in bx))==10000
assert all(a[0]+1==b[0] and a[1]==b[2] and a[3]<b[3] for a,b in zip(bx,bx[1:]))
assert min(int(a[6]) for a in bx)==5000000000
wide=load('roots');mix=load('mixed')
for r in wide+read('proofs'):
 h=r['header'];header(h)
 b=bx[int(h['number'],16)-bx[0][0]]
 assert b[1]==h['hash'] and int(h['gasUsed'],16)==int(b[5]) and int(h['baseFeePerGas'],16)==int(b[6])
sets=[set(r['header']['stateRoot'] for r in d) for d in [wide,mix,read('active')+read('proofs')]]
print('roots',len(sets[0]|sets[1]),'prior overlap',len((sets[0]|sets[1])&sets[2]))
print('contracts',len(set(a['address'].lower() for r in wide+mix for a in r['accounts'])))
out=load('outputs');assert len(out)==len(set(o[3] for o in out))==100
for i,r,ts,c,l,h in out:
 header(h);assert int(r[2:66],16)==5 and int(h['timestamp'],16)==int(ts,16)
 v=m.digest(bytes(32)+m.binary(h['stateRoot'],32)+m.binary(h['withdrawalsRoot'],32)+m.binary(h['hash'],32))
 assert v==m.binary(l,32) and m.digest(bytes([1])+int(ts,16).to_bytes(8,'big')+(1875).to_bytes(32,'big')+v)==m.binary(c,32)
fs=load('charges');assert len(set((n,j) for n,j,*_ in fs))==len(fs)==1000
assert all(g*p+l==t and p>0 for n,j,g,p,l,t in fs)
print('tx in block series',sum(bx[0][0]<=r[0]<=bx[-1][0] for r in fs))
for name in ['series','roots','mixed','outputs','charges']:
 b=json.dumps(load(name),separators=(',',':'),sort_keys=True).encode()
 print(name,hashlib.sha256(b).hexdigest())
# No live fetching. Exercise restore of missing heights against the intact index.
index={a[0]:a for a in bx}
for stride in [2,17,101]:
 known={k:v for i,(k,v) in enumerate(index.items()) if i%stride}
 missing=set(range(bx[0][0],bx[-1][0]+1))-set(known)
 assert len(missing)==10000-len(known)
 known.update({k:index[k] for k in missing})
 assert [known[k] for k in sorted(known)]==bx
 print('synthetic gaps',stride,len(missing))
# 15 nonempty account panels on first and last root.
for row in [wide[0],wide[-1]]:
 vs=[m.View(row,[i for i in range(4) if mask>>i&1]) for mask in range(1,16)]
 for a,b in itertools.permutations(vs,2):
  assert m.decode(m.packet(b,[a]),b.root,b.panel,a.cache)==b.answers
print('same-root changes (separate)',420)
e={1:'account paths',3:'storage paths',7:'100 older L2 outputs only',16:'RPC balance',20:'mixed answers',22:'payload',24:'same-root dictionary',27:'exact Rust output',31:'distinct roots',56:'receipt totals',81:'RPC only',84:'header link',92:'bounded WASM',93:'mixed parity',95:'offline SDK',96:'conditional refinement',99:'same panel'}
f={346:'21000*5=105000 gwei under assumed floor',350:'0/10000 in mainnet series',351:'101>100',352:'Scope.reserve',354:'Scope.zeroTooMuch',355:'receipt totals only, pre-state missing',381:'Scope.links',401:'Scope.count',402:'[1,1,3] length 3 missing 2',403:'Scope.gap',404:'Scope.links',405:'three synthetic refills',410:'pairs.json and mix.log',411:'Scope.panelCounts',412:'Scope.panelCounts',415:'420 panel changes',599:'Scope.joint'}
assert 21000*5==105000 and 80+15+6>100 and set([1,1,3])!={1,2,3}
with open('r6/coverage.tsv','w') as file:
 print('id','related_scope','decision',sep='\t',file=file)
 for i,row in enumerate(q,1):
  assert row['id']==f'WCQ-{i:03}'
  s=e.get((i+2)//3) if i<=300 else f.get(i)
  print(row['id'],s or 'prior only','no automatic promotion',sep='\t',file=file)
print('related',len(e)*3+len(f))

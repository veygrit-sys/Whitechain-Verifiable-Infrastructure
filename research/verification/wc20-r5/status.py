import json,csv,hashlib,pathlib
def rows(path,sha):
 b=pathlib.Path(path).read_bytes()
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==sha
 return list(csv.DictReader(b.decode().splitlines(),delimiter='\t'))
q=rows('research/questions.tsv','87ba17a6a4ea1584951e74bf0141bdee49a15132')+rows('wc2/additional.tsv','8819b03020560df384bd1797df2d74bde721d15f')
assert len(q)==600
e={1:'account paths',3:'slot 0',7:'ten older output observations only',8:'1875 only',16:'balance response',20:'40 active heights',22:'two fixed keys',24:'empty cache recovery',26:'cached digest invariant',27:'all.log',31:'pairs.log + active.log',32:'stale root rejection',33:'replay.log',34:'root binding only',35:'sampled gaps only',56:'20 paid receipts',81:'provider observations only',84:'height and root cache key',92:'WASM bounded',93:'SIMD parity',95:'sdk.json vs engine',96:'abstract cached digest',99:'bound panel'}
e2={350:'100 base fees',355:'historical charges only, no prequote',381:'anchor gap',382:'hash crosscheck',385:'mainnet only',390:'LRU simulation',401:'1000 linked rows',403:'no observed gaps',404:'999 links',406:'delta reproduction',409:'limited sample',410:'5730 pairs',575:'two streams',580:'SDK pack',592:'LRU simulation',599:'paired threshold',600:'paired results'}
with open('r5/coverage.tsv','w') as f:
 print('id','R5_scope','admission',sep='\t',file=f)
 for i,r in enumerate(q,1):
  assert r['id']==f'WCQ-{i:03}'
  k=e.get((i+2)//3) if i<=300 else e2.get(i)
  print(r['id'],k or 'prior only','no promotion',sep='\t',file=f)
print('related',sum('prior only' not in l for l in open('r5/coverage.tsv'))-1)
for n in ['bench','active']:
 for line in open('r5/'+n+'.jsonl'):
  z=json.loads(line);med=z['median'];samples=z['samples']
  for k in ['python','rust']:
   a,b=med[k];c,d=med['fast']
   print(n,z['repeat'],k,a,b,c,d,round(a/c,3),round(100-100*d/b,3),sum(t>=20*u and r>=10*s for (t,r),(u,s) in zip(samples[k],samples['fast'])))

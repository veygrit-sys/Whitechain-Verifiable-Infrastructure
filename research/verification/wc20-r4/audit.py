import csv,pathlib,json,hashlib
p=pathlib.Path('r4')
src=pathlib.Path('research/questions.tsv').read_bytes()
assert hashlib.sha1(b'blob '+str(len(src)).encode()+b'\0'+src).hexdigest()=='87ba17a6a4ea1584951e74bf0141bdee49a15132'
rows=list(csv.DictReader(src.decode().splitlines(),delimiter='\t'))
assert len(rows)==len(set(x['id'] for x in rows))==300
related={1:'archived outputs, no independent root',2:'fixed absent address',3:'7 storage keys',5:'bounded profile only',21:'unique pointer lookup',26:'two 128-bit equality lemma',27:'answer equality on 1953 pairs',29:'complete prior cache',31:'1953 distinct-root pairs, conditional patch theorem',33:'missing cache rejection, fallback pending',34:'cache local to stream',35:'finite snapshot intervals only',81:'provider trust unchanged',84:'expected root binding',92:'WASM size restrictions',93:'32-byte SIMD equality',95:'single and repeated process comparison',96:'abstract patch semantics',98:'coordinate history induction',99:'expected root checked, chain supplied externally',100:'scope restrictions'}
with open(p/'coverage.tsv','w') as f:
 print('id','parent','kind','R4_related_scope','admission',sep='\t',file=f)
 for i,q in enumerate(rows):
  assert q['parent']==f'WCC-{i//3+1:03}'
  print(q['id'],q['parent'],q['kind'],related.get(i//3+1,'prior records only'),'no promotion',sep='\t',file=f)
for name in ('white_rc','eth_rc'):
 for line in (p/(name+'.jsonl')).read_text().splitlines():
  d=json.loads(line);a,b=d['median']['python'],d['median']['rust']
  assert all(len(v)==8 for v in d['samples'].values())
  print(name,d['repeat'],round(a[0]/b[0],3),round(100-100*b[1]/a[1],3),sum(t>=20*u and m>=10*n for (t,m),(u,n) in zip(d['samples']['python'],d['samples']['rust'])))

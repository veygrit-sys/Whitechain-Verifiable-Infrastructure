from pathlib import Path
import hashlib,re,csv,json,statistics,subprocess
D=Path('r7')
def table(path,sha=None):
 b=Path(path).read_bytes()
 if sha:assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==sha
 return list(csv.DictReader(b.decode().splitlines(),delimiter='\t'))
q=table('research/questions.tsv','87ba17a6a4ea1584951e74bf0141bdee49a15132')+table('wc2/additional.tsv','8819b03020560df384bd1797df2d74bde721d15f')
prior=table('r6/coverage.tsv')
assert len(q)==len(prior)==600
ids=set()
for name in ('Stream','Individual','Replay'):
 s=subprocess.check_output(['lean','-DwarningAsError=true',str(D/(name+'.lean'))]).decode()
 assert 'sorry' not in s
 print(name,len(s.splitlines()))
 if name=='Individual':ids={int(x) for x in re.findall(r"WC7.q(\d+)'",s)}
assert len(ids)==45
e={3:'faults.log account paths',9:'faults.log storage paths',21:'l1.log claim only, no game eligibility',27:'l1.log code only, maturity open',282:'replay.log canonical traces',285:'results.jsonl offline',288:'Stream.lean Replay.lean partial',579:'Stream.lean FIFO premise',599:'metrics below'}
with open(D/'coverage.tsv','w') as f:
 print('id','statement_sha256','prior_scope','r7_evidence','decision',sep='\t',file=f)
 for i,(r,p) in enumerate(zip(q,prior),1):
  assert r['id']==p['id']==f'WCQ-{i:03}'
  digest=hashlib.sha256((r.get('statement') or r['question']).encode()).hexdigest()
  print(r['id'],digest,p['related_scope'],f'Individual.lean q{i}' if i in ids else e.get(i,'-'),'model checked' if i in ids else 'partial' if i in e else 'unchanged',sep='\t',file=f)
print('600 rows',len(ids),'model',len(e),'partial',600-len(ids)-len(e),'unchanged')
for names in [('results.jsonl','shuffle.jsonl'),('extra.jsonl',)]:
 total=passed=rss=0
 for name in names:
  for line in (D/name).read_text().splitlines():
   r=json.loads(line)
   ratios=[(a['r6'][0]/a['rust'][0],100*(1-a['rust'][1]/a['r6'][1])) for a in r['trials']]
   assert len(ratios)==6 and list(map(min,zip(*ratios)))==r['minima'] and list(map(statistics.median,zip(*ratios)))==r['median']
   assert sum(x>=20 and y>=90 for x,y in ratios)==r['joint']
   total+=6;passed+=r['joint'];rss+=sum(y>=90 for x,y in ratios)
   print(name,r['cohort'],r['n'],*(round(x,3) for x in r['median']+r['minima']),r['joint'])
 print('trials',total,'joint',passed,'RSS',rss)

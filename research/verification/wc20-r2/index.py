from pathlib import Path
import csv,json
d=Path(__file__).parent
def rows(p):return list(csv.DictReader(open('research/'+p+'.tsv'),delimiter='\t'))
cs=rows('conjectures');qs=rows('questions')
notes=(d/'review.txt').read_text().splitlines()
assert len(notes)==len(cs)==100 and len(qs)==len({q['id'] for q in qs})==300
assert len(set(q['area'] for q in qs))==20
with (d/'audit.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['WCQ','WCC','WC','kind','source_claim','review_or_next_test','scope'])
 for i,(c,n) in enumerate(zip(cs,notes)):
  assert c['id']==f'WCC-{i+1:03}' and len(n.split('|'))==3
  for j,(k,t) in enumerate(zip(['theory','counterexample','verification'],n.split('|'))):
   q=qs[3*i+j]
   assert q['parent']==c['id'] and q['kind']==k and q['statement'].startswith(c['statement'])
   w.writerow([q['id'],c['id'],c['parent'],k,c['statement'],t,'review only' if j<2 else 'test scope or pending; see evidence'])
s=json.load(open(d/'extra.json'))['subsets']
assert len(s)==15 and all(x[1]<x[4] for x in s)
assert sum(x[1]<x[2] for x in s)==11
assert all(x[1]<=y[1] for x in s for y in s if set(x[0])<=set(y[0]))
assert json.load(open(d/'native.json'))['reference_sha256']==json.load(open(d/'paired.json'))['reference']
assert 'sorryAx' not in (d/'bounds.log').read_text()+(d/'formal.log').read_text()
assert sum(x[5]<x[6] for x in s)==11

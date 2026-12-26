import csv,json,pathlib
d=pathlib.Path(__file__).parent
links={}
for group,ids in {
 'stale:height only':[6,7,10,81,84,99],
 'migration:conditional':[11,15],
 'delta:fixed root':[22,24,27,29,31,34,35],
 'pending:single accounting step':[36,40],
 'saved game metadata only':[41,42,43,44,45],
 'refine:serialized and busy':[46,47,48,49,52,64,86,87,96,98],
 'simd:byte equality only':[26,92,93],
 'timing:decoder only':[25,95]}.items():
 for i in ids:links[i]=group
rows=list(csv.DictReader(open('research/questions.tsv'),delimiter='\t'))
assert len(rows)==len({r['id'] for r in rows})==300
with open(d/'coverage.tsv','w') as f:
 print('id','parent','kind','related_evidence_only','resolution',sep='\t',file=f)
 for i,r in enumerate(rows):
  assert r['parent']==f'WCC-{i//3+1:03}'
  print(r['id'],r['parent'],r['kind'],links.get(i//3+1,'see R2'), 'no full promotion',sep='\t',file=f)
assert 'sorryAx' not in (d/'lean.log').read_text()
print(len(links))

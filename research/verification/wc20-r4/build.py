from pathlib import Path
import sys,json,gzip,hashlib,struct,itertools
sys.path.insert(0,'benchmarks/replay')
import proof as m
d=Path(__file__).parent
views=[]
for line in (d/'data.sha256').read_text().splitlines():
 sha,f=line.split()
 assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==sha
 for row in json.load(gzip.open(f)):
  m.check_header(row)
  v=m.View(row,range(len(row['accounts'])))
  assert m.verify_each(v.root,row['accounts'])==17
  views.append(v)
views.sort(key=lambda v:v.height)
assert len(set(v.root for v in views))==len(views) and all(v.panel==views[0].panel for v in views)
with open('stream.bin','wb') as out,open('answer.bin','wb') as ans:
 for i,v in enumerate(views):
  frame=m.packet(v,views[i-1:i] if i else [])
  panel=m.canonical(v.panel)
  out.write(struct.pack('<II',len(panel),len(frame))+v.root+panel+frame)
  for item in v.answers:ans.write(struct.pack('<I',len(item))+item)
stats=[]
for a,b in itertools.combinations(views,2):
 frame=m.packet(b,[a])
 assert m.decode(frame,b.root,b.panel,a.cache)==b.answers
 stats.append((len(b.full),len(frame)))
print(json.dumps(dict(roots=len(views),pairs=len(stats),first=views[0].height,last=views[-1].height,full=sum(x for x,y in stats),delta=sum(y for x,y in stats),worse=sum(y>=x for x,y in stats))))

from data import *
import subprocess,time,statistics,tempfile
def rss(pid):
 try:
  n=int(Path(f'/proc/{pid}/statm').read_text().split()[1])
  children=[]
  for f in Path("/proc").glob("[0-9]*/stat"):
   try:
    if int(f.read_text().split(")")[-1].split()[1])==pid:children.append(int(f.parent.name))
   except (FileNotFoundError,ProcessLookupError,IndexError,PermissionError):pass
 except (FileNotFoundError,ProcessLookupError,IndexError):return 0
 return n*4+sum(rss(int(x)) for x in children)
def run(rows,k):
 with tempfile.TemporaryFile() as fi,tempfile.TemporaryFile() as fo:
  fi.write(json.dumps(rows,separators=(',',':')).encode());fi.seek(0)
  t=time.perf_counter()
  p=subprocess.Popen(['node','r6/test.ts',k],stdin=fi,stdout=fo)
  peak=0
  while p.poll()==None:
   peak=max(peak,rss(p.pid));time.sleep(.002)
  elapsed=(time.perf_counter()-t)*1000
  assert p.returncode==0 and peak>0
  fo.seek(0)
  return [elapsed,peak],fo.read()
assert __import__('os').sysconf('SC_PAGE_SIZE')==4096
for group,source in [('active',read('active')),('wide',load('roots'))]:
 for n in [1,16,40]:
  trials=[]
  for i in range(6):
   rows=[source[(i*7+j*len(source)//n)%len(source)] for j in range(n)]
   r={};ref=None
   for k in (['batch','alpha'] if i%2 else ['alpha','batch']):
    r[k],v=run(rows,k)
    if ref is not None:assert ref==v
    ref=v
   trials.append(r)
  ratios=[[x['alpha'][0]/x['batch'][0],1-x['batch'][1]/x['alpha'][1]] for x in trials]
  print(json.dumps(dict(group=group,n=n,median=[statistics.median(z) for z in zip(*ratios)],pass_count=sum(a>=20 and b>=.90 for a,b in ratios),trials=trials)),flush=True)

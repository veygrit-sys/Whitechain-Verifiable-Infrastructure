from inputs import *
import tempfile,statistics,time,os
from pathlib import Path
def tree(pid):
 try:
  v=int(Path(f'/proc/{pid}/statm').read_text().split()[1])*4
  for f in Path('/proc').glob('[0-9]*/stat'):
   try:
    if int(f.read_text().split(')')[-1].split()[1])==pid:v+=tree(int(f.parent.name))
   except (FileNotFoundError,ProcessLookupError,PermissionError,IndexError):pass
  return v
 except (FileNotFoundError,ProcessLookupError,IndexError):return 0
assert os.sysconf('SC_PAGE_SIZE')==4096
def run(c,src,out):
 src.seek(0);out.seek(0);out.truncate()
 start=time.perf_counter_ns()
 p=subprocess.Popen(['./meter']+c,stdin=src,stdout=out,stderr=subprocess.PIPE)
 peak=0
 while p.poll() is None:
  peak=max(peak,tree(p.pid));time.sleep(.002)
 err=p.stderr.read();assert p.returncode==0,err[:500]
 t,h=map(float,err.split())
 return [t,max(peak,h),h]
def test(name,rows,n,trials):
 res=[]
 for i in range(trials):
  with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as a,tempfile.TemporaryFile() as b:
   for j in range(n):f.write(rows[(i*11+j)%len(rows)])
   r={}
   for k,c,o in ([('r6',ref,a),('rust',cmd+['8'],b)][::1 if i%2 else -1]):r[k]=run(c,f,o)
   a.seek(0);b.seek(0)
   for j in range(n):
    x,y=json.loads(a.readline()),json.loads(b.readline())
    assert x==y and x['status']=='root-verified'
   assert not a.read() and not b.read()
   res.append(r)
 ratios=[(r['r6'][0]/r['rust'][0],100*(1-r['rust'][1]/r['r6'][1])) for r in res]
 print(json.dumps(dict(cohort=name,n=n,median=list(map(statistics.median,zip(*ratios))),minima=list(map(min,zip(*ratios))),joint=sum(x>=20 and y>=90 for x,y in ratios),trials=res)),flush=True)
if __name__=='__main__':
 for name,rs in sources().items():
  rows=[dump(row(r)) for r in rs]
  for n in (1,40,1000):test(name,rows,n,6)

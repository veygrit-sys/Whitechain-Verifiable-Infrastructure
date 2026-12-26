"""Compare full rebuild vs adding an immutable disjoint range to a directory."""
from pathlib import Path
import time,subprocess,json,hashlib,os,sys
idx='r8/index'
def build(d,files):
 t=time.perf_counter()
 with subprocess.Popen([idx,'build',d],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL) as p:
  for path in files:
   with open(path,'rb') as f:
    while b:=f.read(1<<20):p.stdin.write(b)
  p.stdin.close();assert p.wait()==0
 return time.perf_counter()-t
def edge(f,end):
 with open(f,'rb') as s:
  if end:s.seek(-20,2)
  b=s.read(20);assert len(b)==20;return b
def append(runs,extra,dest):
 # Precondition: trusted immutable, internally sorted, deduplicated runs, no deletes.
 files=[*runs,extra];last=None;entries=[]
 for f in files:
  n=f.stat().st_size;assert n and n%20==0
  a,b=edge(f,False),edge(f,True)
  if last is not None and last>=a:raise ValueError('overlap requires merge')
  entries.append([str(f),n//20,a.hex(),b.hex()]);last=b
 with dest.open('x') as out:
  json.dump(entries,out);out.flush();os.fsync(out.fileno())
def digest(files):
 h=hashlib.sha256()
 for f in files:
  with f.open('rb') as s:
   while b:=s.read(1<<20):h.update(b)
 return h.hexdigest()
def main():
 base=Path('r8/i10000000/keys')
 d=Path('r8/growth');d.mkdir()
 # Generate a reversed 1% tail outside the timed portion of both runs.
 x=d/'delta'
 with x.open('xb') as f:
  for i in reversed(range(10000000,10100000)):f.write(b'WC8-fixture!'+i.to_bytes(8,'big'))
 for i in range(4):
  full=d/f'full{i}';delta=d/f'delta{i}';manifest=d/f'list{i}'
  def inc():
   t=time.perf_counter();build(delta,[x]);append([base],delta/'keys',manifest)
   return time.perf_counter()-t
  if i%2:t2=inc();t1=build(full,[base,x])
  else:t1=build(full,[base,x]);t2=inc()
  paths=[Path(v[0]) for v in json.loads(manifest.read_text())]
  a=digest(paths);assert a==digest([full/'keys'])
  assert (full/'keys').stat().st_size==202000000
  try:append([base],base,d/'bad')
  except ValueError:pass
  else:raise AssertionError()
  print(json.dumps(dict(full_s=t1,incremental_s=t2,speed=t1/t2,sha256=a)),flush=True)
if __name__=='__main__':main()

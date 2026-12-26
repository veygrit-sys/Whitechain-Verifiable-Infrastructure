import subprocess,statistics,json,tempfile,pathlib,struct
cmds={'python':['python3','r4/base.py'],'rust':['r4/target/release/reader'],'wasm':['node','r4/wasm.mjs','w-simd128.wasm'],'simd':['node','r4/wasm.mjs','w+simd128.wasm']}
cmds.update(fast=["fast/target/release/reader"],fw=["node","r4/wasm.mjs","fast/w-simd128.wasm"],fs=["node","r4/wasm.mjs","fast/w+simd128.wasm"])
data=pathlib.Path('stream.bin').read_bytes();oracle=pathlib.Path('answer.bin').read_bytes()
def run(k,x,y):
 with tempfile.TemporaryFile() as fi,tempfile.TemporaryFile() as fo:
  fi.write(x);fi.seek(0)
  r=subprocess.run(['./meter',*cmds[k]],stdin=fi,stdout=fo,stderr=subprocess.PIPE)
  if y==None:
   assert r.returncode==2,k
   return
  assert not r.returncode,r.stderr
  fo.seek(0);assert fo.read()==y
  return list(map(float,r.stderr.split()))
n,m=struct.unpack('<II',data[:8]);end=40+n+m
for k in cmds:
 if len(data)>20000:run(k,data[end:],None)
 for neg in [data[:end-1],data[:8]+bytes(32)+data[40:end],data[:4]+struct.pack('<I',m+1)+data[8:end]+b'x']:
  run(k,neg,None)
for repeat in ((1,100) if len(data)<20000 else (1,10)):
 samples={k:[] for k in cmds}
 for i in range(7):
  keys=list(cmds);keys=keys[i%7:]+keys[:i%7]
  for k in keys:samples[k].append(run(k,data*repeat,oracle*repeat))
 print(json.dumps(dict(repeat=repeat,samples=samples,median={k:list(map(statistics.median,zip(*s))) for k,s in samples.items()})),flush=True)

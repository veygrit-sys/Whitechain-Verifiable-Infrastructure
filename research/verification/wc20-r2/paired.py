from pathlib import Path
import tempfile, subprocess, random, hashlib, time, statistics, json, sys
assert sys.byteorder=='little'
src=Path('benchmarks/native')
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp)
 cpp=(src/'add.cpp').read_text().replace('int main(){','int main(){ static char in[8192],out[8192]; if(setvbuf(stdin,in,_IOFBF,8192)||setvbuf(stdout,out,_IOFBF,8192))return 4;')
 (d/'buf.cpp').write_text(cpp)
 subprocess.run(['g++','-std=c++17','-O3',d/'buf.cpp','-o',d/'cpp'],check=True)
 subprocess.run(['rustc','-O','--edition=2021',src/'add.rs','-o',d/'rust'],check=True)
 rng=random.Random(20261226);M=2**256-1; ref=hashlib.sha256()
 with (d/'input').open('wb') as inp:
  for i in range(1000000):
   a,b=[(0,0),(M,1),(M,M),(1<<255,1<<255)][i] if i<4 else (rng.getrandbits(256),rng.getrandbits(256))
   inp.write(a.to_bytes(32,'little')+b.to_bytes(32,'little'))
   ref.update((a+b).to_bytes(33,'little'))
 results={'cpp':[],'rust':[]}
 for i in range(10):
  for name in (['cpp','rust'] if i%2==0 else ['rust','cpp']):
   with (d/'input').open('rb') as inp,(d/'output').open('wb') as out:
    t=time.perf_counter_ns()
    subprocess.run([d/name],stdin=inp,stdout=out,check=True)
    results[name].append((time.perf_counter_ns()-t)/1e6)
   with (d/'output').open('rb') as out: assert hashlib.file_digest(out,'sha256').digest()==ref.digest()
 print(json.dumps(dict(ms=results,medians={k:statistics.median(v) for k,v in results.items()},reference=ref.hexdigest())))

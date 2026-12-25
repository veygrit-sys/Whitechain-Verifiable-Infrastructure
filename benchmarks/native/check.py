"""Deterministic full-output comparison, synthetic 256-bit addition only."""
import hashlib,json,os, pathlib,random,subprocess,sys,tempfile,time
N=1_000_000; MASK=(1<<256)-1
here=pathlib.Path(__file__).resolve().parent
def hashfile(p):
    with open(p,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
with tempfile.TemporaryDirectory() as tmp:
    assert sys.byteorder=='little', 'C++ fixture assumes little endian host'
    t=pathlib.Path(tmp); data=t/'input'; ref=t/'reference'; rng=random.Random(20261226)
    with data.open('wb') as x,ref.open('wb') as y:
        for i in range(N):
            if i<4: a,b=[(0,0),(MASK,1),(MASK,MASK),(1<<255,1<<255)][i]
            else:a,b=rng.getrandbits(256),rng.getrandbits(256)
            x.write(a.to_bytes(32,'little')+b.to_bytes(32,'little'))
            z=a+b;y.write((z&MASK).to_bytes(32,'little')+bytes([z>>256]))
    expected=hashfile(ref); reports=[]
    rustc=os.environ.get('RUSTC','rustc')
    for name,cmd in [('cpp',['c++','-O3','-std=c++17',str(here/'add.cpp')]),('rust',[rustc,'-O','--edition=2021',str(here/'add.rs')])]:
        exe=t/name;subprocess.run(cmd+['-o',str(exe)],check=True)
        out=t/'out';runs=[]
        for i in range(3):
            log=t/'time'; start=time.perf_counter()
            with data.open('rb') as inp,out.open('wb') as dst:
                proc=subprocess.Popen([str(exe)],stdin=inp,stdout=dst)
                _,status,usage=os.wait4(proc.pid,0);proc.returncode=os.waitstatus_to_exitcode(status);assert proc.returncode==0
            elapsed=time.perf_counter()-start; assert hashfile(out)==expected
            runs.append({'seconds':elapsed,'peak_rss_KiB':usage.ru_maxrss})
        reports.append({'implementation':name,'runs':runs,'verified_output_sha256':expected})
    print(json.dumps({'rows':N,'scope':'synthetic integer arithmetic, not SDK, not live blockchain','input_sha256':hashfile(data),'reference_sha256':expected,'output_bytes':ref.stat().st_size,'runs':reports},indent=2))

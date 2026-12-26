"""Offline engine-only comparison: same framed input/output, fresh processes, wait4 RSS."""
import base64, hashlib, json, os, pathlib, platform, statistics, struct, subprocess, sys, tempfile, time
from codec import load,read_pinned,run
def env(n,d):return str(pathlib.Path(os.environ.get(n,d)).resolve())
def source():
    return load(env('PROOF','../upstream/proof.py'))
def frames(m):
    data=[]; answers=[]; stats=[]
    for f,pin,var,default in [('mainnet','e43e45f1569a177bcbefbbec2849ff35e7ff651f','MAINNET','../fixtures/mainnet.json'),('testnet','033ab8c02b55047e799f1800203861cb60ce6aa5','TESTNET','../fixtures/testnet.json')]:
        d=json.loads(read_pinned(env(var,default),pin)); rows=d['l2'] if f=='mainnet' else d['latest']
        h=next(x['result'] for x in rows if x['method']=='eth_getBlockByNumber') if f=='mainnet' else d['matched_header']
        a=[x['result'] for x in rows if x['method']=='eth_getProof']; panel=m.panel_of(a); root=h['stateRoot']
        q=dict(op='pack',root=root,panel=panel,accounts=a); r=run(m,q); b=base64.b64decode(r['packet']); p=m.canonical(panel)
        single=[run(m,dict(op='pack',root=root,panel=[list(k)],accounts=[x])) for k,x in zip(panel,a)]
        sep=sum(len(base64.b64decode(x['packet']))+x['panelBytes'] for x in single)
        data.append(struct.pack('<II',len(p),len(b))+bytes.fromhex(root[2:])+p+b)
        answers.append(b''.join(struct.pack('<I',len(x)//2)+bytes.fromhex(x) for x in r['answers']))
        stats.append(dict(network=f,accounts=len(a),paths=len(r['answers']),shared_bytes=len(b)+len(p),separate_bytes=sep,reduction_pct=100*(1-(len(b)+len(p))/sep)))
    return b''.join(data),b''.join(answers),stats
def decode():
    m=source(); inp=sys.stdin.buffer; out=sys.stdout.buffer
    while h:=inp.read(8):
        n,k=struct.unpack('<II',h); root=inp.read(32); p=json.loads(inp.read(n)); b=inp.read(k)
        for a in m.decode(b,root,p,{}):out.write(struct.pack('<I',len(a)));out.write(a)
def timed(cmd,infile,outfile,errfile):
    meter=env('METER','../r4/meter')
    with open(infile,'rb') as i,open(outfile,'wb') as o,open(errfile,'wb') as e:
        subprocess.run([meter,*cmd],stdin=i,stdout=o,stderr=e,check=True,timeout=30)
    ms,rss=pathlib.Path(errfile).read_text().strip().split()
    return dict(ms=float(ms),rss_kib=int(rss))
def main():
    stream,expected,sizes=frames(source())
    import shutil
    node=shutil.which('node');runner=env('WASM_RUNNER','../r4/wasm.mjs')
    commands=[[sys.executable,str(pathlib.Path(__file__).resolve()),'--decode'],[env('RUST_READER','../r4/target/release/reader')],[node,runner,env('WASM','../r4/target/wasm32-unknown-unknown/release/wcstream.wasm')],[node,runner,env('SIMD','../r4/target-simd/wasm32-unknown-unknown/release/wcstream.wasm')]]
    labels=['python','rust','wasm','simd'];record=[]
    with tempfile.TemporaryDirectory() as d:
        p=pathlib.Path(d);i,o,e=[p/x for x in ['in','out','err']]
        for repeat in [1,100]:
            i.write_bytes(stream*repeat)
            for trial in range(8):
                for j in range(4):
                    k=(j+trial)%4;v=timed(commands[k],i,o,e)
                    assert o.read_bytes()==expected*repeat
                    record.append(dict(repeat=repeat,trial=trial,engine=labels[k],**v))
    summary=[]
    for repeat in [1,100]:
        for engine in labels:
            r=[x for x in record if x['repeat']==repeat and x['engine']==engine]
            summary.append(dict(repeat=repeat,engine=engine,p50_ms=statistics.median(x['ms'] for x in r),p95_ms=max(x['ms'] for x in r),median_rss_kib=statistics.median(x['rss_kib'] for x in r)))
    print(json.dumps(dict(scope='Two distinct saved RPC packet roots; 8 rotated fresh processes per engine/condition; 100 is repeated input not new observations. Includes launch, input/output, no pack/network, Python reference; RSS existing R4 C meter fork/wait4, Linux KiB; avoids Python launcher RSS floor. No SDK end-to-end speed claim.',platform=platform.platform(),python=sys.version.split()[0],node=subprocess.check_output([node,'-v'],text=True).strip(),sizes=sizes,summary=summary,raw=record),indent=2))
if __name__=='__main__':
    if '--decode' in sys.argv:decode()
    else:main()

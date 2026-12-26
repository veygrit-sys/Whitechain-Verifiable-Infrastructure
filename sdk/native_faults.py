"""Controlled negative frames directly to R4 engines. No network, no secrets."""
import json,os,resource,shutil,struct,subprocess
from bench import frames,source,env
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
stream,expected,_=frames(source())
n,m=struct.unpack('<II',stream[:8]);frame=stream[:40+n+m]
wrong=bytearray(frame);wrong[8]^=1
panel=bytearray(frame);panel[42]^=1
trailing=bytearray(frame);trailing[4:8]=struct.pack('<I',m+1);trailing+=b'\0'
inputs={'wrong_root':bytes(wrong),'wrong_panel':bytes(panel),'truncated':frame[:-1],'trailing':bytes(trailing)}
node=shutil.which('node');runner=env('WASM_RUNNER','../r4/wasm.mjs')
engines={'rust':[env('RUST_READER','../r4/target/release/reader')],'wasm':[node,runner,env('WASM','../r4/target/wasm32-unknown-unknown/release/wcstream.wasm')],'simd':[node,runner,env('SIMD','../r4/target-simd/wasm32-unknown-unknown/release/wcstream.wasm')]}
res=[]
for engine,cmd in engines.items():
    for case,inp in inputs.items():
        p=subprocess.run(cmd,input=inp,capture_output=True,timeout=10)
        res.append(dict(engine=engine,case=case,rejected=p.returncode!=0,exit=p.returncode,stdout_bytes=len(p.stdout)))
        assert p.returncode!=0 and not p.stdout
print(json.dumps(res,indent=2))

import sys,subprocess,statistics,json,time,resource,hashlib,pathlib
if len(sys.argv)==2:
 samples={'base':[],'constant':[]}
 for i in range(8):
  for name in (list(samples) if i%2==0 else list(samples)[::-1]):
   row=json.loads(subprocess.check_output([sys.executable,__file__,sys.argv[1],name]))
   samples[name].append(row)
 print(json.dumps(dict(samples=samples,median_ms_KiB={k:list(map(statistics.median,zip(*v))) for k,v in samples.items()})))
else:
 b=pathlib.Path(sys.argv[1]).read_bytes()
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()=='b28e0310840ffdfbaa4d28b703f58e7680ffce86'
 if sys.argv[2]=='constant':
  assert b.count(b"pointer==digest(rlp(b''))")==1
  b=b.replace(b"pointer==digest(rlp(b''))",b"pointer==EMPTY")+b"\nEMPTY=digest(rlp(b''))\n"
 m={};exec(compile(b,'pinned','exec'),m)
 t=time.perf_counter_ns()
 for _ in range(40):
  for f,r,p,expected in json.load(open('frames.json')):
   m['unrlp'].cache_clear()
   out=m['decode'](bytes.fromhex(f),bytes.fromhex(r),p,{})
   assert [x.hex() for x in out]==expected
 print(json.dumps([(time.perf_counter_ns()-t)/1e6,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss]))

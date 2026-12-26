import runpy,contextlib,io,tempfile,subprocess,json,struct,itertools
with contextlib.redirect_stdout(io.StringIO()):g=runpy.run_path('r4/build.py')
m=g['m'];views=g['views']
with tempfile.TemporaryFile() as src,tempfile.TemporaryFile() as ref,tempfile.TemporaryFile() as out:
 for a,b in itertools.combinations(views,2):
  for v,f in ((a,a.full),(b,m.packet(b,[a]))):
   p=m.canonical(v.panel);src.write(struct.pack('<II',len(p),len(f))+v.root+p+f)
   for item in v.answers:ref.write(struct.pack('<I',len(item))+item)
 print('pairs',len(views)*(len(views)-1)//2,'input',src.tell(),'output',ref.tell())
 for cmd in [['r4/target/release/reader'],['node','r4/wasm.mjs','w-simd128.wasm'],['node','r4/wasm.mjs','w+simd128.wasm']]:
  src.seek(0);ref.seek(0);out.seek(0);out.truncate()
  subprocess.run(cmd,stdin=src,stdout=out,check=True)
  out.seek(0);assert ref.read()==out.read()
  print(cmd[-1],'match')

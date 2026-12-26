from shuffle import *
def canonical(c,x,file):
 b=subprocess.check_output(c,input=x)
 with open(file,'w') as f:
  for line in b.splitlines():
   obj=json.loads(line)
   assert obj['status']=='root-verified'
   print(json.dumps(obj,sort_keys=True,separators=(',',':')),file=f)
with tempfile.TemporaryDirectory() as tmp:
 a,b=[Path(tmp)/s for s in ('a','b')]
 x=b''.join(shuffled())
 canonical(ref,x,a)
 checker=['lean','-DwarningAsError=true','--run','r7/Replay.lean',a,b]
 for c in [cmd+['1'],cmd+['8'],['r7/fast/target/release/native','8']]:
  print(*c,flush=True)
  canonical(c,x,b)
  subprocess.run(checker,check=True)
 lines=b.read_bytes().splitlines(keepends=True)
 assert lines[0]!=lines[1]
 b.write_bytes(b''.join([lines[1],lines[0],*lines[2:]]))
 result=subprocess.run(checker,capture_output=True)
 assert result.returncode and b'trace mismatch' in result.stderr
 print('permutation rejected')

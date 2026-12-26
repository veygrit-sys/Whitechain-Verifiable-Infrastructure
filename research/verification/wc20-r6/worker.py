"""One read-only pinned verifier per bounded batch, no networking."""
import sys,json,base64
sys.path.insert(0,'sdk')
import codec
if not __debug__:raise RuntimeError("assertions required")
m=codec.load(sys.argv[1])
batch=json.loads(sys.stdin.buffer.read(16*1024*1024+1))
codec.require(type(batch)==list and 0<len(batch)<=64,'batch')
def checked(x):
 r=codec.run(m,dict(op='pack',root=x['root'],panel=x['panel'],accounts=x['accounts']))
 result=codec.run(m,dict(op='decode',root=x['root'],panel=x['panel'],packet=r['packet']))
 codec.require(r==result,'decode mismatch')
 return dict(result,status='root-verified',engine='python')
print(json.dumps([checked(x) for x in batch],separators=(',',':')))

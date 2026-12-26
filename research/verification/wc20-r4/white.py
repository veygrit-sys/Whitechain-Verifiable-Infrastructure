# Run r3/check.py first, then this after the Ethereum test, in scratch.
import json,struct,pathlib
with open('stream.bin','wb') as out,open('answer.bin','wb') as ans:
 for i,(f,r,p,items) in enumerate(json.load(open('frames.json'))):
  if i not in (14,15):continue
  f=bytes.fromhex(f);p=json.dumps(p,separators=(',',':')).encode()
  out.write(struct.pack('<II',len(p),len(f))+bytes.fromhex(r)+p+f)
  for x in items:
   t=bytes.fromhex(x);ans.write(struct.pack('<I',len(t))+t)

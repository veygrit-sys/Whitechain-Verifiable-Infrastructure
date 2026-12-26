import sys,json,struct
sys.path.insert(0,'benchmarks/replay')
import proof as m
read=sys.stdin.buffer.read
cache={}
while h:=read(40):
 n,k=struct.unpack('<II',h[:8]);root=h[8:]
 panel=json.loads(read(n));frame=read(k)
 assert len(frame)==k
 original=m.walk
 def walk(*args):
  global nxt
  x=original(*args);nxt=x[0];return x
 m.walk=walk
 out=m.decode(frame,root,panel,cache)
 m.walk=original
 cache=nxt
 for v in out:sys.stdout.buffer.write(struct.pack('<I',len(v))+v)

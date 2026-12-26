# Active stream built by active.py. Stream with two pipes to avoid storing ~800 MB.
import subprocess,pathlib,threading,json
data=pathlib.Path('stream.bin').read_bytes();answer=pathlib.Path('answer.bin').read_bytes()
assert len(data)==32345
for cmd in ('r4/target/release/reader','fast/target/release/reader'):
 p=subprocess.Popen(['./meter',cmd],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 def send():
  for _ in range(25000):p.stdin.write(data)
  p.stdin.close()
 th=threading.Thread(target=send);th.start()
 for i in range(25000):assert p.stdout.read(len(answer))==answer
 assert not p.stdout.read(1);th.join();assert p.wait()==0
 print(cmd,1000000,'frames',25000*len(data),'B input',25000*len(answer),'B output ms KiB',p.stderr.read().decode().strip(),flush=True)

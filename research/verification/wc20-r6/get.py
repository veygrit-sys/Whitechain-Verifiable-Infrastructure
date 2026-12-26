from pathlib import Path
import subprocess,json,sys,time,threading,concurrent.futures as cf
from urllib.parse import urlencode
P=Path('/tmp/w6');old=Path('/tmp/w5')
E='https://explorer.whitechain.io/api/v2/'
L='https://eth.drpc.org'
R='https://rpc.whitechain.io'
lock=threading.Lock()
def get(name,url,body=None):
 f=P/name
 if f.exists():return json.loads(f.read_bytes())
 for trial in range(3):
  with lock:time.sleep(.7)
  arg=['curl','-sS','--max-time','55','--compressed','-w','%{response_code}',url]
  if body:arg+=['-H','Content-Type: application/json','-d','@-']
  o=subprocess.run(arg,input=json.dumps(body).encode(),capture_output=True).stdout
  if o[-3:]==b'200':
   try:d=json.loads(o[:-3])
   except ValueError:continue
   if isinstance(d,dict) and ('error' in d or 'message' in d):raise ValueError(str(d)[:150])
   f.write_bytes(o[:-3]);print(name,len(o),flush=True);return d
  print('failed',name,o[-3:],flush=True)
  if o[-3:] in [b'403',b'429']:raise RuntimeError(o[-3:])
  time.sleep(5)
 raise RuntimeError(name)
def rpc(name,methods,url=R):
 z=get(name,url,[dict(id=i,method=m,params=p,jsonrpc='2.0') for i,(m,p) in enumerate(methods)])
 assert isinstance(z,list) and sorted(x['id'] for x in z)==list(range(len(methods)))
 return [x.get('result',x.get('error')) for x in sorted(z,key=lambda x:x['id'])]
def blocks(i):
 h=56230169-50*i
 x=get('b'+str(i),E+'blocks?block_number='+str(h))
 assert len(x['items'])==50 and x['items'][0]['height']==h-1
def run(fn,ids,n=4):
 with cf.ThreadPoolExecutor(n) as pool:
  for i in range(0,len(ids),n):list(pool.map(fn,ids[i:i+n]))
if __name__=='__main__':
 if sys.argv[1]=='b':run(blocks,list(range(20,200)),5)
 if sys.argv[1]=='t':
  x=json.load(open(old/'activity'))
  for i in range(1,24):
   q=x.get('next_page_params')
   if not q:break
   x=get('t'+str(i),E+'addresses/0x0000000000000000000000000000000000001001/transactions?'+urlencode(q))

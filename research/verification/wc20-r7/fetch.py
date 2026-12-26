from pathlib import Path
import sys,json,time,subprocess
sys.path.insert(0,'r6')
from data import load
for start in range(0,100,5):
 p=Path('/tmp/l7/game'+str(start))
 if p.exists():continue
 req=[]
 for _,rec,*_ in load('outputs')[start:start+5]:
  address='0x'+rec[-40:]
  for method,args in [('eth_getProof',[address,[]]),('eth_getCode',[address])]:
   req.append(dict(id=len(req),jsonrpc='2.0',method=method,params=args+['0x1978c32']))
 time.sleep(1)
 data=subprocess.check_output(['curl','-fsS','--max-time','45','https://eth-mainnet.public.blastapi.io','-H','Content-Type: application/json','-d','@-'],input=json.dumps(req).encode())
 z=json.loads(data)
 if not isinstance(z,list) or len(z)!=10 or not all('result' in x for x in z):print(str(z)[:180]);break
 p.write_bytes(data);print(start,len(data),flush=True)

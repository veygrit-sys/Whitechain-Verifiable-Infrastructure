import subprocess,json,pathlib,time,sys
from urllib.parse import urlencode
P=pathlib.Path(sys.argv[1]); P.mkdir(exist_ok=True)
def get(name,url,data=None):
 f=P/name
 if f.exists():return json.loads(f.read_bytes())
 time.sleep(1)
 args=['curl','-fsS','-m','35',url]
 if data:args+=['-H','Content-Type: application/json','-d',json.dumps(data)]
 raw=subprocess.check_output(args)
 obj=json.loads(raw)
 f.write_bytes(raw)
 return obj
def rpc(name,methods):
 return get(name,'https://rpc.whitechain.io',[dict(id=i,jsonrpc='2.0',method=m,params=p) for i,(m,p) in enumerate(methods)])
addr='0x420000000000000000000000000000000000000f'
if sys.argv[2]=='blocks':
 q={}
 for i in range(20):
  d=get('b'+str(i),'https://explorer.whitechain.io/api/v2/blocks'+('?' + urlencode(q) if q else ''))
  q=d['next_page_params'];print(i,q,flush=True)
if sys.argv[2]=='sample':
 z=rpc('sample',[('eth_getBlockByNumber',['latest',False]),('eth_getProof',[addr,['0x0'],'latest']),('eth_getProof',[addr,['0x0'],hex(56230168)]),('eth_getBlockByNumber',[hex(56230168),False])])
 print([(i['id'],i.get('error'),str(i.get('result'))[:100]) for i in z])
end=56230168
if sys.argv[2]=='proofs':
 for i in range(10):
  methods=[]
  for j in range(10):
   tag=hex(end-10*i-j)
   methods.extend([('eth_getBlockByNumber',[tag,False]),('eth_getProof',[addr,['0x0'],tag]),('eth_getProof',[addr[:-2]+'11',[],tag])])
  z=rpc('p'+str(i),methods)
  print(i,len(z),[x['error'] for x in z if 'error' in x][:2],flush=True)
  if not any('accountProof' in x.get('result',{}) for x in z):break
if sys.argv[2]=='tx':
 tx=get('tx','https://explorer.whitechain.io/api/v2/transactions')
 print(len(tx['items']),list(tx['items'][0]),flush=True)
 tx=[a for a in tx['items'] if a.get('block_number') and int(a.get('gas_price') or 0)>0][:20]
 if tx:rpc('fees',[('eth_getTransactionReceipt',[x['hash']]) for x in tx])
if sys.argv[2]=='activity':
 d=get('activity','https://explorer.whitechain.io/api/v2/addresses/0x0000000000000000000000000000000000001001/transactions')
 tx=[a for a in d['items'] if a.get('block_number') and int(a.get('gas_price') or 0)>0][:20]
 print('active',len(tx),flush=True)
 if tx:rpc('paid',[('eth_getTransactionReceipt',[x['hash']]) for x in tx])
if sys.argv[2]=='anchor':
 a=json.load(open(sys.argv[3]))['anchor']
 def l1(name,methods):
  d=get(name,'https://ethereum-rpc.publicnode.com',[dict(id=i,jsonrpc='2.0',method=m,params=p) for i,(m,p) in enumerate(methods)])
  return [x['result'] for x in sorted(d,key=lambda x:x['id'])]
 h=l1('l1',[('eth_chainId',[]),('eth_getBlockByNumber',['finalized',False])])
 assert h[0]=='0x1'
 tag=h[1]['number']
 t=a['game_record']['params'][0]
 rows=l1('records',[('eth_call',[dict(to=t['to'],data=t['data'][:10]+format(i,'064x')),tag]) for i in range(101,111)])
 queries=[]
 for rec in rows:
  assert len(rec)==194 and int(rec[2:66],16)==5
  game='0x'+rec[-40:]
  for k in ['sequence','claim','local_claim','status','registry_result']:
   t=a[k]['params'][0]
   queries.append(('eth_call',[{f:v.replace(a['game'][2:],game[2:]) for f,v in t.items()},tag]))
 vals=sum([l1('details'+str(i),queries[i:i+10]) for i in range(0,50,10)],[])
 base=a['block']['result']
 print([int(x,16) for x in vals[::5]],flush=True)
 step=int(json.load(open(P/'p0'))[0]['result']['timestamp'],16)-int(json.load(open(P/'p0'))[3]['result']['timestamp'],16)
 rpc('anc',[('eth_getBlockByNumber',[hex(int(base['number'],16)+(int(x,16)-int(base['timestamp'],16))//step),False]) for x in vals[::5]])
if sys.argv[2]=='changed':
 ns=sorted({int(a['result']['blockNumber'],16)+j for a in json.loads((P/'paid').read_text()) for j in [-1,0]},reverse=True)
 for i in range(0,len(ns),10):
  ms=[]
  for n in ns[i:i+10]:
   ms.extend([('eth_getBlockByNumber',[hex(n),False]),('eth_getProof',[addr,['0x0'],hex(n)]),('eth_getProof',[addr[:-2]+'11',[],hex(n)])])
  z=rpc('a'+str(i),ms)
  print(i,[x.get('error') for x in z if 'error' in x][:2],flush=True)
  if not any('accountProof' in (x.get('result') or {}) for x in z):break

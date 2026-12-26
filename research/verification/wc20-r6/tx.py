from get import *
def pick():
 seen=set();rows=[]
 for name in ['activity']+['t'+str(i) for i in range(1,11)]+['x2000_0','x2000_1','x2002_0','x2002_1','x2002_2']+sorted(x.name for x in P.glob('pub0x*')):
  z=json.load(open((old if name=='activity' else P)/name))
  for a in z['items']:
   if int(a.get('gas_price') or 0)<=0 or not a.get('block_number') or a['hash'] in seen:continue
   seen.add(a['hash']);rows.append(a)
 return rows
def loadreceipts(tx):
 def job(i):
  name=('f'+str(i//50) if i<500 else 'tx'+str(i))
  if i>=500: assert len(tx[i:i+50])==50
  r=rpc(name,[('eth_getTransactionReceipt',[x['hash']]) for x in tx[i:i+50]])
  assert all(a and a.get('transactionHash')==t['hash'] for a,t in zip(r,tx[i:i+50],strict=True))
 run(job,list(range(0,len(tx),50)),2)
if __name__=='__main__':
 tx=pick()
 print('available',len(tx),flush=True)
 if len(tx)>=1000:
  rows=tx[:1000]
  (P/'selected').write_text(json.dumps(rows))
  loadreceipts(rows)

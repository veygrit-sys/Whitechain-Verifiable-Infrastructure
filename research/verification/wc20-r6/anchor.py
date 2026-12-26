from get import *
a=json.load(open('bnb-integration/whitechain-cronos/whitechain-live/receipts/mainnet-super.json'))['anchor']
tag=json.load(open(old/'l1'))[1]['result']['number']
t=a['game_record']['params'][0]
def records(i):
 rows=rpc('rec'+str(i),[('eth_call',[dict(to=t['to'],data=t['data'][:10]+format(j,'064x')),tag]) for j in range(i,i+3)],L)
 assert all(type(r)==str and len(r)==194 for r in rows),str(rows)[:140]
 for k,r in enumerate(rows):
  if int(r[2:66],16)!=5:print('other',i+k,int(r[2:66],16),flush=True)
 return rows
def batch(i):
 rec=records(i-(i-11)%3)[(i-11)%3]
 game='0x'+rec[-40:]
 queries=[]
 for k in ['sequence','claim','local_claim']:
  template=a[k]['params'][0]
  queries.append(('eth_call',[{f:v.replace(a['game'][2:],game[2:]) for f,v in template.items()},tag]))
 vals=rpc('detail'+str(i),queries,L)
 assert all(type(x)==str and len(x)==66 for x in vals),str(vals)[:180]
 return int(vals[0],16)
if __name__=='__main__':
 run(records,list(range(11,101,3)),4)
 for j in range(11,101,15):
  ids=list(range(j,j+15))
  run(batch,ids,4)
  base=a['block']['result']
  rpc('ha'+str(j),[('eth_getBlockByNumber',[hex(int(base['number'],16)+batch(i)-int(base['timestamp'],16)),False]) for i in ids])

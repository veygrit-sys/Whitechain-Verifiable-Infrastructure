import sys,json,base64,gzip,hashlib
from pathlib import Path
p=Path(sys.argv[1])
def get(n):return json.loads((p/n).read_bytes())
def rpc(n):
 z=sorted(get(n),key=lambda r:r['id'])
 assert all(x['id']==i and x['jsonrpc']=='2.0' for i,x in enumerate(z))
 return [x['result'] for x in z]
def save(n,z):
 b=json.dumps(z,separators=(',',':'),sort_keys=True).encode()
 raw=base64.b64encode(gzip.compress(b,mtime=0))
 print(n,len(z),len(raw),hashlib.sha256(b).hexdigest())
 Path('r5/'+n+'.b64').write_bytes(raw+b'\n')
proofs=[]
for i in range(10):
 rows=rpc('p'+str(i))
 for j in range(0,len(rows),3):
  h,a,b=rows[j:j+3]; h.pop('transactions');proofs.append(dict(header=h,accounts=[a,b]))
save('proofs',proofs[::-1])
tx=[a for a in get('activity')['items'] if a.get('block_number') and int(a.get('gas_price') or 0)>0][:20]
fees=[]
for a,r in zip(tx,rpc('paid'),strict=True):
 assert a['hash']==r['transactionHash'] and a['block_number']==int(r['blockNumber'],16) and r['to'].lower()=='0x'+'0'*36+'1001'
 fees.append([a['block_number'],int(r['transactionIndex'],16),int(r['gasUsed'],16),int(r['effectiveGasPrice'],16),int(r['l1Fee'],16),int(a['fee']['value'])])
save('fees',fees)
if (p/'b19').exists():
 rows=[x for i in range(20) for x in get('b'+str(i))['items']]
 save('blocks',[[x[k] for k in ['height','hash','parent_hash','timestamp','transactions_count','gas_used','base_fee_per_gas']] for x in rows[::-1]])
if (p/'anc').exists():
 vals=sum([rpc('details'+str(i)) for i in range(0,50,10)],[])
 save('anchors',dict(l1=rpc('l1')[1],records=rpc('records'),values=vals,blocks=rpc('anc')))
active=[]
for i in range(0,40,10):
 rows=rpc('a'+str(i))
 for j in range(0,len(rows),3):
  h,a,b=rows[j:j+3];h.pop('transactions')
  active.append(dict(header=h,accounts=[a,b]))
save('active',active[::-1])

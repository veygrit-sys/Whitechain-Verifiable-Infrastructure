from data import *
def anchors():
 oldset=read('anchors')
 h=oldset['l1'];header(h)
 assert int(h['number'],16)==26711526
 results=[]
 for i in range(11,111):
  if i<=100:
   r=ordered(P/('rec'+str(i-(i-11)%3)))[(i-11)%3]
   ts,claim,local=ordered(P/('detail'+str(i)))
   b=ordered(P/('ha'+str(i-(i-11)%15)))[(i-11)%15]
  else:
   j=i-101;r=oldset['records'][j];ts,claim,local=oldset['values'][j*5:j*5+3];b=oldset['blocks'][j]
  b.pop('transactions',None);header(b)
  assert int(ts,16)==int(b['timestamp'],16) and int(r[2:66],16)==5
  out=m.digest(bytes(32)+m.binary(b['stateRoot'],32)+m.binary(b['withdrawalsRoot'],32)+m.binary(b['hash'],32))
  assert out==m.binary(local,32) and m.digest(bytes([1])+int(ts,16).to_bytes(8,'big')+(1875).to_bytes(32,'big')+out)==m.binary(claim,32)
  results.append([i,r,ts,claim,local,b])
 print('unique claims, heights, range',len(set(x[3] for x in results)),len(set(x[-1]['number'] for x in results)),int(results[0][-1]['number'],16),int(results[-1][-1]['number'],16))
 save('outputs',results)
def blocks():
 d=read('blocks')
 bx=[[x[k] for k in ['height','hash','parent_hash','timestamp','transactions_count','gas_used','base_fee_per_gas']] for i in reversed(range(20,200)) for x in reversed(json.load(open(P/('b'+str(i))))['items'])]+d
 assert len(bx)==len(set(a[1] for a in bx))==10000
 assert all(a[0]+1==b[0] and a[1]==b[2] and a[3]<b[3] for a,b in zip(bx,bx[1:]))
 data=load('roots')+read('proofs')
 for row in data:
  h=row['header'];b=bx[int(h['number'],16)-bx[0][0]]
  assert b[1]==h['hash'] and int(h['gasUsed'],16)==int(b[5]) and int(h['baseFeePerGas'],16)==int(b[6])
 print('height UTC',bx[0][0],bx[-1][0],bx[0][3],bx[-1][3],'tx count',sum(a[4] for a in bx),'over one',sum(a[4]>1 for a in bx),'floor breaks',sum(int(a[6])<5000000000 for a in bx))
 save('series',bx)
if __name__=='__main__':{'blocks':blocks,'anchors':anchors}[sys.argv[1]]()

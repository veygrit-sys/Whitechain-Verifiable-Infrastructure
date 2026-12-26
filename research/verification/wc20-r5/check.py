from verify import *
d=read('anchors');header(d['l1']);print('L1',int(d['l1']['number'],16))
assert len(d['blocks'])==len(d['records'])==10 and len(d['values'])==50
for i,h in enumerate(d['blocks']):
 header(h)
 ts,c,local,s,r=d['values'][5*i:5*i+5]
 ts=int(ts,16);assert ts==int(h['timestamp'],16)
 root=m.digest(bytes(32)+m.binary(h['stateRoot'],32)+m.binary(h['withdrawalsRoot'],32)+m.binary(h['hash'],32))
 assert root==m.binary(local,32) and m.digest(b'\1'+ts.to_bytes(8,'big')+(1875).to_bytes(32,'big')+root)==m.binary(c,32)
 print('game',101+i,int(h['number'],16),int(s,16),int(r,16))
fees=read('fees')
assert len(set((n,i) for n,i,*_ in fees))==len(fees)==20
assert all(g*p+l==t for n,i,g,p,l,t in fees)
print('fees wei',sum(r[-1] for r in fees),'L1',sum(r[-2] for r in fees))
blocks=read('blocks');assert len(blocks)==1000
for a,b in zip(blocks,blocks[1:]):
 assert a[0]+1==b[0] and a[1]==b[2] and a[3]<b[3]
for row,b in zip(read('proofs'),blocks[-100:],strict=True):
 h=row['header'];assert h['hash']==b[1] and int(h['gasUsed'],16)==int(b[5]) and int(h['baseFeePerGas'],16)==int(b[6])
print(blocks[0][0],blocks[-1][0],blocks[0][3],blocks[-1][3],sum(b[4] for b in blocks),sum(b[4]>1 for b in blocks))

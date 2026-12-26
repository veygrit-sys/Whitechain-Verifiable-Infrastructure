from data import *
from selection import select
a=select()
assert len(a)==len(set(x['hash'] for x in a))==1000
fees=[]
for i in range(0,1000,50):
 p=P/('f'+str(i//50) if i<500 else 'tx'+str(i))
 for r,x in zip(ordered(p),a[i:i+50],strict=True):
  assert r['transactionHash']==x['hash'] and int(r['blockNumber'],16)==x['block_number']
  row=[int(r[k],16) for k in ['blockNumber','transactionIndex','gasUsed','effectiveGasPrice','l1Fee']]+[int(x['fee']['value'])]
  n,j,g,price,l1,total=row
  assert price>0 and g*price+l1==total
  fees.append(row)
assert len(set(tuple(x[:2]) for x in fees))==1000
print('paid',len(fees),'unique heights',len(set(x[0] for x in fees)),'R5 overlap',len(set(map(tuple,fees))&set(map(tuple,read('fees')))),'total wei',sum(x[5] for x in fees),'L1 wei',sum(x[4] for x in fees))
save('charges',fees)

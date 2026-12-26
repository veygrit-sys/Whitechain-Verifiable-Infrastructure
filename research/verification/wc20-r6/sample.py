from get import *
A='0x42000000000000000000000000000000000000'
panel=[(A+'0f',list(range(8))),('0x'+'0'*36+'2000',list(range(8))),('0x'+'0'*36+'1001',list(range(4))),(A+'11',[])]
def proofs(i):
 ms=[]
 for j in range(10):
  h=hex(56230068-(i*10+j)*21)
  ms.append(('eth_getBlockByNumber',[h,False]))
  ms.extend(('eth_getProof',[a,[hex(s) for s in slots],h]) for a,slots in panel)
 z=rpc('p'+str(i),ms)
 assert all('accountProof' in x or 'stateRoot' in x for x in z),str([x for x in z if 'code' in x])[:120]
if __name__=='__main__':
 if sys.argv[1]=='p':
  proofs(0);run(proofs,list(range(1,45)),3)

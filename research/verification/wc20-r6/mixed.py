from data import *
from get import run,rpc
addresses=['0x'+'0'*36+'2002','0x'+'0'*36+'2000','0x'+'0'*36+'1001','0x4200000000000000000000000000000000000011','0xf97b9bf62916f1eb42dd906a7254603e7b9fc4a7','0xb044a2a1e3c3deb17e3602bf088811d9bdc762ea']
def job(i):
 ns=sorted(set(v[0] for v in load('charges')),reverse=True)[:50]
 methods=[]
 for n in ns[i:i+5]:
  methods.append(('eth_getBlockByNumber',[hex(n),False]))
  methods.extend(('eth_getProof',[a,[],hex(n)]) for a in addresses)
 z=rpc('newmix'+str(i),methods)
 assert all(x and ('accountProof' in x or 'stateRoot' in x) for x in z)
if __name__=='__main__':
 job(0);run(job,list(range(5,50,5)),3)

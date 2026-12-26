from shuffle import *
import select
rows=shuffled()
a=next(x for x in rows if len(json.loads(x)['accounts'])==4 and json.loads(x)['accounts'][0]['storageProof'])
bad=[b'!\n']
for action in [
 lambda r:r.update(chain=1),lambda r:r.update(afterChain=1),
 lambda r:r['after'].update(number='0x0'),
 lambda r:[r[k].update(stateRoot='0x'+'00'*32) for k in ['header','after']],
 lambda r:r['accounts'].reverse(),lambda r:r['accounts'][0].update(balance='0xff01',nonce='0xfeed'),
 lambda r:r['accounts'][0]['accountProof'].pop(),
 lambda r:r['panel'][0][1].append(r['panel'][0][1][0]),
 lambda r:r['accounts'][0]['storageProof'][0].update(value='0xabc987'),
 lambda r:r['panel'][0][1].__setitem__(0,9223372036854775807),
 lambda r:r.update(tag='0x00')]:
 r=json.loads(a);action(r);bad.append(dump(r))
oracle=subprocess.check_output(ref,input=b''.join(rows)).splitlines()
assert len(oracle)==len(rows)
for n in ('1','8'):
 with subprocess.Popen(cmd+[n],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
  for i,(request,expected) in enumerate(zip(rows,oracle)):
   p.stdin.write(bad[i%len(bad)]+request);p.stdin.flush()
   assert select.select([p.stdout],[],[],5)[0]
   assert json.loads(p.stdout.readline())=={'error':'invalid'}
   assert json.loads(p.stdout.readline())==json.loads(expected)
  p.stdin.close();assert not p.stdout.read() and p.wait()==0
 print(n,'workers',len(rows),'distinct ordered successes',len(rows),'rejections',len(bad),'fault classes')
for b in (a[:-1],b' '*2097152+b'\n'+a):
 assert subprocess.check_output(cmd+['8'],input=b)==b'{"error":"framing"}\n'
print('2 terminal framing errors rejected')

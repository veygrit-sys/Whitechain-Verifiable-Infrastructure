from verify import *
vs=[]
for row in read('active'):
 h=row['header'];header(h)
 v=m.View(row,range(2));assert m.verify_each(v.root,row['accounts'])==3
 assert v.panel==[('0x420000000000000000000000000000000000000f',[0]),('0x4200000000000000000000000000000000000011',[])]
 assert codec.checked_accounts(m,v.root,v.panel,row['accounts']).answers==v.answers
 vs.append(v)
assert len(set(v.root for v in vs))==40
assert [x.height for x in vs[1::2]]==sorted(r[0] for r in read('fees'))
print('active roots',len(vs),'distinct answers',len(set(tuple(v.answers) for v in vs)))
with open('/tmp/pairs5','wb') as out,open('/tmp/ans5','wb') as ans:
 for pairs in [list(zip(vs[::2],vs[1::2])),list(itertools.combinations(vs,2))]:
  changed=full=delta=0
  for a,b in pairs:
   f=m.packet(b,[a]);assert m.decode(f,b.root,b.panel,a.cache)==b.answers
   if len(pairs)==20:assert a.height+1==b.height
   else:wire(out,ans,a,a.full);wire(out,ans,b,f)
   changed+=a.answers!=b.answers;full+=len(b.full);delta+=len(f)
  print('pairs changed full delta reduction',len(pairs),changed,full,delta,1-delta/full)
with open('stream.bin','wb') as out,open('answer.bin','wb') as ans:
 for i,v in enumerate(vs):wire(out,ans,v,m.packet(v,vs[i-1:i] if i else []))

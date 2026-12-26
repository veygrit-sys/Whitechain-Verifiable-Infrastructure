import json,hashlib,itertools,statistics,sys,time,pathlib,platform
from sdk import *
P=pathlib.Path
v=[]
for a,b,c in itertools.product([False,True],repeat=3):
 for i,j,k in itertools.product(range(8),repeat=3):
    s=soul(a,b,c)
    v.append(' '.join(map(str,[s,afford(i,j,k,2,1),behind(i,j),*reconcile(i,[j,k]),ship(s,b,a,i,j,k,4)])).lower())
vec=P(sys.argv[1]).read_bytes()
assert vec.decode().splitlines()==v and len(v)==4096
for func,args in [(soul,(1,True,False)),(ship,(True,True,True,-1,0,1,2)),(behind,(1,-1)),(afford,(1,0,1,1,-1)),(reconcile,(1,[True])),(lookup,([(1,1),(1,2)],[1]))]:
 try: func(*args)
 except ValueError: continue
 raise AssertionError(func)
assert afford(2**256-1,2**256-2,1,1,0) and not afford(2**256-1,2**256-2,1,1,1)
assert not ship(True,True,True,1,1,2,2)
assert not ship(True,True,True,2,1,1,2)
r=json.load(open(sys.argv[2]))
base=P(sys.argv[3])
out=dict(python=platform.python_version(),vector_count=len(v),vector_sha256=hashlib.sha256(vec).hexdigest(),networks={})
for a,p in zip(r['anchors'],r['proof_results']):
 d=json.load(open(base/p['fixture']))
 assert a['fixture'].split('-')[0]==d['network']
 obs=int(p['observed_block'],16); anchor=int(a['L2_block'],16)
 src=d.get('l2',d.get('latest'))
 h=d.get('matched_header') or next(x['result'] for x in src if x['method']=='eth_getBlockByNumber')
 assert h['stateRoot']==p['state_root'] and h['number']==p['observed_block']
 rows=[((d['network'],obs,h['stateRoot'],x['result']['address']),int(x['result']['balance'],16)) for x in src if x['method']=='eth_getProof']
 keys=[k for k,_ in rows]
 for perm in itertools.permutations(keys):
    q=list(perm)+keys+[('missing',)]
    assert lookup(rows,q)==lookup(rows,q,False)
 o=out['networks'][d['network']]=dict(accounts=len(keys),base_fee=int(h['baseFeePerGas'],16),gap=obs-anchor,behind=behind(obs,anchor),runs={})
 for repeats in (1,100):
    q=keys*repeats
    raw=[[],[]]
    for t in range(15):
     for idx in [t%2,1-t%2]:
        start=time.perf_counter_ns()
        for _ in range(200): result=lookup(rows,q,bool(idx))
        raw[idx].append((time.perf_counter_ns()-start)/200)
        assert result==[v for k,v in rows]*repeats
    m,n=map(statistics.median,raw)
    o['runs'][repeats]=dict(scan_ns=m,index_ns=n,speed=m/n,raw_ns=raw)
print(json.dumps(out,indent=2))

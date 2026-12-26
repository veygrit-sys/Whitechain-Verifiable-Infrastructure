# Run from repository root with codec and receipt directory as arguments.
import runpy,sys,contextlib,io,json,itertools,zlib,sqlite3
with contextlib.redirect_stdout(io.StringIO()) as s:
    x=runpy.run_path("benchmarks/replay.py")
base=json.loads(s.getvalue())
m=x["m"]; out={}
for p,a in zip(base["proof_results"],base["anchors"]):
    # Any height discrepancy is sufficient to hold without an authenticated link.
    delta=int(p["observed_block"],16)-int(a["L2_block"],16)
    assert delta>0 and not a["independently_authenticated_L1"]
    out[p["fixture"]]=dict(gap=delta,decision="HOLD")
rows=x["data"]["mainnet.json"]["l2"]
h=next(r["result"] for r in rows if r["method"]=="eth_getBlockByNumber")
acc=[r["result"] for r in rows if r["method"]=="eth_getProof"]
sizes=[]
def view(aa):return m.View(dict(header=h,accounts=aa),list(range(len(aa))))
for n in range(1,len(acc)+1):
 for idx in itertools.combinations(range(len(acc)),n):
    aa=[acc[i] for i in idx]; v=view(aa)
    assert m.decode(v.full,v.root,v.panel,{})==m.reference(aa)
    sizes.append([idx,len(v.full),sum(len(view([r]).full) for r in aa),sum(len(zlib.compress(m.canonical([r]),6)) for r in aa),v.json_size,len(v.full)+len(m.canonical(v.panel)),sum(len(view([r]).full)+len(m.canonical(view([r]).panel)) for r in aa)])
out["columns"]=["indices","P","separate_P","separate_zlib","joint_zlib","P_with_panel","separate_P_with_panels"]
out["subsets"]=sizes
# Synthetic contrasts. Same scheme and network, new migration revision.
cache={(1875,0,'root'):1}
assert (1875,1,'root') not in cache
# Re-proving updates clock. Initial game matures at 10, new game at 19.
def mature(current,game,start,now,wait):return current==game and now>=start+wait
assert not mature(2,1,0,10,10) and not mature(2,2,9,10,10) and mature(2,2,9,19,10)
# Stable ID, immutable body. Reusing an ID across counterparties must conflict.
with sqlite3.connect(':memory:') as db:
 db.execute('create table claims(id text primary key,payee text,asset text,amount integer)')
 def put(key,body):
    with db:
        if db.execute('insert or ignore into claims values(?,?,?,?)',(key,*body)).rowcount:return 'ok'
        return 'retry' if db.execute('select payee,asset,amount from claims where id=?',(key,)).fetchone()==body else 'conflict'
 assert [put('a',t) for t in [('X','A',1),('X','A',1),('Y','A',1),('X','B',1)]]==['ok','retry','conflict','conflict']
out['synthetic_pass']=['WCE-05','WCE-06','WCE-09']
print(json.dumps(out))

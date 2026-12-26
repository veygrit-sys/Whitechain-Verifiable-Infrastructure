import sys,io,contextlib,json,runpy,itertools,zlib,hashlib,pathlib,sqlite3,tempfile,subprocess,os
with contextlib.redirect_stdout(io.StringIO()) as buf:x=runpy.run_path("benchmarks/replay.py")
m=x['m']; data=x['data']; report={}; frames=[]; totals=[]
for a,p in zip(json.loads(buf.getvalue())['anchors'],json.loads(buf.getvalue())['proof_results']):
 g=data[a['fixture']]['anchor']; rec=bytes.fromhex(g['game_record']['result'][2:])
 assert len(rec)==96 and rec[64:]==int(g['game'],16).to_bytes(32,'big')
 assert all(g[k]['params'][0]['to'].lower()==g['game'].lower() for k in ('claim','sequence','status','local_claim'))
 assert int(g['sequence']['result'],16)==int(g['block']['result']['timestamp'],16)
 gap=int(p['observed_block'],16)-int(a['L2_block'],16)
 assert gap>0
 report[a['fixture']]=dict(status_raw=int(g['status']['result'],16),gap=gap,game=g['game'],withdrawal="HOLD: no withdrawal proof or independent finality")
 d=data[p['fixture']]; rows=d.get('l2',d.get('latest')); h=d.get('matched_header') or next(r['result'] for r in rows if r['method']=='eth_getBlockByNumber')
 acc=[r['result'] for r in rows if r['method']=='eth_getProof']
 views=[]
 for i in range(1,2**len(acc)):
  ids=[j for j in range(len(acc)) if i>>j&1]; v=m.View(dict(header=h,accounts=acc),ids)
  views.append(v); frames.append([v.full.hex(),v.root.hex(),v.panel,[b.hex() for b in v.answers]])
 for src,dst in itertools.permutations(views,2):
  frame=m.packet(dst,[src])
  assert m.decode(frame,dst.root,dst.panel,src.cache)==dst.answers
  totals.append((len(dst.full),len(frame)))
  if len(frame)<len(dst.full):
   try:m.decode(frame,dst.root,dst.panel,{})
   except (ValueError,KeyError,IndexError):pass
   else:raise AssertionError('missing cache accepted')
report['panel_switches']=dict(n=len(totals),full=sum(x for x,y in totals),delta=sum(y for x,y in totals),improved=sum(y<x for x,y in totals))
pathlib.Path('frames.json').write_text(json.dumps(frames))
sys.path.insert(0,'benchmarks')
from restart import db,pay,snapshot
lines=[]; expected=[]
with tempfile.TemporaryDirectory() as td:
 for n,cuts in enumerate(itertools.product(['record','debit','commit'],repeat=2)):
  f=td+'/'+str(n); c=db(f);c.executescript('PRAGMA journal_mode=WAL; CREATE TABLE paid(id INTEGER PRIMARY KEY,amount INTEGER); CREATE TABLE wallet(balance INTEGER); INSERT INTO wallet VALUES(10);')
  lines.append('reset')
  for key,cut in enumerate(cuts):
   c.execute('BEGIN IMMEDIATE'); b=db(f);b.execute('pragma busy_timeout=0')
   try:pay(b,key,4)
   except sqlite3.OperationalError as e:assert e.sqlite_errorcode==sqlite3.SQLITE_BUSY
   else:raise AssertionError()
   cash,table=snapshot(c);lines.append(f"{key} 4 busy");expected.append(f"busy {cash} {table.get(0,0)} {table.get(1,0)}")
   b.close();c.rollback();c.close()
   assert subprocess.run([sys.executable,'-c','from restart import *;pay(db(sys.argv[1]),int(sys.argv[2]),4,sys.argv[3])',f,str(key),cut],cwd='benchmarks').returncode==73
   c=db(f)
   for amount,mode in [(4,cut),(4,'normal'),(5,'normal')]:
    label='lost' if mode!= 'normal' else pay(c,key,amount)
    cash,table=snapshot(c);lines.append(f'{key} {amount} {mode}')
    expected.append(f'{label} {cash} {table.get(0,0)} {table.get(1,0)}')
  c.close()
 inp=td+'/trace';pathlib.Path(inp).write_text('\n'.join(lines)+'\n')
 actual=subprocess.check_output(['lean','--run','../r3/Busy.lean',inp],cwd='formal',env=dict(os.environ,LEAN_PATH='.:../r3'),text=True).splitlines()
 assert actual==expected,(actual[:6],expected[:6])
report['nine_schedules']=dict(busy=18,crashes=18,sqlite_lean_matches=len(actual))
print(json.dumps(report,indent=2))

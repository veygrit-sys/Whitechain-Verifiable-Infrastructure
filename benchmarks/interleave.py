"""Linux local WAL test. Order recorded inside the write lock."""
import os, tempfile, subprocess, pathlib, signal, json, time
from collections import Counter
from restart import db,pay,snapshot
from multiprocessing import get_context
F=pathlib.Path(__file__).resolve().parents[1]/'formal'
class Observe:
    def __init__(self,c,path,row,held):
        self.c,self.path,self.row,self.held=c,path,row,held
    def __getattr__(self,name): return getattr(self.c,name)
    def execute(self,q,*args):
        cur=self.c.execute(q,*args)
        if q=='BEGIN IMMEDIATE':
            with open(self.path+'.order','a') as f: print(*self.row,file=f)
        if (self.row[-1]=='record' and q.startswith('INSERT')) or (self.row[-1] in ('debit','commit') and q.startswith('UPDATE')):
            self.held.set()
            self.resume.wait(30) if self.row[-1]=="commit" else time.sleep(60)
        return cur
    def commit(self):
        self.c.commit()
        if self.row[-1]=='commit':
            self.held.set()
            signal.pause()
def writer(path,i,v,cut,held,ready,out):
    c=db(path)
    if i:
        c.execute('PRAGMA busy_timeout=0')
        try: c.execute('BEGIN IMMEDIATE')
        except Exception as ex:
            if getattr(ex,'sqlite_errorcode',None)!=5: raise
        else: raise RuntimeError('expected contention')
        c.execute('PRAGMA busy_timeout=15000')
        ready.set()
    obs=Observe(c,path,(i,0,v,cut),held)
    obs.resume=ready
    r=pay(obs,'0',v)
    out.put((i,r))
    c.close()
def test():
    ctx=get_context('spawn')
    lines=[];expected=[];counts=Counter()
    for n in (2,4,8,16):
      for cut in ('record','debit','commit'):
        with tempfile.TemporaryDirectory() as folder:
            path=folder+'/db'
            c=db(path)
            assert c.execute('PRAGMA journal_mode=WAL').fetchone()==('wal',)
            c.executescript('CREATE TABLE paid(id TEXT PRIMARY KEY,amount INTEGER CHECK(amount>0)); CREATE TABLE wallet(balance INTEGER CHECK(balance>=0)); INSERT INTO wallet VALUES(10);')
            c.close()
            held=ctx.Event(); out=ctx.Queue(); ready=[ctx.Event() for _ in range(n)]
            ps=[ctx.Process(target=writer,args=(path,i,4+i%2,cut if i==0 else 'normal',held,ready[i],out)) for i in range(n)]
            try:
                ps[0].start();assert held.wait(15)
                for p in ps[1:]:p.start()
                assert all(r.wait(15) for r in ready[1:])
                if cut=='commit':
                    held.clear();ready[0].set()
                    assert held.wait(15)
                ps[0].kill()
                for p in ps:p.join(20)
                assert [p.exitcode for p in ps]==[-9]+[0]*(n-1)
                resp=dict(out.get(timeout=5) for _ in ps[1:]);resp[0]='lost'
            finally:
                for p in ps:
                    if p.is_alive():p.kill();p.join()
            c=db(path)
            assert c.execute('PRAGMA integrity_check').fetchone()==('ok',)
            rows=[l.split() for l in pathlib.Path(path+'.order').read_text().splitlines()]
            assert sorted(int(r[0]) for r in rows)==list(range(n))
            lines.append('reset')
            for i,k,v,mode in rows:
                lines.append(f'{k} {v} {mode}')
                expected.append((resp[int(i)],None))
            expected[-1]=(expected[-1][0],snapshot(c))
            for k,v in [('0',4),('1',7),('1',5)]:
                lines.append(f'{k} {v} normal')
                expected.append((pay(c,k,v),snapshot(c)))
            c.close()
            counts[cut]+=1
    with tempfile.NamedTemporaryFile(mode='w') as f:
        f.write('\n'.join(lines)+'\n');f.flush()
        result=subprocess.check_output(['lean','--run','Replay.lean',f.name],cwd=F,env=dict(os.environ,LEAN_PATH='.'),text=True).splitlines()
    assert len(result)==len(expected)
    for line,(label,state) in zip(result,expected):
        r,b,x,y=line.split()
        assert r==label
        if state is not None:
            assert state==(int(b),{str(k):int(v) for k,v in enumerate([x,y]) if int(v)})
    import sys
    if len(sys.argv)==2:
        pathlib.Path(sys.argv[1]).write_text(json.dumps(dict(inputs=lines,observations=expected,lean=result),indent=1)+"\n")
    print(json.dumps(dict(terminations=counts,workers=[2,4,8,16],responses=dict(Counter(x for x,_ in expected)),snapshots=sum(s is not None for _,s in expected),events=len(result))))
if __name__=='__main__':
    if not __debug__: raise RuntimeError()
    test()

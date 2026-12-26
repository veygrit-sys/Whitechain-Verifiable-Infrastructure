"""Two local writers, one positive integer asset. Run without -O."""
import multiprocessing as mp
import tempfile
from restart import db, pay, snapshot
from collections import Counter

def writer(path, value, barrier, queue):
    c = db(path)
    for i in range(100):
        barrier.wait(timeout=20)
        queue.put((i,value,pay(c,str(i),value)))
    c.close()

if __name__ == '__main__':
    if not __debug__: raise RuntimeError('assertions required')
    with tempfile.TemporaryDirectory() as folder:
        path = folder+'/race.db'
        c = db(path)
        assert c.execute('PRAGMA journal_mode=WAL').fetchone()[0]=='wal'
        c.executescript('CREATE TABLE paid(id TEXT PRIMARY KEY, amount INTEGER NOT NULL CHECK(amount>0)); CREATE TABLE wallet(balance INTEGER NOT NULL CHECK(balance>=0)); INSERT INTO wallet VALUES(500);')
        c.close()
        ctx=mp.get_context('spawn')
        barrier=ctx.Barrier(2)
        queue=ctx.Queue()
        ps=[ctx.Process(target=writer,args=(path,v,barrier,queue)) for v in (4,5)]
        for p in ps: p.start()
        responses=[queue.get(timeout=30) for _ in range(200)]
        for p in ps:
            p.join(20)
            assert p.exitcode==0
        c=db(path)
        balance,paid=snapshot(c)
        assert set(paid)==set(map(str,range(100)))
        assert balance+sum(paid.values())==500
        assert sorted(responses)==[(i,v,'accepted' if paid[str(i)]==v else 'conflict') for i in range(100) for v in (4,5)]
        print('winners',Counter(paid.values()),'remaining',balance)
        c.close()

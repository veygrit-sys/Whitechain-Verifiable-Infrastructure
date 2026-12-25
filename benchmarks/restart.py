"""Local process termination tests. Integer amounts, SQLite WAL, one asset."""
import sqlite3, os, sys, subprocess, tempfile, itertools, json

def db(path):
    con=sqlite3.connect(path,isolation_level=None)
    con.execute("PRAGMA synchronous=FULL")
    return con

def pay(con,key,amount,stop=''):
    con.execute("BEGIN IMMEDIATE")
    old=con.execute("SELECT amount FROM paid WHERE id=?",(key,)).fetchone()
    if old:
        con.rollback()
        return 'retry' if old==(amount,) else 'conflict'
    con.execute("INSERT INTO paid VALUES (?,?)",(key,amount))
    if stop=='record': os._exit(73)
    if not con.execute("UPDATE wallet SET balance=balance-? WHERE balance>=?",(amount,amount)).rowcount:
        con.rollback()
        return 'insufficient'
    if stop=='debit': os._exit(73)
    con.commit()
    if stop=='commit': os._exit(73)
    return 'accepted'

def snapshot(con):
    return (con.execute("SELECT balance FROM wallet").fetchone()[0],
            dict(con.execute("SELECT id,amount FROM paid")))

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    if len(sys.argv)>1:
        pay(db(sys.argv[1]),'A',4,sys.argv[2])
        raise RuntimeError('termination point missed')
    traces=0
    with tempfile.TemporaryDirectory() as folder:
        for stop in ['record','debit','commit']:
            path=os.path.join(folder,stop)
            c=db(path)
            assert c.execute('PRAGMA journal_mode=WAL').fetchone()[0]=='wal'
            c.executescript('CREATE TABLE paid(id TEXT PRIMARY KEY, amount INTEGER NOT NULL CHECK(amount>0)); CREATE TABLE wallet(balance INTEGER NOT NULL CHECK(balance>=0)); INSERT INTO wallet VALUES(10);')
            c.close()
            assert subprocess.run([sys.executable,__file__,path,stop]).returncode==73
            c=db(path)
            committed=stop=='commit'
            assert snapshot(c)==((6,{'A':4}) if committed else (10,{}))
            assert pay(c,'A',4)==('retry' if committed else 'accepted')
            assert pay(c,'A',5)=='conflict'
            assert pay(c,'B',7)=='insufficient'
            assert snapshot(c)==(6,{'A':4})
            assert pay(c,'B',6)=='accepted'
            assert snapshot(c)==(0,{'A':4,'B':6})
            c.close()
        for seq in itertools.product([('A',4),('A',5),('B',6),('C',7)],repeat=5):
            c=db(':memory:')
            c.executescript('CREATE TABLE paid(id TEXT PRIMARY KEY,amount INTEGER); CREATE TABLE wallet(balance INTEGER); INSERT INTO wallet VALUES(10);')
            model={}
            for k,v in seq:
                if k in model: expected='retry' if model[k]==v else 'conflict'
                elif sum(model.values())+v>10: expected='insufficient'
                else:
                    model[k]=v
                    expected='accepted'
                assert pay(c,k,v)==expected
                assert snapshot(c)==(10-sum(model.values()),model)
            c.close()
            traces+=1
    print(json.dumps(dict(sqlite=sqlite3.sqlite_version,process_exits=3,traces=traces,steps=5*traces)))

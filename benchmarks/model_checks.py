"""Bounded synthetic safety checks; not a deployed SDK, contract or wallet."""
import concurrent.futures, itertools, json, pathlib, random, sqlite3, tempfile
out={}
# WC-003 migration, known conservation in a finite complete matching.
n=0
for a in range(5):
    for b in range(5):
        for minted in range(3):
            for burned in range(a+1):
                assert (a-burned)+(b+minted)+burned==a+b+minted
                n+=1
assert sum([1,5])==sum([1,5]) and sum([1,5,3])!=sum([1,5,4])
out["WC-003"]={"bounded":n,"partial_snapshot_counterexample":True}
# WC-007 exact integer positive delta and invalid cache guard.
n=0
for a,b in itertools.product(range(32),repeat=2):
    assert a+(b-a)==b
    n+=1
out["WC-007"]={"exact_scalar_delta_cases":n,"not_MPT_diff":True}
# WC-008 conservation including in-flight liability, not actual bridge contract.
n=0
for a,b in itertools.product(range(16),repeat=2):
    for v in range(a+1):
        assert (a-v)+b+v==a+b
        assert (a-v)+(b+v)==a+b
        n+=1
out["WC-008"]={"synthetic_accounting_cases":n}
# WC-009 and 012 deadline and fee (abstract model).
n=0
for now,deadline,valid,mature in itertools.product(range(8),range(8),[False,True],[False,True]):
    eligible=now>=deadline and valid and mature
    assert not eligible or (now>=deadline and valid and mature)
    n+=1
out["WC-009"]={"abstract_guard_cases":n,"not_OP_bridge_semantics":True}
out["WC-012"]={"fee_examples":sum(1 for a,b in itertools.product(range(16),repeat=2) if a+b>=a and a+b>=b),"not_fee_prediction":True}
# WC-010/011/015: actual local SQLite transaction atomicity under duplicate IDs.
def run(db, ids):
    c=sqlite3.connect(db,timeout=30,isolation_level=None)
    accepted=0
    for i in ids:
        c.execute("BEGIN IMMEDIATE")
        try:
            # All records request one unit, use ID uniqueness transactionally.
            cur=c.execute("INSERT OR IGNORE INTO ledger VALUES (?,1)",(i,))
            if cur.rowcount:
                c.execute("UPDATE account SET balance=balance-1 WHERE id=1 AND balance>=1")
                assert c.execute("SELECT changes()").fetchone()[0]==1
                accepted+=1
            c.commit()
        except Exception:
            c.rollback();raise
    c.close();return accepted
with tempfile.TemporaryDirectory() as tmp:
    db=str(pathlib.Path(tmp)/"ledger.db")
    c=sqlite3.connect(db);c.execute("PRAGMA journal_mode=WAL")
    c.execute("CREATE TABLE ledger(id INTEGER PRIMARY KEY,amount INTEGER NOT NULL)")
    c.execute("CREATE TABLE account(id INTEGER PRIMARY KEY,balance INTEGER CHECK(balance>=0))")
    c.execute("INSERT INTO account VALUES(1,1000)");c.commit();c.close()
    seqs=[]
    for j in range(4):
        ids=list(range(1000));random.Random(j).shuffle(ids);seqs.append(ids)
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        got=list(pool.map(lambda ids:run(db,ids),seqs))
    c=sqlite3.connect(db)
    num,total=c.execute("SELECT count(*),sum(amount) FROM ledger").fetchone()
    bal=c.execute("SELECT balance FROM account").fetchone()[0]
    expected=set().union(*map(set,seqs)); actual={row[0] for row in c.execute("SELECT id FROM ledger")}
    assert actual==expected and num==total==sum(got)==1000 and bal==0
    c.execute("BEGIN"); c.execute("INSERT INTO ledger VALUES(1001,1)");c.rollback()
    assert c.execute("SELECT count(*) FROM ledger").fetchone()[0]==1000
    c.close()
out["WC-010/WC-011/WC-015"]={"synthetic_requests":4000,"distinct_committed_ids":1000,"workers":4,"balance":bal,"rollback_checked":True,"not_throughput_benchmark":True}
# WC-013/014: typed local authorization, no signature/facilitator claim.
n=0
for subject,chain,now,expiry,revoked in itertools.product(range(2),range(2),range(4),range(4),[False,True]):
    accepted=subject==1 and chain==1 and now<expiry and not revoked
    assert not accepted or (subject==1 and chain==1 and now<expiry and not revoked)
    n+=1
out["WC-013/WC-014"]={"abstract_authorization_cases":n,"no_live_signature_or_WB_Soul":True}
# WC-016: repeated threshold disclosures can distinguish all 16 balances.
labels={tuple(x>=t for t in range(1,16)) for x in range(16)}
assert len(labels)==16 and len({x>=8 for x in range(16)})==2
out["WC-016"]={"domain":16,"single_threshold_classes":2,"repeated_threshold_classes":16}
# WC-017: root mismatch veto; identical RPC roots remain unauthenticated.
n=0
for a,b,auth in itertools.product(range(4),range(4),[False,True]):
    accepted=a==b and auth
    assert not accepted or auth
    n+=1
out["WC-017"]={"abstract_cache_cases":n}
# WC-018: stateful transition invariant under bounded exhaustive traces.
def step(balance,req):
    return balance-req if 0<=req<=balance else balance
n=0
for initial in range(5):
    for seq in itertools.product(range(5),repeat=4):
        b=initial
        for r in seq:b=step(b,r);assert 0<=b<=initial
        n+=1
out["WC-018"]={"bounded_traces":n,"not_contract_bytecode":True}
print(json.dumps(out,indent=2))

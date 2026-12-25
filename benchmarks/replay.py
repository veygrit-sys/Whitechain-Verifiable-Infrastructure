"""Offline replay of pinned public RPC receipts; no new chain observations.
Usage: python3 replay.py PATH_TO_PINNED_PROOF_PY PATH_TO_RECEIPTS
Requires the upstream proof module's Keccak dependency (PyCryptodome).
"""
import copy, hashlib, importlib.util, json, pathlib, statistics, sys, time, zlib
SOURCE = "b28e0310840ffdfbaa4d28b703f58e7680ffce86"
FILES = {
    "mainnet.json":"e43e45f1569a177bcbefbbec2849ff35e7ff651f",
    "testnet-latest-proof.json":"033ab8c02b55047e799f1800203861cb60ce6aa5",
    "mainnet-super.json":"60b66ec81884c79ebff087f17aba5e3beae49a94",
    "testnet-super.json":"75f12623e90501a51e2ab3ed84c948e31a8564bf",
}
def checked(path, expected):
    b=path.read_bytes()
    assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==expected, str(path)
    return b
src=pathlib.Path(sys.argv[1]); base=pathlib.Path(sys.argv[2])
checked(src,SOURCE)
spec=importlib.util.spec_from_file_location("proof",src); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
data={n:json.loads(checked(base/n,h)) for n,h in FILES.items()}
def header(h):
    core="parentHash sha3Uncles miner stateRoot transactionsRoot receiptsRoot logsBloom difficulty number gasLimit gasUsed timestamp extraData mixHash nonce".split()
    opt="baseFeePerGas withdrawalsRoot blobGasUsed excessBlobGas parentBeaconBlockRoot requestsHash blockAccessListHash slotNumber".split()
    ints=set("difficulty number gasLimit gasUsed timestamp baseFeePerGas blobGasUsed excessBlobGas slotNumber".split())
    missing=False
    for k in opt:
        if h.get(k) is None: missing=True
        else:
            assert not missing
            core.append(k)
    assert m.digest(m.rlp([int(h[k],16) if k in ints else m.binary(h[k]) for k in core]))==m.binary(h["hash"],32)
def reject(f):
    try:f()
    except (ValueError,AssertionError,StopIteration,IndexError,zlib.error):return True
    return False
def measure(fn):
    samples=[]
    for _ in range(31):
        m.unrlp.cache_clear()
        t=time.perf_counter_ns();fn();samples.append((time.perf_counter_ns()-t)/1000)
    return {"p50_us":round(statistics.median(samples),3),"p95_us":round(sorted(samples)[29],3)}
results=[]
for name in ["mainnet.json","testnet-latest-proof.json"]:
    d=data[name]
    if name=="mainnet.json":
        rows=d["l2"];h=next(x["result"] for x in rows if x["method"]=="eth_getBlockByNumber")
        assert all(x["result"]["hash"]==h["hash"] for x in rows if x["method"]=="eth_getBlockByNumber")
    else:
        rows=d["latest"];h=d["matched_header"]
        bounds=[int(x["result"]["number"],16) for x in rows if x["method"]=="eth_getBlockByNumber"]
        assert min(bounds)<=int(h["number"],16)<=max(bounds)
        assert h["hash"] in [x["result"]["hash"] for x in d["searched_headers"]]
    header(h)
    ps=[x for x in rows if x["method"]=="eth_getProof"]
    for p in ps:
        assert p["params"][0].lower()==p["result"]["address"].lower()
        assert [int(x,16) for x in p["params"][1]]==[int(x["key"],16) for x in p["result"]["storageProof"]]
    accounts=[p["result"] for p in ps]; root=m.binary(h["stateRoot"],32)
    row={"header":h,"accounts":accounts}
    paths=m.verify_each(root,accounts); v=m.View(row,range(len(accounts))); assert m.decode(v.full,root,v.panel,{})==m.reference(accounts)
    wrong=bytes([root[0]^1])+root[1:]
    altered=copy.deepcopy(accounts);altered[0]["balance"]=hex(int(altered[0]["balance"],16)+1)
    controls={"wrong_root":reject(lambda:m.verify_each(wrong,accounts)),"altered_balance":reject(lambda:m.verify_each(root,altered)),"packet_wrong_root":reject(lambda:m.decode(v.full,wrong,v.panel,{})),"packet_truncated":reject(lambda:m.decode(v.full[:-1],root,v.panel,{}))}
    assert all(controls.values())
    # Compare same proof response payload encoded as canonical JSON vs existing P packet.
    # This is not a total on-wire RPC or full SDK benchmark.
    raw=len(m.canonical(accounts)); gzip_equiv=len(zlib.compress(m.canonical(accounts),6))
    results.append({"fixture":name,"observed_block":h["number"],"state_root":h["stateRoot"],"paths":paths,"unique_nodes":len(v.cache),"canonical_json_bytes":raw,"zlib_json_bytes":gzip_equiv,"P_packet_bytes":len(v.full),"P_vs_zlib_reduction_pct":round(100*(1-len(v.full)/gzip_equiv),3),"negative_controls":controls,"individual_cold_verify":measure(lambda:m.verify_each(root,accounts)),"packet_cold_decode":measure(lambda:m.decode(v.full,root,v.panel,{})),"independent_finality":False})
anchors=[]
for n,chain in [("mainnet-super.json",1875),("testnet-super.json",1874)]:
    a=data[n]["anchor"];h=a["block"]["result"];l1=a["l1_header"]["result"];header(h);header(l1)
    tag=l1["number"]
    assert all(a[k]["params"][1]==tag for k in ["game_record","registry_result","claim","sequence","local_claim","status"])
    ts=int(a["sequence"]["result"],16)
    local=m.digest(bytes(32)+m.binary(h["stateRoot"],32)+m.binary(h["withdrawalsRoot"],32)+m.binary(h["hash"],32))
    assert local==m.binary(a["local_claim"]["result"],32)
    superroot=m.digest(b"\x01"+ts.to_bytes(8,"big")+chain.to_bytes(32,"big")+local)
    assert superroot==m.binary(a["claim"]["result"],32)
    anchors.append({"fixture":n,"L1_block":tag,"L2_block":h["number"],"local_output_root_match":True,"singleton_super_root_match":True,"registry_reported_valid":int(a["registry_result"]["result"],16)==1,"independently_authenticated_L1":False})
print(json.dumps({"scope":"saved public RPC replay only; no new live samples; no independent L1 consensus; timing illustrative small cached process, not full SDK","proof_results":results,"anchors":anchors},indent=2))

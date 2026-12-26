"""Pinned upstream P codec adapter; private offline prototype, not consensus verification."""
import base64, hashlib, importlib.util, json, pathlib, re, sys, types
LIMIT=1048576
def require(x, why):
    if not x: raise ValueError(why)
def read_pinned(path, sha):
    b=pathlib.Path(path).read_bytes()
    require(hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==sha,'upstream blob mismatch')
    return b
def load(path):
    b=read_pinned(path,'b28e0310840ffdfbaa4d28b703f58e7680ffce86')
    m=types.ModuleType('proof'); exec(compile(b,str(path),'exec'),m.__dict__)
    return m
def qty(x):
    require(isinstance(x,str) and re.fullmatch(r'0x(?:0|[1-9a-f][0-9a-f]{0,63})',x),'quantity')
    return int(x,16)
def panel_check(m,p):
    require(type(p)==list and 1<=len(p)<=64,'panel size')
    seen=set()
    for a,keys in p:
        require(a==a.lower() and len(m.binary(a,20))==20 and a not in seen,'address')
        seen.add(a)
        require(type(keys)==list and len(keys)<=8 and len(set(keys))==len(keys) and all(type(k)==int and 0<=k<=2**53-1 for k in keys),'slot profile')
    return p
def exact_path(m,root,panel,nodes):
    require(type(nodes)==list and len(nodes)<=130,'path nodes')
    it=iter(nodes)
    vals=m.walk(root,panel,lambda *_:m.binary(next(it)))[2]
    require(next(it,None) is None,'trailing proof nodes')
    return vals
def checked_accounts(m,root,panel,accounts):
    require(type(accounts)==list and len(accounts)==len(panel),'account count')
    for (addr,keys),a in zip(panel,accounts):
        require(a['address'].lower()==addr and len(a['storageProof'])==len(keys),'request mismatch')
        raw=exact_path(m,root,[(addr,[])],a['accountProof'])[0]
        nonce,balance=qty(a['nonce']),qty(a['balance'])
        storage,code=m.binary(a['storageHash'],32),m.binary(a['codeHash'],32)
        if raw:
            require(raw==m.rlp([nonce,balance,storage,code]),'account fields')
        else:
            require(not keys and nonce==balance==0 and storage==m.digest(m.rlp(b'')) and code==m.digest(b''),'absent account fields')
        for k,s in zip(keys,a['storageProof']):
            require(int(s['key'],16)==k,'wrong slot')
            val=qty(s['value'])
            v=exact_path(m,root,[(addr,[k])],a['accountProof']+s['proof'])
            require(v==[raw,m.rlp(val) if val else b''],'slot fields')
    nodes={m.digest(b):b for b in m.raw_paths(accounts)}
    _,order,answers=m.walk(root,panel,lambda _,h:nodes[h])
    return types.SimpleNamespace(panel=panel,root=root,order=order,answers=answers)
def values(m,panel,answers):
    out=[]; i=0
    for addr,keys in panel:
        raw=answers[i]; i+=1
        if not raw:
            require(not keys,'absent account slots unsupported')
            out.append({'address':addr,'exists':False,'balance':None,'nonce':None,'slots':[]}); continue
        fields=m.unrlp(raw)
        require(len(fields[0])<=32 and len(fields[1])<=32,'account quantity width')
        slots=[]
        for k in keys:
            x=answers[i]; i+=1
            slots.append({'key':hex(k),'value':hex(int.from_bytes(m.unrlp(x),'big') if x else 0)})
        out.append({'address':addr,'exists':True,'balance':hex(int.from_bytes(fields[1],'big')),'nonce':hex(int.from_bytes(fields[0],'big')),'slots':slots})
    require(i==len(answers),'answer count')
    return out
def run(m,q):
    root=m.binary(q['root'],32); p=panel_check(m,q['panel'])
    if q['op']=='pack':
        v=checked_accounts(m,root,p,q['accounts']); packet=m.packet(v,[])
        require(len(packet)<LIMIT,'packet limit')
        ans=m.decode(packet,root,p,{})
        require(ans==v.answers,'readback mismatch')
    elif q['op']=='decode':
        packet=base64.b64decode(q['packet'],validate=True)
        require(len(packet)<LIMIT,'packet limit')
        ans=m.decode(packet,root,p,{})
    else: raise ValueError('unknown operation')
    return {'packet':base64.b64encode(packet).decode(),'answers':[x.hex() for x in ans],'values':values(m,p,ans),'panelBytes':len(m.canonical(p))}
if __name__=='__main__':
    try:
        if sys.flags.optimize: raise ValueError('optimized assertions disabled')
        raw=sys.stdin.buffer.read(2*LIMIT+1); require(len(raw)<=2*LIMIT,'request limit')
        print(json.dumps(run(load(sys.argv[1]),json.loads(raw))))
    except Exception as exc:
        print('codec rejected: '+type(exc).__name__,file=sys.stderr); sys.exit(2)

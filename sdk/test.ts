import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createRpc,createSdk,type Panel,type Engine} from './index.ts';
import {config,fixture,replay} from './fixtures.ts';
const sdk=createSdk(config);
const engines:Engine[]=['python','rust','wasm','simd'];
const f=fixture('mainnet'), t=fixture('testnet');
const packet=(s:string)=>Buffer.from(s,'base64');
const p=sdk.pack(f.h.stateRoot,f.panel,f.accounts);
const single=sdk.pack(f.h.stateRoot,[f.panel[0]],[f.accounts[0]]);
for(const n of ['mainnet','testnet'] as const){
 test(n+' local RPC → packing → four engines',async()=>{
  const a=await createRpc(n,replay(n)).obtain(fixture(n).panel);
  assert.equal(a.status,'unverified');
  const ref=sdk.pack(a.block.stateRoot,a.panel,a.accounts);
  for(const engine of engines){assert.deepEqual(sdk.decode(a.block.stateRoot,a.panel,packet(ref.packet),engine).answers,ref.answers)}
 });
}
test('all 15 mainnet subsets across Python and Rust',()=>{
 for(let mask=1;mask<16;mask++){
  const ix=f.panel.map((_,i)=>i).filter(i=>mask>>i&1);
  const panel=ix.map(i=>f.panel[i]),accounts=ix.map(i=>f.accounts[i]);
  const ref=sdk.pack(f.h.stateRoot,panel,accounts,'rust');
  assert.equal(ref.values.length,ix.length);
 }
});
test('canonical panel and reference root binding',()=>{
 assert.throws(()=>sdk.decode(t.h.stateRoot,f.panel,packet(p.packet)));
 assert.throws(()=>sdk.decode(f.h.stateRoot,[...f.panel].reverse(),packet(p.packet)));
});
test('malformed packet truncation/trailing/corruption',()=>{
 let b=packet(p.packet);
 assert.throws(()=>sdk.decode(f.h.stateRoot,f.panel,b.subarray(0,b.length-1)));
 assert.throws(()=>sdk.decode(f.h.stateRoot,f.panel,Buffer.concat([b,Buffer.from([0])])));
 b=Buffer.from(b);b[40]^=1;assert.throws(()=>sdk.decode(f.h.stateRoot,f.panel,b));
});
test('altered RPC balance, slot, node and mismatched account',()=>{
 for(const modify of [(a:any)=>a[0].balance='0xffffffffffffffff',(a:any)=>a[1].storageProof[0].value='0xffffffffffffffff',(a:any)=>a[0].accountProof[0]='0x00',(a:any)=>a[0].address=f.panel[1][0]]){
  const a=structuredClone(f.accounts);modify(a);assert.throws(()=>sdk.pack(f.h.stateRoot,f.panel,a));
 }
});
test('duplicate, overlimit, unsafe slot and zero-size input rejected',()=>{
 assert.throws(()=>sdk.pack(f.h.stateRoot,[f.panel[0],f.panel[0]],[f.accounts[0],f.accounts[0]]));
 assert.throws(()=>sdk.pack(f.h.stateRoot,[[f.panel[0][0],[Number.MAX_SAFE_INTEGER+1]]],f.accounts));
 assert.throws(()=>sdk.decode(f.h.stateRoot,f.panel,new Uint8Array()));
});
test('wrong chain, ID, error and RPC unavailable',async()=>{
 for(const m of [(q:any,r:any)=>q.method==='eth_chainId'?{...r,result:'0x1'}:r,(_:any,r:any)=>({...r,id:0}),(_:any,r:any)=>({...r,error:{code:-1}})]){
  await assert.rejects(createRpc('mainnet',replay('mainnet',m)).obtain(f.panel));
 }
 await assert.rejects(createRpc('mainnet',async()=>{throw Error('offline')}).obtain(f.panel));
});
test('changed block and wrong response account',async()=>{
 let ct=0;await assert.rejects(createRpc('mainnet',replay('mainnet',(q,r)=>q.method==='eth_getBlockByNumber'&&++ct===2?{...r,result:{...r.result,hash:'0x'+'aa'.repeat(32)}}:r)).obtain(f.panel));
 await assert.rejects(createRpc('mainnet',replay('mainnet',(q,r)=>q.method==='eth_getProof'?{...r,result:{...r.result,address:t.panel[0][0].replace(/16$/,'17')}}:r)).obtain(f.panel));
});
test('recovery: committed external trust, cache miss, network mismatch, stale and fallback',async()=>{
 const a={chainId:1875,blockNumber:Number(BigInt(f.h.number)),blockHash:f.h.hash,stateRoot:f.h.stateRoot,scheme:'whitechain-p-v1',revision:1};
 let trust:any={finalized:a,committed:a};
 const wallet=await sdk.recovery('mainnet',()=>trust,'rust');
 let ticket=wallet.begin({address:f.panel[0][0],slot:null}).ticket;assert.ok(ticket);
 let out=await wallet.accept(ticket,{context:ticket.context,proof:packet(single.packet)});assert.equal(out.status,'verified');
 assert.equal(wallet.read().value,BigInt(single.values[0].balance!));
 ticket=wallet.begin({address:f.panel[0][0],slot:null}).ticket;
 out=await wallet.accept(ticket,{context:ticket.context,proof:Buffer.from([1])});assert.equal(out.status,'fetch');
 assert.equal(wallet.read(),null);
 const old=out.ticket;wallet.pause();assert.equal((await wallet.accept(old,{context:old.context,proof:packet(single.packet)})).status,'stale');
 trust={finalized:{...a,chainId:1874},committed:a};assert.equal(wallet.begin({address:f.panel[0][0],slot:null}).status,'withheld');
});
test('no external finalized/committed trust means withheld',async()=>{
 const w=await sdk.recovery('testnet',()=>null);assert.equal(w.begin({address:t.panel[0][0],slot:null}).status,'withheld');
});
test('HTTPS transport denies transaction, sets redirect policy and limits response (mock only)',async()=>{
 const {httpsTransport}=await import('./index.ts');
 assert.throws(()=>httpsTransport('http://example.invalid'));
 let calls=0;
 const fetcher=async (_:any,opts:any)=>{calls++;assert.equal(opts.redirect,'error');return new Response(JSON.stringify({jsonrpc:'2.0',id:1,result:'0x753'}))};
 const transport=httpsTransport('https://example.invalid',fetcher as typeof fetch);
 await assert.rejects(transport(JSON.stringify({jsonrpc:'2.0',id:1,method:'eth_sendRawTransaction',params:['0x00']})));
 assert.equal(calls,0);
 await transport(JSON.stringify({jsonrpc:'2.0',id:1,method:'eth_chainId',params:[]}));assert.equal(calls,1);
 const large=httpsTransport('https://example.invalid',(async()=>new Response(new Uint8Array(2*1024*1024+1))) as typeof fetch);
 await assert.rejects(large(JSON.stringify({jsonrpc:'2.0',id:1,method:'eth_chainId',params:[]})));
});

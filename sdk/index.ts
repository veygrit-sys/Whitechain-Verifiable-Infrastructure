/** Whitechain read-only research SDK. External finality is NOT implemented. */
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
export const networks=Object.freeze({mainnet:1875,testnet:1874} as const);
export type Network=keyof typeof networks;
export type Transport=(json:string)=>Promise<string>;
export type Engine='python'|'rust'|'wasm'|'simd';
export type Panel=[string,number[]][];
export type Anchor={chainId:number;blockNumber:number;blockHash:string;stateRoot:string;scheme:string;revision:number};
export type Config={proofPath:string;recoveryPath?:string;python?:string;rustPath?:string;wasmPath?:string;simdPath?:string;wasmRunner?:string};
const LIMIT=2*1024*1024;
const hex32=(s:unknown):s is string=>typeof s==='string'&&/^0x[0-9a-f]{64}$/.test(s);
const addr=(s:unknown):s is string=>typeof s==='string'&&/^0x[0-9a-f]{40}$/.test(s);
const quantity=(s:unknown):s is string=>typeof s==='string'&&/^0x(?:0|[1-9a-f][0-9a-f]{0,63})$/.test(s);
function ensure(x:unknown,msg:string): asserts x {if(!x)throw Error(msg)}
function chain(n:Network){ensure(Object.hasOwn(networks,n),'unknown network');return networks[n]}
function checkedPanel(p:Panel){ensure(Array.isArray(p)&&p.length>0&&p.length<=64,'panel count');const seen=new Set<string>();for(const [a,k] of p){ensure(addr(a)&&!seen.has(a)&&Array.isArray(k)&&k.length<=8&&new Set(k).size===k.length&&k.every(x=>Number.isSafeInteger(x)&&x>=0),'panel profile');seen.add(a)}return p}
function pin(path:string,sha:string){const b=readFileSync(path);ensure(createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex')===sha,'upstream hash mismatch')}
/** Opt-in HTTPS transport. No default endpoint, no retries or redirects. */
export function httpsTransport(endpoint:string, fetcher:typeof fetch=fetch):Transport{
 const u=new URL(endpoint);ensure(u.protocol==='https:'&&!u.username&&!u.password&&!u.hash,'HTTPS endpoint required');
 return async raw=>{
  ensure(Buffer.byteLength(raw)<=8192,'request size');
  const q=JSON.parse(raw),p=q?.params;
  ensure(q?.jsonrpc==='2.0'&&Number.isSafeInteger(q.id)&&Array.isArray(p),'invalid request');
  const block=(x:unknown)=>x==='finalized'||quantity(x);
  ensure((q.method==='eth_chainId'&&p.length===0)||
   (q.method==='eth_getBlockByNumber'&&p.length===2&&block(p[0])&&p[1]===false)||
   (q.method==='eth_getProof'&&p.length===3&&addr(p[0])&&Array.isArray(p[1])&&p[1].length<=8&&p[1].every(hex32)&&block(p[2])),'read-only request rejected');
  const reply=await fetcher(u,{method:'POST',headers:{'content-type':'application/json'},body:raw,redirect:'error',signal:AbortSignal.timeout(15000)});
  ensure(reply.ok&&reply.body,'HTTP failure');
  const reader=reply.body.getReader();let total=0;const chunks:Uint8Array[]=[];
  try{for(;;){const {done,value}=await reader.read();if(done)break;total+=value.byteLength;ensure(total<=LIMIT,'response size');chunks.push(value)}}
  catch(e){await reader.cancel().catch(()=>{});throw e}
  finally{reader.releaseLock()}
  return new TextDecoder('utf-8',{fatal:true}).decode(Buffer.concat(chunks));
 };
}
export function createRpc(network:Network,transport:Transport){
 const id=chain(network);let seq=0;
 async function request(method:string,params:unknown[]=[]):Promise<any>{
  ensure(['eth_chainId','eth_getBlockByNumber','eth_getProof'].includes(method),'read-only methods only');
  const callId=++seq;ensure(Number.isSafeInteger(callId),'RPC ID overflow');
  const raw=await transport(JSON.stringify({jsonrpc:'2.0',id:callId,method,params}));
  ensure(typeof raw==='string'&&Buffer.byteLength(raw)<=LIMIT,'RPC response size');
  const r=JSON.parse(raw);ensure(r&&r.jsonrpc==='2.0'&&r.id===callId&&!Object.hasOwn(r,'error')&&Object.hasOwn(r,'result'),'RPC response mismatch');return r.result;
 }
 async function check(){const c=await request('eth_chainId');ensure(quantity(c)&&BigInt(c)===BigInt(id),'wrong chain')}
 async function getBlock(tag:string){ensure(tag==='finalized'||quantity(tag),'block tag');const h=await request('eth_getBlockByNumber',[tag,false]);ensure(h&&quantity(h.number)&&hex32(h.hash)&&hex32(h.stateRoot),'invalid block');if(quantity(tag))ensure(h.number===tag,'block number mismatch');return {number:h.number,hash:h.hash,stateRoot:h.stateRoot}}
 return Object.freeze({
  async obtain(panel:Panel,tag='finalized'){
   checkedPanel(panel);const p=panel.map(([a,k])=>[a,[...k]] as [string,number[]]);await check();const h=await getBlock(tag);const accounts=[];
   for(const [a,k] of p){const r=await request('eth_getProof',[a,k.map(x=>'0x'+x.toString(16).padStart(64,'0')),h.number]);ensure(r&&typeof r.address==='string'&&r.address.toLowerCase()===a&&Array.isArray(r.storageProof)&&r.storageProof.length===k.length,'proof response mismatch');accounts.push(r)}
   const after=await getBlock(h.number);await check();ensure(after.hash===h.hash&&after.stateRoot===h.stateRoot,'block changed');
   return {chainId:id,block:h,panel:p,accounts,status:'unverified' as const};
  }
 });
}
type CodecResult={packet:string;answers:string[];values:{address:string;exists:boolean;balance:string|null;nonce:string|null;slots:{key:string;value:string}[]}[];panelBytes:number};
const framed=(answers:string[])=>Buffer.concat(answers.flatMap(x=>{const b=Buffer.from(x,'hex'),h=Buffer.alloc(4);h.writeUInt32LE(b.length);return [h,b]}));
export function createSdk(cfg:Config){
 pin(cfg.proofPath,'b28e0310840ffdfbaa4d28b703f58e7680ffce86');
 const worker=fileURLToPath(new URL('./codec.py',import.meta.url));
 function call(q:object):CodecResult{const input=JSON.stringify(q);ensure(Buffer.byteLength(input)<=LIMIT,'codec request limit');return JSON.parse(execFileSync(cfg.python??'python3',[worker,resolve(cfg.proofPath)],{input,encoding:'utf8',timeout:15000,maxBuffer:LIMIT,stdio:['pipe','pipe','pipe']}))}
 function compare(engine:Engine,root:string,panel:Panel,result:CodecResult){
  if(engine==='python')return;
  const p=Buffer.from(JSON.stringify(panel)), b=Buffer.from(result.packet,'base64'), r=Buffer.from(root.slice(2),'hex'), h=Buffer.alloc(8);
  ensure(p.length<65536&&b.length<65536&&p.length+b.length+32<=131072,'native/WASM profile');
  h.writeUInt32LE(p.length);h.writeUInt32LE(b.length,4);
  const input=Buffer.concat([h,r,p,b]);
  let output:Buffer;
  if(engine==='rust'){ensure(cfg.rustPath,'Rust binary missing');output=execFileSync(resolve(cfg.rustPath),[],{input,timeout:15000,maxBuffer:LIMIT,stdio:['pipe','pipe','pipe']})}
  else {const wasm=engine==='simd'?cfg.simdPath:cfg.wasmPath;ensure(wasm&&cfg.wasmRunner,'WASM artifacts missing');output=execFileSync(process.execPath,[resolve(cfg.wasmRunner),resolve(wasm)],{input,timeout:15000,maxBuffer:LIMIT,stdio:['pipe','pipe','pipe']})}
  ensure(output.equals(framed(result.answers)),'engine disagreement');
 }
 function rootPanel(root:string,panel:Panel){ensure(hex32(root),'invalid expected root');checkedPanel(panel)}
 function decode(root:string,panel:Panel,packet:Uint8Array,engine:Engine='python'){
  rootPanel(root,panel);ensure(['python','rust','wasm','simd'].includes(engine),'unknown engine');ensure(packet instanceof Uint8Array&&packet.length>65&&packet.length<1048576,'packet bounds');
  const result=call({op:'decode',root,panel,packet:Buffer.from(packet).toString('base64')});compare(engine,root,panel,result);
  return {...result,status:'root-verified' as const,engine};
 }
 function pack(root:string,panel:Panel,accounts:unknown[],engine:Engine='python'){
  rootPanel(root,panel);ensure(['python','rust','wasm','simd'].includes(engine),'unknown engine');
  const result=call({op:'pack',root,panel,accounts});compare(engine,root,panel,result);
  return {...result,status:'root-verified' as const,engine};
 }
 async function recovery(network:Network,readTrust:()=>unknown,engine:Engine='python'){
  ensure(cfg.recoveryPath,'recovery module missing');pin(cfg.recoveryPath,'c1199c78218bf912dfd36a1336e1059fb1a9ab9a');
  // Upstream policy chooses verifier using externally supplied committed/finalized context.
  const {createRecovery}=await import(pathToFileURL(resolve(cfg.recoveryPath)).href);
  const verify=async(context:any,bytes:Uint8Array)=>{
   ensure(context.chainId===chain(network)&&context.scheme==='whitechain-p-v1','context mismatch');
   const key=context.slot===null?null:BigInt(context.slot);ensure(key===null||key<=BigInt(Number.MAX_SAFE_INTEGER),'slot profile');
   const panel:Panel=[[context.address,key===null?[]:[Number(key)]]];
   const r=decode(context.stateRoot,panel,bytes,engine).values[0];
   return {ok:true,value:key===null?(r.exists?BigInt(r.balance!):null):BigInt(r.slots[0].value)};
  };
  return createRecovery({chainId:chain(network),readTrust,verifiers:new Map([['whitechain-p-v1',verify]]),maxBytes:1048575});
 }
 return Object.freeze({pack,decode,recovery});
}

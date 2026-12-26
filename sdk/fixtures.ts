import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {resolve} from 'node:path';
import type {Config,Network,Panel,Transport} from './index.ts';
const env=(name:string,fallback:string)=>process.env[name]??resolve(fallback);
export const config:Config={proofPath:env('PROOF','../upstream/proof.py'),recoveryPath:env('RECOVERY','../upstream/recovery.mjs'),rustPath:env('RUST_READER','../r4/target/release/reader'),wasmPath:env('WASM','../r4/target/wasm32-unknown-unknown/release/wcstream.wasm'),simdPath:env('SIMD','../r4/target-simd/wasm32-unknown-unknown/release/wcstream.wasm'),wasmRunner:env('WASM_RUNNER','../r4/wasm.mjs')};
export function fixture(n:Network){
 const file=n==='mainnet'?env('MAINNET','../fixtures/mainnet.json'):env('TESTNET','../fixtures/testnet.json');
 const raw=readFileSync(file),sha=n==='mainnet'?'e43e45f1569a177bcbefbbec2849ff35e7ff651f':'033ab8c02b55047e799f1800203861cb60ce6aa5';
 if(createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex')!==sha)throw Error('receipt hash mismatch');
 const d=JSON.parse(raw.toString()), rows=n==='mainnet'?d.l2:d.latest;
 const h=n==='mainnet'?rows.find((x:any)=>x.method==='eth_getBlockByNumber').result:d.matched_header;
 const accounts=rows.filter((x:any)=>x.method==='eth_getProof').map((x:any)=>x.result);
 const panel:Panel=accounts.map((a:any)=>[a.address.toLowerCase(),a.storageProof.map((s:any)=>Number(BigInt(s.key)))]);
 return {h,accounts,panel,chainId:n==='mainnet'?1875:1874};
}
export function replay(n:Network,modify?:(q:any,r:any)=>any):Transport{
 const f=fixture(n);
 return async raw=>{const q=JSON.parse(raw);let result:any;
  if(q.method==='eth_chainId')result='0x'+f.chainId.toString(16);
  else if(q.method==='eth_getBlockByNumber')result=f.h;
  else if(q.method==='eth_getProof')result=f.accounts.find((a:any)=>a.address.toLowerCase()===q.params[0]);
  else throw Error('test unexpected method');
  const r={jsonrpc:'2.0',id:q.id,result};return JSON.stringify(modify?modify(q,r):r);
 };
}

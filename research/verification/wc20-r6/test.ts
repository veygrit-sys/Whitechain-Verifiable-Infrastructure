import {createRpc,createSdk,type Panel} from '../sdk/index.ts';
import {batchVerify} from './batch.ts';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const data=JSON.parse(readFileSync(0,'utf8')),rows=[];
const proofPath='benchmarks/replay/proof.py';
for(const {header:h,accounts} of data){
 const panel:Panel=accounts.map((a:any)=>[a.address.toLowerCase(),a.storageProof.map((p:any)=>Number(p.key))]);
 const rpc=createRpc('mainnet',async raw=>{
  const {method,id,params}=JSON.parse(raw);
  const result=method==='eth_chainId'?'0x753':method==='eth_getBlockByNumber'?h:accounts.find((a:any)=>a.address.toLowerCase()===params[0]);
  return JSON.stringify({jsonrpc:'2.0',id,result});
 });
 const x=await rpc.obtain(panel,h.number);
 rows.push({root:x.block.stateRoot,panel:x.panel,accounts:x.accounts});
}
if(process.argv[2]==='faults'){
 const x=rows[0];
 assert.throws(()=>batchVerify([],proofPath));
 assert.throws(()=>batchVerify([x,{...x,root:'0x'+'00'.repeat(32)}],proofPath));
 assert.throws(()=>batchVerify([{...x,panel:[x.panel[0],x.panel[0]]}],proofPath));
 const y=structuredClone(x);y.accounts[0].balance='0xdeadbeef';
 assert.throws(()=>batchVerify([y],proofPath));
 console.log('rejected 4 controls');
}else{
 const sdk=createSdk({proofPath});
 const results=process.argv[2]==='batch'?batchVerify(rows,proofPath):rows.map(({root,panel,accounts})=>{
  const r=sdk.pack(root,panel,accounts);return sdk.decode(root,panel,Buffer.from(r.packet,'base64'));
 });
 process.stdout.write(JSON.stringify(results));
}

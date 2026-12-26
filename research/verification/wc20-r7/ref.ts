import {createInterface} from 'node:readline';
import {once} from 'node:events';
import {createRpc} from '../sdk/index.ts';
import {batchVerify} from '../r6/batch.ts';
const group=Number(process.argv[2]||40);
let batch:any[]=[];
async function send(){
 if(!batch.length)return;
 const results=batchVerify(batch,'benchmarks/replay/proof.py');
 for(const {engine,...r} of results)if(!process.stdout.write(JSON.stringify(r)+'\n'))await once(process.stdout,'drain');
 batch=[];
}
for await(const l of createInterface({input:process.stdin,crlfDelay:Infinity})){
 const row=JSON.parse(l);let c=0,b=0;
 const rpc=createRpc('mainnet',async raw=>{
 const {method,id,params}=JSON.parse(raw);
 const result=method==='eth_chainId'?'0x'+(c++?row.afterChain:row.chain).toString(16):method==='eth_getBlockByNumber'?(b++?row.after:row.header):row.accounts.find((a:any)=>a.address.toLowerCase()===params[0]);
 return JSON.stringify({jsonrpc:'2.0',id,result});
 });
 const r=await rpc.obtain(row.panel,row.tag);
 batch.push({root:r.block.stateRoot,panel:r.panel,accounts:r.accounts});
 if(batch.length===group)await send();
}
await send();

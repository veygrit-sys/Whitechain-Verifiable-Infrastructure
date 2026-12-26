import {createSdk,type Engine} from './index.ts';
import {config,fixture} from './fixtures.ts';
import {performance} from 'node:perf_hooks';
import assert from 'node:assert/strict';
const sdk=createSdk(config);
const inputs=['mainnet','testnet'].map(n=>{
 const f=fixture(n as 'mainnet'|'testnet'),r=sdk.pack(f.h.stateRoot,f.panel,f.accounts);
 return {root:f.h.stateRoot,panel:f.panel,packet:Buffer.from(r.packet,'base64'),expected:r.answers};
});
const engines:Engine[]=['python','rust','wasm','simd'];const rows=[];
for(let trial=0;trial<8;trial++){
 for(let j=0;j<4;j++){
  const engine=engines[(j+trial)%4],start=performance.now();
  const actual=inputs.map(i=>sdk.decode(i.root,i.panel,i.packet,engine).answers);
  const ms=performance.now()-start;
  assert.deepEqual(actual,inputs.map(i=>i.expected));rows.push({trial,engine,ms});
 }
}
console.log(JSON.stringify({scope:'Two full saved packets per sample; synchronous SDK decode including Python worker and optional second engine, JSON/process I/O, external equality check excluded, no RPC or packing. Not an optimized native competitor.',raw:rows,summary:engines.map(engine=>{
 const a=rows.filter(x=>x.engine===engine).map(x=>x.ms).sort((a,b)=>a-b);return {engine,p50_ms:(a[3]+a[4])/2,p95_ms:a[7]};
})},null,2));

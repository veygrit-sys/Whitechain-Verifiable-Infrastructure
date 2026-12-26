import {createSdk,type Engine} from '../sdk/index.ts';
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
const sdk=createSdk({proofPath:'benchmarks/replay/proof.py',rustPath:'fast/target/release/reader',wasmPath:'fast/w-simd128.wasm',simdPath:'fast/w+simd128.wasm',wasmRunner:'r4/wasm.mjs'});
const panel:[string,number[]][]=[['0x420000000000000000000000000000000000000f',[0]],['0x4200000000000000000000000000000000000011',[]]];
const data=JSON.parse(gunzipSync(Buffer.from(readFileSync('r5/proofs.b64','utf8'),'base64')).toString());
const input=data.map(({header:h,accounts:a}:any)=>{
 const r=sdk.pack(h.stateRoot,panel,a);
 return {root:h.stateRoot,packet:Buffer.from(r.packet,'base64'),expected:r.answers}
});
assert.throws(()=>sdk.decode(input[1].root,panel,input[0].packet));
assert.throws(()=>sdk.decode(input[0].root,panel,input[0].packet.subarray(0,-1)));
const engines:Engine[]=['python','rust','wasm','simd'];
const times=[];
for(let i=0;i<8;i++)for(let j=0;j<4;j++){
 const engine=engines[(i+j)%4],row=input[Math.round(i*99/7)],start=performance.now();
 const actual=sdk.decode(row.root,panel,row.packet,engine).answers;
 const ms=performance.now()-start;
 assert.deepEqual(actual,row.expected);times.push({i,engine,ms});
}
console.log(JSON.stringify({packed:input.length,times,median:engines.map(e=>{const a=times.filter(t=>t.engine===e).map(t=>t.ms).sort((a,b)=>a-b);return [e,(a[3]+a[4])/2]})}))

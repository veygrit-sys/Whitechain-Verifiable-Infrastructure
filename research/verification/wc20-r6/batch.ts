import {execFileSync} from 'node:child_process';
import type {Panel} from '../sdk/index.ts';
type Input={root:string,panel:Panel,accounts:unknown[]};
export function batchVerify(rows:Input[],proofPath:string){
 if(!rows.length||rows.length>64)throw Error('batch size');
 for(const {root,panel,accounts} of rows){
  if(!/^0x[0-9a-f]{64}$/.test(root)||!Array.isArray(panel)||!panel.length||panel.length>64||!Array.isArray(accounts)||accounts.length!==panel.length)throw Error('profile');
  const seen=new Set();
  for(const [a,slots] of panel){
   if(!/^0x[0-9a-f]{40}$/.test(a)||seen.has(a)||!Array.isArray(slots)||slots.length>8||new Set(slots).size!==slots.length||slots.some(s=>!Number.isSafeInteger(s)||s<0))throw Error('panel');
   seen.add(a);
  }
  if(Buffer.byteLength(JSON.stringify({op:'pack',root,panel,accounts}))>2097152)throw Error('row size');
 }
 const input=JSON.stringify(rows);
 if(Buffer.byteLength(input)>16*1024*1024)throw Error('batch bytes');
 const result=JSON.parse(execFileSync('python3',['r6/worker.py',proofPath],{input,encoding:'utf8',maxBuffer:16777216,timeout:30000,stdio:['pipe','pipe','pipe']}));
 if(!Array.isArray(result)||result.length!==rows.length)throw Error('incomplete');
 return result;
}

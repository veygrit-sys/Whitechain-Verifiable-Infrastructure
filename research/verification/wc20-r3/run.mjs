import fs from 'node:fs'
import assert from 'node:assert/strict'
const {instance:{exports:e}}=await WebAssembly.instantiate(fs.readFileSync('compare.wasm'))
const buf=new Uint8Array(e.memory.buffer,e.ptr(),131072)
let cases=0
for(const [hex] of JSON.parse(fs.readFileSync('frames.json'))){
 const b=Buffer.from(hex,'hex')
 buf.set(b);buf.set(b,65536)
 for(const n of [0,1,15,16,17,b.length]){
 assert.equal(e.equal(n),1);cases++
 for(let i=0;i<n;i++){
 buf[65536+i]^=1;assert.equal(e.equal(n),0);buf[65536+i]^=1;cases++
 }
 }
}
assert.equal(e.equal(65537),-1)
console.log({cases,bytes:e.memory.buffer.byteLength})

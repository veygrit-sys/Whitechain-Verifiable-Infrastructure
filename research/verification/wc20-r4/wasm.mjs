import fs from 'node:fs'
const {instance:{exports:e}}=await WebAssembly.instantiate(fs.readFileSync(process.argv[2]))
function read(n,eof=false){
 const b=Buffer.alloc(n)
 for(let i=0;i<n;){
 const m=fs.readSync(0,b,i,n-i)
 if(!m){if(i===0&&eof)return null;throw Error('short')}
 i+=m
 }
 return b
}
for(;;){
 const h=read(8,true);if(!h)break
 const n=h.readUInt32LE(),m=h.readUInt32LE(4)
 if(n+m+32>131072)throw Error('capacity')
 const b=read(n+m+32)
 new Uint8Array(e.memory.buffer,e.ptr(),b.length).set(b)
 const size=e.run(n,m)
 const out=Buffer.from(e.memory.buffer,e.ptr(),size)
 for(let i=0;i<size;) i+=fs.writeSync(1,out,i,size-i)
}

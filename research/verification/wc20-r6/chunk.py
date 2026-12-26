from pathlib import Path
s=Path('r6/test.ts').read_text()
s=s.replace("process.argv[2]==='batch'?batchVerify(rows,proofPath)", "process.argv[2]==='batch'?Array.from({length:Math.ceil(rows.length/8)},(_,i)=>batchVerify(rows.slice(i*8,i*8+8),proofPath)).flat()")
Path('r6/small.ts').write_text(s)
exec(compile(Path('r6/perf.py').read_text().replace('r6/test.ts','r6/small.ts').replace('[1,16,40]','[40]'),'chunk.py','exec'))

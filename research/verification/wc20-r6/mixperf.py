from pathlib import Path
src=Path('r6/perf.py').read_text().replace("[('active',read('active')),('wide',load('roots'))]","[('mixed',load('mixed'))]").replace('[1,16,40]','[1,16,50]')
exec(compile(src,'mixperf.py','exec'))

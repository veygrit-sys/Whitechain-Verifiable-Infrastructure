from contextlib import closing
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import json
import sqlite3
from restart import CUT, SPACE, setup, publish, reference, visible

rng=Random(1550)
keys=[0,CUT-1,CUT,CUT+1,SPACE-1]+[rng.randrange(SPACE) for _ in range(80)]
with TemporaryDirectory() as tmp:
    for trial in range(40):
        base=set(keys[::2])
        updates=[(rng.choice(keys),rng.choice((0,1))) for _ in range(trial*4)]
        path=Path(tmp)/f"test-{trial}.sqlite"
        setup(path,base,updates,0)
        with closing(sqlite3.connect(path,isolation_level=None)) as reader:
            reader.execute("BEGIN")
            assert reader.execute("SELECT generation FROM head WHERE name='active'").fetchone()==(0,)
            publish(path,"")
            assert reader.execute("SELECT generation FROM head WHERE name='active'").fetchone()==(0,)
            assert reader.execute("SELECT k FROM live ORDER BY k").fetchall()==reference(base,[])
            assert visible(path)==(1,len(updates),reference(base,updates))
            reader.execute("ROLLBACK")
        assert visible(path)==(1,len(updates),reference(base,updates))
print(json.dumps({"snapshot_interleavings":40,"old_reads_stable":40,"new_reads_complete":40}))

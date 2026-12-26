# After build.sh, run.sh and index.sh in a disposable checkout with free disk.
set -euo pipefail
./meter r8/scale 100000000 8 r8/d100000000 >r8/run100000000.log 2>&1
cat r8/run[0-9]*.log >r8/scale.log
python3 r8/cross.py 10000 100000 1000000 10000000 100000000 >r8/cross.log
(r8/index fixture - 100000000 | ./meter r8/index build r8/i100000000
 ./meter r8/index test r8/i100000000 100000000) >r8/index100.log 2>&1
python3 r8/edge.py >r8/edge.log 2>&1
python3 r8/space.py >r8/space.log
lean -DwarningAsError=true r8/Capacity.lean >r8/lean.log
rustc -A dead_code -O --edition=2021 r8/interleave.rs -o r8/interleave
rustc -O --edition=2021 r8/overlay.rs -o r8/overlay
python3 r8/grow.py >r8/grow.log
python3 r8/mixed.py >r8/mixed.log
python3 r8/overlay.py >r8/overlay.log

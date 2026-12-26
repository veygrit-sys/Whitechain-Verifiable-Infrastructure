set -eu
for n in 10000 100000 1000000 10000000; do
 ./meter r8/scale "$n" 8 "r8/d$n" >"r8/run$n.log" 2>&1
done

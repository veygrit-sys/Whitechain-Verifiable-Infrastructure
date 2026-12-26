set -eu -o pipefail
rustc -O --edition=2021 r8/index.rs -o r8/index
for n in 0 1 63 64 65 129 10000000; do
 d=r8/i$n
 r8/index fixture - "$n" | ./meter r8/index build "$d"
 ./meter r8/index test "$d" "$n"
done
if printf x | r8/index build r8/invalid; then exit 1; fi
test ! -e r8/invalid/keys
echo "partial key failed before publication"

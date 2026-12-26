set -eu
ulimit -c 0
for bin in 'r4/target/release/reader' 'fast/target/release/reader' 'node r4/wasm.mjs fast/w-simd128.wasm' 'node r4/wasm.mjs fast/w+simd128.wasm'; do
 $bin </tmp/pairs5 >/tmp/answer5
 cmp /tmp/answer5 /tmp/ans5
 echo "$bin exact"
done

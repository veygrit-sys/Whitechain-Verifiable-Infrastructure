set -eu
cc -O2 r4/meter.c -o meter
cd r4
cargo build --locked --release
for feature in -simd128 +simd128; do
 RUSTFLAGS="-Ctarget-feature=$feature" cargo build --locked --lib --target wasm32-unknown-unknown --release
 cp target/wasm32-unknown-unknown/release/wcstream.wasm ../w$feature.wasm
done
cd ..
python3 r4/perf.py

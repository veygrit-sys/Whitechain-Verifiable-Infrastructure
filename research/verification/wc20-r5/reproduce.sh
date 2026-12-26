#!/bin/sh
# From a private Whitechain repository checkout. Use an empty disposable directory.
set -eu
ulimit -c 0
repo="$PWD"
: "${PROOF:?absolute path to Ethereum proof.py}"
tmp=$(mktemp -d)
echo "$tmp"
cd "$tmp"
cp -R "$repo/research/verification/wc20-r5" r5
cp -R "$repo/research/verification/wc20-r4" r4
mkdir -p research wc2 sdk benchmarks/replay fast
cp "$repo/research/questions.tsv" research/
cp "$repo/research/wc2/additional.tsv" wc2/
cp "$repo/sdk/index.ts" "$repo/sdk/codec.py" sdk/
cp "$PROOF" benchmarks/replay/proof.py
python3 - <<'PY'
from pathlib import Path
import base64,gzip,hashlib
for line in Path('r5/manifest.txt').read_text().splitlines():
 n,_,_,sha=line.split()
 assert hashlib.sha256(gzip.decompress(base64.b64decode(Path('r5/'+n+'.b64').read_bytes()))).hexdigest()==sha
PY
python3 r5/check.py
python3 r5/optimize.py
cp r4/reader.rs r4/Cargo.toml r4/Cargo.lock fast/
cc -O2 r4/meter.c -o meter
for dir in r4 fast; do
 (cd "$dir" && cargo build --locked --offline --release)
 for flag in -simd128 +simd128; do
  (cd "$dir" && RUSTFLAGS="-Ctarget-feature=$flag" cargo build --locked --offline --release --lib --target wasm32-unknown-unknown)
  dest=.
  if [ "$dir" = fast ];then dest=fast;fi
  cp "$dir/target/wasm32-unknown-unknown/release/wcstream.wasm" "$dest/w$flag.wasm"
 done
done
# Relocate temporary pair streams into this checkout.
sed -i "s|/tmp/pairs5|$tmp/pairs5|g;s|/tmp/ans5|$tmp/ans5|g;s|/tmp/answer5|$tmp/answer5|g" r5/verify.py r5/active.py r5/all.sh
python3 r5/verify.py
sh r5/all.sh
python3 r5/bench.py >r5/bench.jsonl
node r5/sdk.ts
python3 r5/replay.py
python3 r5/active.py
sh r5/all.sh
python3 r5/bench.py >r5/active.jsonl
python3 r5/long.py
python3 r5/status.py
python3 r5/fees.py | cmp - r5/Fees.lean
(cd r5 && lean -DwarningAsError=true -o Cache.olean Cache.lean && LEAN_PATH=. lean -DwarningAsError=true Fees.lean)

# WC20 R4 — streaming P packet replay, 2026-12-26

Private offline experiment. [Coverage](coverage.tsv) indexes all 300 work packages. Related evidence is assigned by parent. No new full resolution or novelty claim.

## What worked

- Reused Ethereum-State-Proof-Compression benchmarks/replay/proof.py blob b28e0310840ffdfbaa4d28b703f58e7680ffce86 and nine files from studies/web-proof-validation/corpus pinned in data.sha256. Checked execution header and second recorded hashes plus individual paths. Same-provider trust remains. The actual selection has ten accounts and seven slots per snapshot, heights 26066800–26650000. 63 distinct Ethereum roots, 1953 earlier-to-later pairs. Full P 86243255 B vs cached delta P 65186990 B, 24.415% less, excluding cache acquisition, panels and wire overhead. Each source was available in full. All pairs improved. No cross-network transfer inferred.
- Native Rust, WASM scalar and WASM SIMD128 each reproduced all answer bytes on the full source then delta for every pair (all_rc.log). Reader processes one frame at a time, checks expected root and canonical request binding, zlib consumption, RLP fields, Keccak references and paths, and replaces cache only after success. Rc shares verified node storage between dictionaries. Each retrieved node is still checked against its expected pointer. Earlier deep-copy version via back.patch, timings timing.jsonl and white.jsonl. Not zero-copy. BNB integration guidance (Ethereum-Light-Wallet-Infrastructure research/bnb-privacy-light-wallet, bnb-integration/README.md) informs separation of network contexts and external header validation. No BNB consensus implementation or BNB sample claimed.
- Restricted research profile: u64 slot indices, external trusted expected root and canonical panel, byte-string children only, bounded frames, single caller. WASM input capped at 131072 B including root, panel and packet, individual sizes at most 65536. Only run on controlled local inputs. Assertion failures terminate the process or WASM instance. The test driver uses independent expected answers. Production needs typed errors, chain/version namespaces and validated consensus roots. Whitechain uses two independent full packets, one per network from R3. No cache references between their roots. Whitechain cross-time samples remain missing.
- Four Lean lemmas (lean.log) for patch reconstruction, indexed 16-child selection, arbitrary coordinate histories, and XOR equality on two halves. Mask.lean and mask.rs matched 1048576 bytes for all 65536 masks with fixed alternating live pattern, SHA256 6e79c445b2a6c1966a585a7fcde4956e4fb121f8ae092578ea41d196e52829c6. This covers one family of branch payloads. No theorem yet connects the packed live-byte cursor, RLP, generated machine code or full trie decoder to the abstract model.

## Performance

Final eth_rc.jsonl and white_rc.jsonl contain eight rotated fresh process measurements per implementation per condition, [elapsed ms, peak RSS KiB] from fork/exec through exit including file input and output, excluding fixture construction, external equality check and network. Four-way rotation, no isolation from scheduler effects. Python reference wraps walk to keep the next cache. Same stream, output and negative controls for each implementation (truncation, wrong expected root, trailing byte, additionally missing prior cache for Ethereum). Build once. No CPU-only or production SDK inference. Compared to this Python implementation, not an optimized native competitor.

| Sample | Python ms | Rust ms | speed | Python/Rust KiB | WASM / SIMD ms |
|---|---:|---:|---:|---:|---:|
| Ethereum 63 |140.685|21.444|6.56x|18688/1488|93.80/88.30|
| same x10 |1271.608|201.470|6.31x|19584/1492|348.31/335.69|
| Whitechain 2 |20.264|1.201|16.88x|9600/1108|54.24/54.35|
| same x100 |36.490|10.187|3.58x|9600/1104|76.68/76.03|

Startup dominates small workloads. Node RSS includes runtime. No paired Rust trial passed both 20x and 90% (0/32). Prioritize profiling decode/inflate and allocations, testing against native baselines, and independently authenticated Whitechain same-network histories before generalization.

## Reproduction in a disposable checkout

Linux, Rust 1.86 with wasm32-unknown-unknown, Node 24.24, Lean 4.30, Python 3.12 with PyCryptodome, cc. Use approved local copies of the pinned dependencies. Copy the nine archived gz files into the repository root, the pinned codec into benchmarks/replay/proof.py and generate frames.json using R3 check.py with its pinned inputs. Keep raw private samples local.

```sh
set -eu
ulimit -c 0
cp -r research/verification/wc20-r4 r4
sha256sum -c r4/data.sha256
python3 r4/build.py
sh r4/run.sh
python3 r4/all.py
python3 r4/white.py
python3 r4/perf.py
python3 r4/audit.py
cd r4
lean -DwarningAsError=true -o Delta.olean Delta.lean
LEAN_PATH=. lean --run Mask.lean > lean.bin
cat Cargo.toml.local >> Cargo.toml
cargo run --locked --release --bin mask > rust.bin
cmp lean.bin rust.bin
```

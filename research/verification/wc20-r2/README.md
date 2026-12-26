# Whitechain verification • 2026-12-26 • WC-001 through WC-020

Baseline baf6a1750127c539c6b521ae1151309ee0c9fb05. [300 work items](audit.tsv) indexed under 100 source statements. Each theory row gives a condition or derivation, the second gives a boundary or counterexample, and the third identifies a test or a remaining procedure. This is a scope review. Only experiments identified below have run in this round. Original statuses stand. No academic novelty or production readiness claimed.

## Findings

- WC-001/002/004/005/006/017. Replayed the four pinned public fixtures with the upstream codec and verified their Git blob IDs. Seven mainnet paths and one testnet path passed, as did eight negative controls. Two singleton roots matched provider claims. The state observations were 472120 and 747918 L2 blocks later than their respective anchors. Neither earlier anchor certifies the later observation. WCE-04 stays HOLD until a covering independently authenticated commitment and link are provided. The extra script handles these two observations only.
- WCE-07. All 15 nonempty subsets of the same four archived mainnet accounts reconstructed correctly. All 11 multi-account subsets improved on separate P packets including uncompressed canonical request panels. Minimum observed strict improvement over separate P was two accounts. Four accounts used 8550 vs 10735 bytes including panels (20.35% less), or 8346 vs 10528 without. Against joint zlib JSON (9841 bytes), P alone saved 15.192%, P plus panel 13.12%. Testnet P alone saved 13.063%. Panel identifies the requested keys. No transport headers, separate dictionary service, independent finality or population inference. P embeds its node stream and derives traversal from the panel. No universal batch threshold inferred.
- WC-003/007/008/009/012. Local models reproduced 225 migration, 1024 scalar delta, 2176 bridge, 256 withdrawal and 256 fee checks. WCE-05/06 add synthetic migration generation isolation and a reproving clock example. No complete migration map, real bridge event corpus, live fee calibration, cross-root trie recovery or deployed contract equivalence.
- WC-010/011/015. WCE-01/02/03/10. 4000 synthetic requests yielded 1000 IDs. Three process exits, 1024 sequences, 5120 transitions and the two-writer contest rechecked. The previous independent completion checker classified 376 of 12288 generated histories as linearizable. Other histories include deliberately impossible replies. They are not observed failures. Lean Replay matched 126 events and 48 snapshots in 12 termination experiments up to 16 workers. Assumes serialization, atomic rollback and durable commit. No general linearizability proof of SQLite or power-loss guarantee.
- WC-013/014/016/018. Shared 128 authorization cases, 16-value threshold model, and 3125 finite traces repeated. WCE-09 adds a local immutable claim body check for changed payee or asset. No external signature integration, WB Soul verification, actual privacy guarantee or bytecode verification.
- WC-019 / WCE-08. Reproduced upstream million-row native arithmetic. New 10 paired trials alternated order, set both user buffers to 8192 bytes and checked every output file against the Python reference via SHA256. Median Rust 35.11 ms vs C++ 39.38 ms. Individual order changes, library buffering and read patterns differ. Output closing included, disk durability excluded. No SDK speed or RSS improvement inferred. WASM/SIMD and end-to-end costs pending.
- WC-020. Lean 4.30.0 recompiled the existing core, Retry, History, Serial and Replay. [Five added propositions](Bounds.lean) cover an explicit migration counterexample, sum preservation under pointwise equality along a mapped list, exact decimal downscaling by divisibility, a stale clock interval, and the shared-cost inequality. The migration list must cover the target exactly once to infer a global balance total. No custom axioms in the printed results. Independent environment certification pending.

## Reproduce from the repository root

Python 3.12.16, PyCryptodome, Linux little-endian, GCC 14.2, rustc 1.86, Lean 4.30.0, no Python optimization. Follow benchmarks/README.md for the pinned proof module and receipts. Set PROOF and RECEIPTS to those paths. Outputs with wall times and race winners may vary. Use a scratch checkout.

```sh
set -eu
D=research/verification/wc20-r2
python3 benchmarks/replay.py "$PROOF" "$RECEIPTS" > "$D/replay.json"
python3 "$D/extra.py" "$PROOF" "$RECEIPTS" > "$D/extra.json"
python3 benchmarks/native/check.py > "$D/native.json"
python3 "$D/paired.py" > "$D/paired.json"
for i in model_checks restart race; do python3 benchmarks/$i.py > "$D/$i.log"; done
python3 research/verification/20261226-0952-wce-03/check.py > "$D/history.log"
(cd formal && export LEAN_PATH=. && for f in Core Retry History Serial Replay; do lean -o "$f.olean" "$f.lean" || exit 1; done) > "$D/formal.log"
lean -DwarningAsError=true "$D/Bounds.lean" > "$D/bounds.log"
python3 benchmarks/interleave.py > "$D/interleave.log"
python3 "$D/index.py"
```

Continue existing hourly WC tasks with WCC-011/039 corrections, WCE-04 authenticated coverage, WCE-07 independent fixtures and WCE-10 timeout and repeated crash histories. Retain original IDs and separate prior observations from fresh evidence.

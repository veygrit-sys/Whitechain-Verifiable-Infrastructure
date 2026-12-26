# WC20 round 3 • offline verification

Baseline 91db55a5f4970f897ab3b2049f791620318ffcf5. Original IDs preserved. [Coverage](coverage.tsv) is an evidence routing table by parent, not an assertion that a theorem covers all three children. [Prior individual review](../wc20-r2/audit.tsv). No full question promoted this round.

1. L1 authentication. Replayed four SHA-pinned fixtures and previous controls. State observations are 472120 and 747918 heights later than the anchors. The earlier claims cannot cover those observations. The simple height lemma only excludes one direction. An independently finalized execution header, authenticated contract storage, correct protocol configuration and proof of coverage remain missing.
2. Migration. Transfer.lean proves equality of totals under per-entry preservation and permutation coverage, even with multiplicities. Unlike mere bijection this binds values. Require a separately validated population, uniqueness where intended and adjustment records. No complete migration snapshots.
3. Differential restoration. All 15 nonempty panels on four saved mainnet accounts were paired in both directions excluding identity. All 210 decodes matched original answers. Removing the required cache rejected the smaller frames. Aggregate full P 1008532 bytes vs delta 463888 (54.00% saving). Fixed root, pre-existing cache, packet bytes only. No panel transport, initial dictionary, eviction or general cross-root gain included. Next use distinct authenticated roots.
4. Bridge. On two saved observations rechecked ABI record address, four call destinations and sequence/timestamp binding. Status is reported raw. No withdrawal receipts, authenticated game maturity, or completion inferred. The pending lemma covers only the transfer of a known amount from transit into issued supply with locked amount fixed.
5. Competing writers and repeated loss. Nine ordered pairs of process crash sites. A lock holder forces SQLITE_BUSY before each new attempt and releases before the child starts. 18 busy returns, 18 injected process exits, then retries and amount conflicts. All 72 labels and two-key ledger snapshots matched the Lean executable. Does not test simultaneous disk failure, arbitrary overlap or ambiguous network timeout.
6. Lean 4.30.0. Five new compiled results in Transfer.lean, no sorryAx in printed axioms. refine lifts cutRefines to arbitrary finite serialized option-event histories and arbitrary finite worker count. A busy result is modeled as a known pre-transaction no-op. Busy.lean executes that model. Differential tests do not prove SQLite, compiler correctness or a linearization for every concurrent schedule.
7. Rust 1.86 wasm32 SIMD128 byte equality with scalar tail. Compared 16 generated frames including their single-byte differences at every position and boundary lengths. 75021 checks plus out-of-range rejection. Component test only. Module exposes mutable scratch storage for a single caller. No proof verification or speed claim from byte equality.
8. Same pinned Python decoder versus precomputed invariant empty root. Alternating order, eight fresh processes per variant, each reads the same JSON panel packets 40 times, clears RLP cache per decode, compares all outputs, includes file read and JSON parsing, excludes process startup, initial module load and generation. 16 frames are dependent derivatives of two archived samples. Median elapsed 122.096 vs 116.787 ms, ru_maxrss 13824 KiB both including process overhead. Timing variable, no stable win and no 20x/90% pass. Replacing a constant does not address node verification or interpreter footprint. Next compare native full decode with identical error semantics and measure fresh-process peak RSS.

## Reproduction

Use a scratch checkout on Linux, Python 3.12 with PyCryptodome, Lean 4.30, Rust 1.86 with wasm32-unknown-unknown std and Node with SIMD. No Python optimization. Use the pinned upstream proof module and receipts from benchmarks/README.md as PROOF and RECEIPTS. Do not commit generated frames or binaries.

```sh
set -eu
cp -r research/verification/wc20-r3 r3
(cd formal && export LEAN_PATH=. && for f in Retry History Serial; do lean -o "$f.olean" "$f.lean" || exit 1; done)
LEAN_PATH=formal lean -DwarningAsError=true -o r3/Transfer.olean r3/Transfer.lean
python3 r3/check.py "$PROOF" "$RECEIPTS"
python3 r3/bench.py "$PROOF"
rustc --target wasm32-unknown-unknown -Ctarget-feature=+simd128 -O --crate-type=cdylib r3/simd.rs -o compare.wasm
node r3/run.mjs
python3 r3/index.py
```

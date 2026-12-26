# Whitechain mainnet R5 | 2026-12-26 JST

Offline corpus and eight experiments. Independent prototype. [600-ID index](coverage.tsv) links 86 rows by topic, including all three children of related old parents. No individual resolution promoted. Do not add reused IDs or repeated samples to unique counts.

## Acquisition

Read-only public RPC at rpc.whitechain.io (observed chain ID 0x753), explorer.whitechain.io/api/v2 and ethereum-rpc.publicnode.com (chain ID 1). One latest proof returned -32603, no state found. Explicit heights succeeded. [Collector](collect.py) and [projection](project.py) describe the requests and selection. Do not rerun live collection to reproduce historical pages. Only the fixed projected data are needed. No keys, signing, broadcasts or paid endpoints. Raw end-user addresses, calldata, activity feeds and receipt bodies excluded. Heights and positions remain public linkable metadata. Restrict access to the private research project.

[Manifest](manifest.txt) gives name, top-level item count (anchors has four fields), base64 length excluding LF and SHA256 of uncompressed sorted JSON. Files use gzip then base64. RPC data are observations. Neither a matching explorer nor a reported finalized L1 header independently establishes consensus.

1. [blocks](blocks.b64) contains height, hash, parent, UTC timestamp, transaction count, gas used, base fee. 20 consecutive pages of 50 heights each. Mainnet 56229169–56230168, 02:20:42–02:37:21 UTC. 999 parent links, heights and increasing timestamps checked. Exactly one transaction per block. No high traffic inference. 100 matching RPC headers checked against explorer hash, gas and base fee. Only those 100 in this series have full header recomputation. 
2. [proofs](proofs.b64) has the last 100 consecutive headers and [active](active.b64) has 40 other headers bracketing the 20 paid transactions. Header transaction arrays removed. Fixed panel GasPriceOracle slot 0 and SequencerFeeVault balance/account. 140 different roots, 280 account and 140 storage paths verified, 420 paths in 280 RPC proof responses. No arbitrary wallet or high-cardinality claim.
3. [Pairs](pairs.log) and [active pairs](active.log). Every earlier-to-later pair per set decoded by Python and compared bytewise with original and optimized native Rust plus optimized scalar and SIMD128 WASM. Stable panel has one distinct answer across 100 different roots. 4950 pairs, 21972136 → 1087660 B (95.05%). Active panel has 36 distinct answers, 776 changes among 780 pairs. 3462738 → 687000 B (80.16%). The subset of 20 immediate before/after pairs changed every time, saving 87.10%. P packet only, source cache already populated. No headers, panel, initial download, server or transport costs. The 20 pairs are included in 780.
4. [LRU simulation](replay.log) uses one million uniform logical requests per capacity, same seed and 140 immutable historical keys. Miss counts 992816, 885043 and 140 for capacities 1, 16 and 140. Fixed finite working set explains near-total reuse at 140. No live RPC throughput claim.
5. [Offline resumption](replay.py) uses the same 2500 pairs four times. Valid cache 2500 successes, absent cache, wrong root and truncation each led to 2500 full packet recoveries. Source and target preloaded. Tests decode fallback only. No actual phone downtime or adversarial network duration.
6. [Fees](fees.b64) fields are block, transaction index, gas used, effective price, L1 fee and explorer total in base units. Positive-price observations from the SoulDrop contract transaction page, outside the quiet interval. Receipt transaction hash and height matched before projection. 20/20 totals reproduced by gas times price plus L1 fee, total 6813028186339728 wei. Not a prospective quote or general fee model.
7. [Anchors](anchors.b64) uses game indices 101–110, pinned L1 height 26711526, sequential five fields per record (timestamp, super root, local output, status, registry result). Recomputed ten local roots and singleton super roots against older L2 blocks. Game 110 was previously observed. No coverage of the newer 100-block proof segment. No independent L1 authentication, verified contract storage, withdrawal authority or additional finality claim. See [checks](check.log).
8. [Optimization](optimize.py) transforms R4 verify.rs blob 703da22205a583a42a7af523dd6f7cce2fd40ea7 into a separate experimental build. Each immutable cached node retains its digest. Restored bytes are hashed on changes. Every reference still checks the expected pointer. [Cache.lean](Cache.lean) proves immutable cache preservation and equality of cached and recomputed decisions over arbitrary finite single-node histories, charge decomposition and conditional recovery. [Fees.lean](Fees.lean) checks all 20 projected rows. Five Lean declarations, no sorry. Extraction, Rust memory behavior, RLP and wire parsing, chain trust and the complete binary are outside the proof.

## Performance and limits

[Quiet](bench.jsonl) and [active](active.jsonl) use seven rotated fresh processes per engine per condition. One full then chronological deltas, repeated from a full frame. Median elapsed ms from fork through exit including file I/O. Linux wait4 peak child RSS KiB. Same output checked after timing. Four negative cases per engine per set. Python uses R4 base.py. Rust baseline is the optimized release build of R4. R5 remains a prototype with R4 limited input profile and process abort on malformed input. Node includes its runtime.

|stream|Python|R4 Rust|R5 Rust|R5 scalar WASM|R5 SIMD|RSS Python/R4/R5|
|---|---:|---:|---:|---:|---:|---:|
|100 quiet|27.58|3.60|2.66|64.94|67.67|9856/1104/1108|
|100 × 10|86.65|27.76|15.87|90.67|91.85|9856/1088/1104|
|40 active|25.71|2.03|1.76|62.35|68.66|9984/1104/1104|
|40 × 10|59.65|11.48|8.99|78.00|76.74|10112/1104/1104|

[Paired simultaneous threshold](status.log) 0/28 vs Python, 0/28 vs R4. [Million-frame stream](long.log) is one sequential run per Rust variant, repeating 40 active frames 25000 times. Pipe input and output validation can cause backpressure. 27.647 s → 19.670 s (1.41x), 1140 → 1136 KiB. No stable RSS gain established.

[TypeScript alpha SDK](sdk.json) packed 100 quiet roots and checked eight selected single full packets per configuration. Median decode ms Python 30.57, Python plus Rust 32.50, plus scalar WASM 88.45, plus SIMD 91.65. Includes worker launch, no network. Optional engines are second checks, not standalone replacement. No SDK-wide acceleration shown.

## Reproduction

Run sh research/verification/wc20-r5/reproduce.sh in a disposable checkout with PROOF set to the absolute local Ethereum codec path (blob b28e0310840ffdfbaa4d28b703f58e7680ffce86). Requires cached R4 dependencies, Rust 1.86 and wasm32-unknown-unknown, Python 3.12/PyCryptodome, Node 24, Lean 4.30 and cc. SDK index.ts blob 91ee06c4609fcd6c8145e762ea34ceea3029a656, codec.py 38d006ff08afbbbb39b048993db8590fbc65562f. Individual stages were executed, combined wrapper syntax checked. Preserve this snapshot. Next evaluate broader address and storage variation, verify independent anchors, and test a persistent SDK worker including full I/O. No live collection in scheduled runs.

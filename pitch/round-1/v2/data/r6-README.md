# Whitechain mainnet R6 | 2026-12-26 JST

Read-only observations and offline SDK research. [Checks and hashes](audit.log) · [600-ID coverage](coverage.tsv) · [Batch worker](worker.py) · [TypeScript](batch.ts) · [Lean](Batch.lean). No transactions submitted or paid services used. No independent finality claim. Use only within this private project. Block positions remain linkable even without user addresses.

## Scope and provenance

- [Series](series.log) 56220169–56230168 inclusive, Dec 26 08:50:42–11:37:21 JST. 180 explorer pages joined to 1000 prior R5 summaries. 9999 parent links, increasing times, 10000 unique block hashes. 550 RPC headers recomputed and cross-checked with explorer gas, hash and base fee. Other summaries do not independently authenticate full headers. Only one block had multiple transactions.
- [Wide](sample.py) 450 heights at stride 21 from 56220639 through 56230068. Per height, four public contracts and 20 storage slots (8 gas price oracle, 8 SoulRegistry, 4 SoulDrop, plus SequencerFeeVault account). 10800 verified paths, including absence. Exactly two answer vectors. [Pair rows](pairs.json) are earlier-root count, full bytes, delta bytes, changed-answer count, non-improving count per destination. 101025 chronological pairs, 48509 with changed answers. 2539849944 → 44987675 B, 98.23% reduction. Python path validation and [native replay](native.log) match. Native input includes source acquisition frames and panel framing.
- [Mixed](mix.log) First attempted every twentieth paid record. Historical proof requests at older heights returned no state (e.g. 54820845). Final selection takes the 50 most recent distinct heights among these 1000 paid samples. Six contract accounts each, no slots, including two token contracts. All 50 answer vectors distinct. 1225 pairs, all changed. 13155530 → 1899909 B, 85.56% less. Python, Rust and scalar/SIMD WASM matched. This cohort is selected for activity. Not evidence for arbitrary wallets.
- 500 distinct roots in these two disjoint sets, 14 shared with R5. 7 distinct contract accounts, 2100 proof responses, 11100 paths. 102250 pairs with 49734 changed answers. No cross-cohort or same-root pair added. Byte savings concern target P packets with a complete source cache, excluding initial acquisition, panels, RPC overhead and retries.
- [Fees](charges.log) 1000 unique positive-price receipts at 995 heights, 20 previously seen. Only one in the 10000-block window. This separate historical sample uses explorer contract pages (510 SoulDrop, 71 SoulRegistry, 106 attributes, 115 token transactions) plus 198 top-level coin transfers. Deduplicate by transaction hash and cross-check height/hash with RPC before projection. Fields height, position, gas used, effective price, L1 fee, explorer total. All match gas × price + L1 fee in wei, not a price forecast or proof of sufficient funds. See [numeric Lean instances](Instances.lean).
- [Outputs](anchors.log) 90 new game indices 11–100 with 101–110 from R5, Ethereum block 26711526. Prior public endpoint returned 403. Ethereum dRPC was checked against chain 1 and known game 110, with batches limited to 3. Recomputed 100 distinct L2 execution headers, local outputs and singleton super roots for chain 1875 from 51440880 through 55718361. Older than the continuous interval. The underlying RPC claims, state commitments, disputes, maturity and L1 finality are not independently authenticated. The original header and contract selectors are in the R5 sources.
- Collection scripts are historical provenance, not a scheduled fetch. Source explorer.whitechain.io/api/v2, rpc.whitechain.io, eth.drpc.org. Raw private activity pages not republished. Compact projected inputs are canonical JSON (sorted keys, no whitespace), XZ then base64 split in lexicographic order. SHA256 of each uncompressed file in audit.log. Replaying projections cannot recheck raw transaction identifiers.

## SDK

Reference sdk/index.ts (91ee06c4609fcd6c8145e762ea34ceea3029a656) and sdk/codec.py (38d006ff08afbbbb39b048993db8590fbc65562f). Both use Node 24.24, Python 3.12 and the pinned proof codec. Compare alpha pack + decode (two worker launches per row) to the same checks in one worker per batch. Batch input capped at 64 rows and 16 MiB. Local stored RPC responses via createRpc, chain and repeated header checks, JSON input, verification, pack, decode, serialized output, Node and worker startup included. Byte-identical output required. Excludes network latency, independent finality and live phone recovery. Optional native second verification not enabled. This is a candidate separate entry point, not a production release.

[Main](perf.jsonl) · [Mixed](mixperf.jsonl) · [Chunked](chunk.jsonl). Six alternating trials per condition. Paired median speed ratios and peak RSS savings. RSS sampled about every 2 ms from Linux process tree, includes shared pages per process and may miss short peaks. Negative savings mean higher RSS.

| Sample | Rows per invocation | Speed | RSS savings |
|---|---:|---:|---:|
|R5 active|1 / 16 / 40|1.36 / 7.75 / 15.75×|0.48 / 4.95 / 5.36%|
|Wide|1 / 16 / 40|1.30 / 5.39 / 9.13×|0.64 / −2.06 / −7.46%|
|Mixed|1 / 16 / 50|1.26 / 6.95 / 15.08×|0.46 / 0.72 / −0.42%|
|R5 active, chunks of 8|40|9.46×|2.19%|
|Wide, chunks of 8|40|6.55×|2.64%|

0/66 simultaneous 20× and 90% savings. Main speed gain is process amortization. Wide batches can increase memory. Next compare streamed bounded output without retaining the full JSON array and a persistent native SDK against a persistent baseline.

## Research boundaries

Coverage routed by old parent and selected follow-up IDs, 68 related entries, no blanket promotion. WCQ-350 observed floor violations 0 in this sample. WCQ-405 reinserted 5000, 589 and 100 missing rows from the complete local reference (synthetic, not live recovery). WCQ-410 results by cohort above. WCQ-415 reproduced 420 same-root changes on two four-account panels outside the pair total. WCQ-355 still lacks sender pre-state. [Scope](Scope.lean) and Batch.lean include twelve declarations, with ten additional finite receipt checks. The fail-closed batch model proves concatenation and success conditions for a pure checker, assuming identical row semantics. It does not prove Python, TypeScript, native binaries or the RPC transport correct. The ten receipt checks are computed from the saved numbers.

## Offline reproduction

In a disposable checkout create sibling directories r4, r5 and r6 from research/verification/wc20-r4, wc20-r5 and wc20-r6. Copy research/wc2 to wc2. Keep sdk/ and research/questions.tsv in place. Use R5 build instructions for fast/target/release/reader, fast/w±simd128.wasm and benchmarks/replay/proof.py. Set Lean 4.30 on PATH. Run the following only with cached prerequisites, normal Python assertions enabled. Benchmarks take several minutes.

```sh
set -eu
ulimit -c 0
python3 r6/audit.py
python3 r6/pairs.py
python3 r6/native.py
python3 r6/mixcheck.py
python3 r6/instances.py | cmp - r6/Instances.lean
(cd r6 && lean -DwarningAsError=true -o Batch.olean Batch.lean && LEAN_PATH=. lean -DwarningAsError=true Instances.lean && lean -DwarningAsError=true Scope.lean)
PYTHONPATH=r6 python3 -c 'from data import *;print(json.dumps(load("roots")[:2]))' | node r6/test.ts faults
python3 r6/perf.py
python3 r6/mixperf.py
python3 r6/chunk.py
```

The four fault controls check empty batch, wrong root in the second row, duplicate panel and altered balance. Never count repeats or prior game observations as new evidence.

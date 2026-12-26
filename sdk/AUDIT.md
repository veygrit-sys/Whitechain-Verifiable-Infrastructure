# SDK alpha evidence — 2026-12-26

## Source integrity

Read the latest Whitechain README/roadmap, R2/R3/R4, WCQ-301–600, Ethereum compression/recovery and integration README plus pinned BNB code. The newer Whitechain research head is ea7f4a7b6d4f3102dbb63ae63705223c954f9ccf. Ethereum private specialist code is not vendored; the BNB adapter belongs to the fixed integration snapshot b55ed7481a25af7149fcc1c10c7b454f26639528. No claim of reviewing every commit or every research item.

All actual sources and fixture bodies were checked against Git blob hashes before execution. Exact paths and hashes:

| Input | SHA-1 Git blob |
| --- | --- |
| Ethereum proof.py | b28e0310840ffdfbaa4d28b703f58e7680ffce86 |
| Ethereum wallet/recovery.mjs | c1199c78218bf912dfd36a1336e1059fb1a9ab9a |
| BNB bnb-integration/sdk.ts | c2aee63ddc464de78a5e39174786fc9477da7b46 |
| Mainnet receipt | e43e45f1569a177bcbefbbec2849ff35e7ff651f |
| Testnet latest proof receipt | 033ab8c02b55047e799f1800203861cb60ce6aa5 |
| R4 reader.rs | 78ceac76d19421dee09a50410451dec86e95ae17 |
| R4 verify.rs | 703da22205a583a42a7af523dd6f7cce2fd40ea7 |
| R4 Cargo.toml | e12d62cabdfd99535ac514e16b3bc9a8b1ef9954 |
| R4 Cargo.lock | 1d87f7ae185f7aec74683b1920d2c3347bf24129 |
| R4 wasm.mjs | 79de46caa4520aa6c83d859311254a6cd08cbe47 |
| R4 meter.c | fe2c01b1293a030149bdbcf2866c0a5f504aaebd |

Existing R4 reader uses assertion failures for invalid frames and limited byte-string child profile. Do not wrap it as a durable server or enable speculative cache delta across networks. SDK isolates it in a subprocess and first uses the pinned Python validator. Rust and WASM were built on the preinstalled, offline Rust 1.86.0 toolchain, Node 24.24.0, Python 3.12.16 and C compiler, on Linux. No cost-generating request. Existing Lean claims remain abstract, not rerun or elevated.

## Executed checks

- 12 Node test groups pass: saved mainnet/testnet RPC replay + Python/Rust/WASM/SIMD outputs; all 15 nonempty mainnet subsets Python/Rust; root/panel binding; malformed packet; values, address and proof corruption; limits; chain mismatch, invalid response, offline transport, changed block; upstream recovery cache/fallback/stale and lack of trust; HTTPS mock guard. These are group counts, not unique real observations.
- Direct R4 native negative controls: all 12 engine-case pairs (Rust/WASM/SIMD × wrong root/panel, truncation, trailing) nonzero exit and zero output, in controlled local subprocesses. No general malformed-input fuzzing or independent audit.
- Example prints root-verified, 4 accounts, 8346 packet bytes plus 204 bytes panel. No new RPC observation, no actual authenticated checkpoint.
- Existing mainnet archive: 4 accounts, 7 paths, 8550 vs 10735 B shared vs separate P including panels, **20.35% reduction**. Testnet: 1 account/1 path, 2154 vs 2154 B, **0%**. No claim for new accounts, transport headers, privacy, or held-out samples.

## Engine-only performance (new execution)

Same input frames, same answer bytes; 8 rotated trials per engine/condition, 64 processes total. R4 C meter measures native process wall time including startup and file I/O plus wait4 peak RSS. P packing, RPC, network, external answer comparison excluded. Exactly two archived roots; repeat 100 is same two frames repeatedly, not 200 distinct observations. Python reference (not optimized Rust competitor) imports Python codec and SDK audit wrapper; startup dominates small case. Separate prior fork/posix_spawn trial logs retained but not used for accepted RSS due to inherited Python launcher memory floor. No selection of best individual run. Raw results: [benchmark.json](evidence/benchmark.json).

| Condition | Python p50 ms | Rust p50 ms | Rust speed ratio | Python/Rust median RSS KiB | RSS reduction | WASM/SIMD p50 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 saved packets | 41.139 | 1.088 | 37.82× | 14720/1094 | 92.57% | 57.591 / 60.446 |
| same ×100 | 59.079 | 9.995 | 5.91× | 14720/1106 | 92.49% | 73.826 / 76.650 |

New results are **decoder-only** in this execution; earlier R4 benchmark uses a different Python harness. No claim of beating an optimized competitor or guaranteeing these ratios in the SDK. No generalization from median pairs to every paired trial.

## SDK path performance

Two full saved packets per sample; 8 rotated samples per engine. Python worker always verifies; optional native/WASM subprocess independently confirms identical byte outputs. Includes subprocess startup, JSON and packet I/O; excludes RPC, packing and outside equality check. [sdk-benchmark.json](evidence/sdk-benchmark.json).

| Engine | p50 ms | p95 ms |
| --- | ---: | ---: |
| Python only | 59.452 | 77.400 |
| Python + Rust | 65.084 | 71.267 |
| Python + WASM | 176.355 | 221.188 |
| Python + SIMD | 181.469 | 185.964 |

Native engine acceleration does not carry through to this redundant verification architecture. SDK end-to-end acceleration is **not achieved**. Target a single hardened native verifier, bounded typed error handling, persistent worker isolation, arbitrary slots and inline children, independent Whitechain L1/L2 anchoring, same-network cross-root proofs and authenticated durable recovery. Independent native baseline comparison, network latency, p95 at scale, static TypeScript typecheck, full error handling, fuzzing and third-party review remain open.

No chain transaction, paid service, external submission, public release or modification to existing automation. The SDK is an additive alpha; no prior research data or source files changed.

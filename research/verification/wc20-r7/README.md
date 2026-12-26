# Whitechain R7 · 2026-12-26 JST

Private research replay, no paid services or transactions. [Audit](audit.log) · [600 ID ledger](coverage.tsv) · [Native entry](native.rs) · [Consensus](consensus.py) · [Contract evidence](l1.py). Keep the saved public chain samples private. They can identify activity by block and address.

## Offline SDK

One Rust process (8 resident workers, one queued request and response per lane) reads NDJSON and flushes ordered responses. Each worker keeps 128 byte-checked digest entries, never an authorization decision. Account and storage paths, chain 1875, before/after header equality, requested panel, values, packet generation and two decodes are checked. A malformed complete record returns an error, framing failure terminates. Limit 2 MiB per line including LF. This is a research binary with assertion unwinding. Do not use as a production RPC service. The supplied header root is a trust boundary. The binary consumes normalized observations, omitting RPC envelope parsing and transport. R6 replays those envelopes locally in createRpc and runs its batch worker every 40 records. This comparison includes different runtime and process lifecycles and parallelism. Neither a live-network speedup nor a matched-thread kernel comparison follows. No online acquisition, consensus work, delta restoration, durable cache, retries or WAN delay in the timed path.

[Primary trials](results.jsonl) and [shuffle](shuffle.jsonl) compare identical files, output objects including packet bytes checked after timing. Six alternating paired runs per condition. Linux fork through exit includes startup, input, output and flush. Trial triples give elapsed ms, peak estimate KiB and wait4 KiB. Estimate is max of wait4 and process tree RSS snapshots including meter at roughly 2 ms intervals. Shared pages can count repeatedly and short peaks can be missed. No claim about private memory. Representative results below show median speed, minimum speed, minimum RSS reduction and joint count.

| Workload | n | median | min | min RSS cut | joint |
|---|---:|---:|---:|---:|---:|
| R5 active |1000|21.82×|20.59×|94.88%|6/6|
| R6 mixed |1000|20.81×|19.93×|94.28%|5/6|
| R6 wide |1000|23.22×|21.26×|94.89%|6/6|
| All shuffled |540|24.78×|19.23×|94.18%|5/6|

Active uses 40 observations bracketing transactions. Mixed has 50 different answer vectors from six contracts. Wide has 450 observations of four contracts with 20 slots but only two answer vectors. Each 1000-row run cycles the panel. Shuffle uses all 540 unique serialized requests once per trial, without asserting 540 different roots. See [R6](../wc20-r6/README.md) for sampling. Overall 55/60 with 60/60 RSS passes including 18 startup-sensitive singletons. Lowest speed 18.28× on wide 40. [Secondary libdeflate build](fast.py) changes both inflates, checks full consumption and bounds. [Separate run](extra.jsonl) had 38/42 joint and 42/42 RSS, mixed 1000 minimum 20.79× but active 1000 minimum 19.17× and shuffled minimum 18.53×. Retain primary. No selection across workloads. Neither build meets stability. Next compare long-lived R6 workers, equal envelope processing and CPU budgets, larger unseen cohorts, latency tails and per-stage allocation costs.

## Ethereum

Two public REST sources ethereum-beacon-api.publicnode.com and lodestar-mainnet.chainsafe.io agreed on beacon headers/15941697 and the two light_client/updates responses for start_period 1946 and 1947 with count 1 under /eth/v1/beacon/ (sorted JSON, case folded). The saved [checkpoint](checkpoint.txt) is a fixture. Production requires a separately authenticated recent checkpoint. Two endpoints may share infrastructure. [Single transition](consensus.log) checks the trusted header root, next committee branch 87, Fulu domain, 509 of 512 participation, BLS aggregate signature, finality branch 169 and execution branches 25. Attested slot 15949888, signature 15949889, finalized 15949824. Four witness mutations and a separate zero checkpoint rejected. This is a fixed witness, not a continuously syncing client. Reference [Ethereum consensus specs](https://github.com/ethereum/consensus-specs).

[100 unique account paths and code hashes](l1.log) from eth-mainnet.public.blastapi.io checked against the resulting execution state root at 26709042, earlier than R6 block 26711526. Compared byte slices [118,150) and [186,259) of 301-byte code against recomputed claims and payloads for R6 older L2 headers. Two wrong roots rejected. No factory membership, game selection, maturity, dispute resolution, withdrawal eligibility, full L2 derivation or finality of the separate 10k series inferred. Historical fetch.py is provenance only. No automated fetching.

## Correspondence

[Stream](Stream.lean) proves digest preservation with arbitrary index collisions given a valid table, plus FIFO reconstruction and uniqueness for positive lane counts. Model unused slots as empty bytes with digest h(empty), observationally invisible since only 64–576 byte entries can hit. [Replay](Replay.lean) proves the accepted canonical trace implies equal lengths and every indexed response. [Executed](replay.log) on primary 1 and 8 workers and secondary 8 workers against R6, including a negative permutation. Python canonicalization and IO are trusted. [Fault tests](faults.log) interleave 540 invalid records in 12 classes with 540 successes per worker configuration, plus framing rejection. No universal Rust refinement, parser equivalence, liveness, FFI or compiler proof.

[45 individual models](Individual.lean) check arithmetic, counterexamples and implications. For example q303 covers minimal groups for positive capacity, q356 the optimal sorted integer spread, q568 page rounding and q597 a necessary serial fraction bound. Counting formulas such as q309 still require derivation from domain semantics. 9 more evidence links and 546 inherited rows. No blanket closure, new theorem or originality claim. Preserve original question IDs.

## Offline reproduction

In a disposable repo checkout keep sdk, research/questions.tsv and copy from veygrit-sys/Ethereum-State-Proof-Compression revision 32964e1600b2d7500e137b939d75d820406e184b preserving the relative path benchmarks/replay/proof.py (Git blob b28e0310840ffdfbaa4d28b703f58e7680ffce86). Use cached dependencies only. Linux LP64, 4 KiB pages, Rust 1.86, zlib, libdeflate.so.0 for secondary, Python 3.12 with assertions enabled and pyblst 0.3.15, Node 24.24, Lean 4.30.

```sh
set -eu
for n in 4 5 6 7; do cp -r research/verification/wc20-r$n r$n; done
cp -r research/wc2 wc2
cc -O2 r4/meter.c -o meter
(cd r7 && RUSTFLAGS="-Ctarget-cpu=native" cargo build --release --locked --offline --bin native)
python3 r7/fast.py
python3 r7/consensus.py "$(cat r7/checkpoint.txt)"
python3 r7/l1.py "$(cat r7/checkpoint.txt)"
python3 r7/audit.py
python3 r7/faults.py
python3 r7/replay.py
python3 r7/finalbench.py > main-new.jsonl
python3 r7/shuffle.py > shuffle-new.jsonl
python3 r7/extra.py > secondary-new.log
```

Audit recomputes ratios from archived trials. Secondary log starts with three fault summary lines before JSONL. Keep new runs separate.

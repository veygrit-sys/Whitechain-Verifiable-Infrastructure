# R8 · Sparse 160-bit routing and account scale · 2026-12-26 JST

Read-only local synthetic research. No keys, transactions, chain writes, network requests or paid services. [Whitechain](https://docs.whitechain.io/learn/introduction) is EVM compatible. [Address format](https://ethereum.org/developers/docs/accounts/) uses 20 bytes. The 2^160 possible byte strings include special addresses and contracts. This is a namespace bound. It says nothing about the number of active wallets or reachable independently controlled accounts.

## Two separate scale tests

[State fixture](scale.rs) · [timings](scale.log) · [cross-checks](cross.log). One trial per size on Linux, eight worker threads. Time includes generating deterministic addresses, partitioning by first Keccak byte to disk, computing a single Ethereum-style account trie root for each size, rebuilding each partition and checking every path via the R7 Walk implementation against that root. Account values include nonce 1, balance ID+1, empty storage and empty code. For each size the smaller fixture is a prefix of the larger ID set. Counts are not additive.

| Accounts | Total seconds including process | Peak RSS MiB | Bucket file payload GB |
|---:|---:|---:|---:|
| 10,000 |0.026|2.72|0.0004|
| 100,000 |0.175|3.80|0.004|
| 1,000,000 |1.461|15.70|0.04|
| 10,000,000 |15.922|133.12|0.4|
| 100,000,000 |169.601|1308.24|4.0|

No request transport, JSON or compression in this kernel. Self-generated expected values and shared hash implementation. At each size only the first two trie leaves per bucket (512 accounts, eight panels) went through both R6 Python/TS and R7 native SDK packet paths using a synthetic header. Exact output comparison, four invalid panels rejected and successful recovery. No external finality. The fixture assumes 2–500000 distinct keys per bucket and stops at 100M. A bucket is loaded before its size check. Do not use this generator for untrusted inputs. The disk index below accepts arbitrary binary addresses independently.

[External sort](index.rs) receives raw 20-byte addresses on stdin for a single immutable snapshot, outputs deduplicated sorted keys. 250k chunks, merge fan-in 32. Snapshot provides exact binary lookup and callback panels up to 64. Caller must persist the next offset only after sink success and bind it to chain, block hash, state root and index identity. Simulated interruption in the same process, no crash durability guarantee. [10M](index.log) and [100M](index100.log) reversed synthetic keys plus one duplicate each. 100M built in 25.214 s, 10.61 MiB process RSS, 2 GB output; read and tested 1,562,500 panels in 2.077 s including restart at 50M. These measure key handling only. Source process, OS page cache and disk usage excluded from RSS. [Full-width comparison](edge.log) includes all-zero and all-one keys plus 160 binary boundaries. Separate production deployment requires snapshot authentication and durable publication.

## Growing the index

Four paired runs per case, alternating order. Full baseline rebuilds the existing 10M keys and 100k incoming keys through the same generic external sorter. Timings include input reads and writing outputs. Equality checks after timing. Shared-host measurements include concurrent scale tests. No general speed guarantee.

| Workload | Median paired speed vs full | Deferred work |
|---|---:|---|
| [Disjoint tail](grow.log) |107.96×|two immutable ranges and a manifest, no physical merge|
| [Interleaved](mixed.log) |2.68×|merged file already written|
| [Interleaved delta](overlay.log) |24.76×|separate run of 90k new keys after 10k duplicates|
| Same delta plus full merge |2.87×|single materialized file|

Disjoint add requires trusted sorted immutable inputs, no overlap. Interleaved data is deterministic and spread across the full base. The delta scan skips unchanged blocks but can still read the entire base. A later query must consult both runs until compaction. No deletes, balance updates or state root maintenance in these index tests. They give no SDK-wide 20× claim.

## Next limits

[Prefix planner](space.py) tests every depth 0–160 and uses integer 2^160 solely as a right-exclusive sentinel. Only nonempty ranges are allocated. Reference planner assumes sorted unique input resident in memory. Tested sparse and concentrated keys, 100k each. [Lean](Capacity.lean) checks 13 model lemmas including interval partition, resume, overlay membership and batch counts. No Rust equivalence claim.

1. Repeat 100M with independent fixtures, narrow RSS budgets, concurrent writes and crash recovery. Keep physical shards below 10M and split hot ranges before rebalancing.
2. For 1B test a separate multi-shard manifest with local bounded offsets, checkpointed per-shard roots and atomic split cutover. Budget at least 20 GB for raw keys and 40 GB for the current fixture partition files alone. No 1B run reported.
3. For 10B and beyond stream recursive partitions, validate skew and migrate changed ranges only. Do not allocate all prefixes. Measure read amplification and compaction debt under random updates, compare a sorted-merge baseline. Sparse coverage of 2^160 does not require enumerating 2^160 entries.

## Reproduction

Use a fresh disposable R7 checkout as described in [R7](../wc20-r7/README.md), cached tools and dependencies only. Copy this directory to r8 beside r7. Rust 1.86, Python 3.12 assertions on, Node 24, Lean 4.30. Allow at least 16 GB free scratch space and 256 open bucket files plus process descriptors. Do not execute large trials on a schedule without resource checks.

```sh
cc -O2 r4/meter.c -o meter
bash r8/build.sh
bash r8/run.sh
bash r8/index.sh >r8/index.log 2>&1
bash r8/extended.sh
```

The meter outputs elapsed milliseconds followed by peak KiB. The partial key rejection in index.log is an expected negative control. Preserve the unique output directory requirement. Synthetic bulk files are regenerable and excluded from Git.

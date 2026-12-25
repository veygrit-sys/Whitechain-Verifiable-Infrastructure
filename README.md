# Whitechain Verifiable Infrastructure

Independent research and development of a lightweight, verifiable infrastructure SDK for Whitechain, an Ethereum L2 built on the OP Stack. This project is not an official Whitechain or WhiteBIT product.

## Objective

Deliver a reusable Rust/WASM/TypeScript verification SDK and reproducible benchmarks for state proofs, Ethereum settlement, bridge status, wallet recovery and payment reconciliation. The project builds on existing Ethereum research instead of duplicating its source of truth.

**Status:** research initialization. No Whitechain-specific SDK, adoption, performance result or independent finality proof is claimed by this repository yet.

## Research roadmap

See [research/ROADMAP.md](research/ROADMAP.md) for priority questions, candidate lemmas, acceptance conditions and the planned 300-question catalog. Candidates are not solved or novel until checked.

## Upstream research

- [Ethereum-State-Proof-Compression](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression): proof encoding, historical reuse, baseline comparisons.
- [Ethereum-Light-Wallet-Infrastructure](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure): reproducibility, wallet SDK integration, BNB adapters.
- [Mathematical-Knowledge-Base](https://github.com/veygrit-sys/Mathematical-Knowledge-Base): duplicate and equivalence screening.

These are existing research references, not claims that their Ethereum measurements transfer to Whitechain. Pin source commits and check licenses and permissions before importing code or data.

## Evaluation targets

- 20x end-to-end throughput and 90% lower peak RSS are stretch targets, not measured results.
- Measure communication bytes, round trips and cold/warm latency separately; target up to 90% communication reduction where the workload permits.
- Compare 1,000 / 10,000 / 100,000 / 1,000,000 workloads; distinguish genuine distinct chain observations, deterministic replay and synthetic rows.
- Compare equivalent workloads, security guarantees, output formats, hardware and resource limits against maintained reference implementations.
- Preserve failures, counterexamples, p50/p95, raw measurements and reproducibility instructions.

## Funding roadmap (proposed)

The [Whitechain Builders Program](https://whitechain.io/builders) lists up to $300,000 per eligible team, milestone-based. Proposed allocation: $80,000 for validated existing work plus Whitechain integration, $120,000 for SDK and research delivery, $100,000 for deployment, independent review and adoption. Eligibility, treatment of prior work, funding terms and awards depend on program approval. No application or award is claimed.

## Research safeguards

Read-only public RPC, permitted rate limits, locally cached public fixtures, local simulations and testnet faucet use only. No paid services or live-value transactions in pre-grant research. Do not publish private data, credentials or unsupported claims. An RPC-reported root is not independently authenticated consensus. An incomplete historical migration snapshot cannot prove global asset continuity.

## Official references

- [Whitechain developer docs](https://docs.whitechain.io/)
- [Whitechain OP Stack migration](https://whitechain.io/blog/whitechain-migrates-to-op-stack)
- [Canonical bridge](https://docs.whitechain.io/build/bridge/bridge-assets)
- [Network fees](https://docs.whitechain.io/learn/network/network-fees)

The current repository is private. External reviewers will need authorized access or a separately approved shareable release.

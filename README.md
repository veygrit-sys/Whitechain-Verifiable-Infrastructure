# Whitechain Verifiable Infrastructure

**[Try the offline recovery demo · 日本語の手順あり](Resume.MD)**

From the repository root, run the SQLite crash-and-retry test with Python 3.12. No keys, funds or package installation required.

```sh
python3 benchmarks/resume_demo.py
```

All three cases should end with a balance of **6** and **one payment**. With Node.js 24, run `node sdk/resume.ts` for a separate [mock SDK check](Resume.MD#try-the-whitechain-sdk-offline).

[R8 sparse 160-bit address routing and synthetic 100M-account trials](research/verification/wc20-r8/README.md). All fixture paths checked with the R7 walker, 512 SDK cross-checks per size. Growth tests separate deferred merges from fully materialized output.

[R7 resident Rust SDK and conditional Ethereum checkpoint verification](research/verification/wc20-r7/README.md) · [600 IDs](research/verification/wc20-r7/coverage.tsv). Primary offline joint target 55/60, secondary 38/42. Stability and full implementation proof remain open. A checkpoint-based Ethereum witness binds 100 earlier claims to deployed code, with game eligibility still unverified.

[R6 mainnet expansion and batch SDK](research/verification/wc20-r6/README.md) · [600-ID evidence routing](research/verification/wc20-r6/coverage.tsv). 10,000 linked summaries, 11,100 proof paths, 102,250 same-panel pairs, 1,000 paid receipts and 100 older outputs across separate cohorts. No independent L1 authentication. Joint 20×/90% target unmet in all 66 paired offline SDK trials.

[Round 1 v4, Japanese and English PDF and PowerPoint](pitch/round-1/v4/README.md) includes R7 offline evidence, R8 synthetic scale tests and the proposed post-award infrastructure review. [Previous edition](pitch/round-1/v3/README.md).

[R5 mainnet corpus, measurements and limits](research/verification/wc20-r5/README.md) · [600-ID coverage](research/verification/wc20-r5/coverage.tsv). 1,000 linked mainnet block summaries, 140 proof-bearing roots across two cohorts, 5,730 within-cohort pairs. No independent L1 finality or joint 20x/90% result.

[Private SDK alpha 0.1.0-alpha.1 — setup, tested engines and limits](sdk/README.md) · [Fresh validation and raw measurements](sdk/AUDIT.md). No production or independent finality claim.

[Whitechain-specific follow-up and verification limits](research/wc2/README.md) · [WCQ-301–600](research/wc2/additional.tsv) · [Original WCQ-001–300](research/questions.tsv). The 600 entries are research tasks. Shared results count once. The new timing experiment covers in-memory account lookup only.

Independent research and development of a lightweight, verifiable infrastructure SDK for Whitechain, an Ethereum L2 built on the OP Stack. This project is not an official Whitechain or WhiteBIT product.

[Round 2 evidence and reproduction](research/verification/wc20-r2/README.md) · [All 300 tasks and review boundaries](research/verification/wc20-r2/audit.tsv) · [Lean corrections](research/verification/wc20-r2/Bounds.lean) (2026-12-26). Four archived accounts, all 15 nonempty subsets. Shared packets including request panels saved 20.35% vs separate packets on the four-account set. Independent settlement remains unverified. The migration claim WCC-011 requires per-account preservation or another conservation proof. WCC-039 requires divisibility for individual exact downscaling.

## Objective

Deliver a reusable Rust/WASM/TypeScript verification SDK and reproducible benchmarks for state proofs, Ethereum settlement, bridge status, wallet recovery and payment reconciliation. The project builds on existing Ethereum research instead of duplicating its source of truth.

**Status:** first evidence round completed (2026-12-26). Saved public RPC state proofs (7 mainnet + 1 testnet paths) were replayed; two provider-reported singleton super roots were recomputed. Twenty abstract Lean lemmas compiled. A synthetic one-million-row 256-bit addition benchmark agreed across Rust, C++ and a Python oracle. No independent L1 consensus proof, production SDK, real user adoption, or 20x/90% end-to-end result is claimed.

## Research roadmap

[Eight continuous improvement workstreams](research/continuous-improvement.md) · [Status ledger](research/continuous-improvement.tsv). The existing hourly research slot reviews all eight and advances eligible unfinished work. Initial states are based on archived evidence, not a new benchmark. Official-equivalent comparison, stable joint 20×/90% performance, independent finality, full implementation correspondence, dependency reduction, reproducibility and novelty review remain open or limited. New hourly research is offline-only with authorized saved fixtures and synthetic data; no live RPC, paid services, real funds, extra scheduled jobs or public disclosure. Every verified improvement or regression links its evidence and next action.

See [research/ROADMAP.md](research/ROADMAP.md) for priority questions, candidate lemmas, acceptance conditions and the planned 300-question catalog. Candidates are not solved or novel until checked.

- [100 hypotheses/design propositions](research/conjectures.tsv) and [300 associated work packages](research/questions.tsv) (theory, counterexamples, verification).
- [Screening and semantic grouping](research/REVIEW.md) and [20-area evidence ledger](research/PROGRESS.tsv).
- [Lean core](formal/Core.lean) and [actual axiom log](formal/lean.log).
- [Reproducible evidence and limitations](benchmarks/README.md), [saved RPC replay results](benchmarks/replay-results.json), [synthetic native arithmetic](benchmarks/native/results.json).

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

## Research safeguards

Read-only public RPC, permitted rate limits, locally cached public fixtures, local simulations and testnet faucet use only. No paid services or live-value transactions during research. Do not publish private data, credentials or unsupported claims. An RPC-reported root is not independently authenticated consensus. An incomplete historical migration snapshot cannot prove global asset continuity.

## Official references

- [Whitechain developer docs](https://docs.whitechain.io/)
- [Whitechain OP Stack migration](https://whitechain.io/blog/whitechain-migrates-to-op-stack)
- [Canonical bridge](https://docs.whitechain.io/build/bridge/bridge-assets)
- [Network fees](https://docs.whitechain.io/learn/network/network-fees)

The current repository is private. External reviewers will need authorized access or a separately approved shareable release.

### 2026-12-27 offline validation

The [validated recovery run](research/improvement-runs/20261227-0050-CI07/README.md) records the three interruption cases, the mock SDK replay and WCQ-355's interim-credit boundary. See the [improvement ledger](research/continuous-improvement.tsv) for scopes and follow-up.

CI05の行照合とバイト照合、およびWCQ-420の通貨別候補境界を再検算した。[2026-12-27の検証](research/improvement-runs/20261227-0150-CI05/README.md)

WCQ-455の配送期限について、時計誤差の確定後に開始を決める条件をLeanと合成列挙で照合した。[検証](research/improvement-runs/20261227-0250-CI05/README.md)

WCQ-494は四段の切捨て上限を厳密算術で検算し、限定した整数倍率のLean補題を確認した。[検証](research/improvement-runs/20261227-0350-CI05/README.md)

WCQ-410で疎・密の三段編集を全走査対照と照合。差分生成の実測と限定Lean宣言を保存した。[検証](research/improvement-runs/20261227-0450-CI05/README.md)

WCQ-355で途中入金のある二資産費用の判定を比較し、逐次検査と合算による誤判定を分けて記録した。[検証](research/improvement-runs/20261227-0550-CI05/README.md)

WCQ-420で公約数による部分和照合の縮約を比較し、候補棄却の多い条件と公約数1での退行を分けて記録した。[検証](research/improvement-runs/20261227-0650-CI05/README.md)

- [2026-12-27 07:50 JST · WCQ-455 共通時計誤差の合成検査](research/improvement-runs/20261227-0750-CI05/README.md)。

- [2026-12-27 · WCQ-494 第一段の有限格子と丸め差](research/improvement-runs/20261227-0850-CI05/README.md)。

- [2026-12-27 · WCQ-355 確定返金と二層費用](research/improvement-runs/20261227-0950-CI05/README.md)。

- [2026-12-27 · WCQ-420 同額明細の件数照合](research/improvement-runs/20261227-1050-CI05/README.md)。

# Research roadmap / 研究計画

The original 20 items remain active; see [progress](PROGRESS.tsv) for partial evidence. No parent item is fully solved. First reproduce upstream evidence, then run Mathematical-Knowledge-Base/integrated/scan.py; record possible matches, assumptions, forward/reverse reductions and counterexamples. No novelty claim without prior-art review.

## Priority questions

| ID | Research question | Priority |
|---|---|---|
| WC-001 | Verify EIP-1186 account and storage proofs against an explicitly identified Whitechain state root, including exclusion. | S |
| WC-002 | Authenticate the L1 settlement anchor from an Ethereum light-client checkpoint; distinguish RPC, L2 inclusion, consensus finality and bridge eligibility. | S |
| WC-003 | Define an auditable correspondence between available pre-migration and post-migration states, with explicit exceptions and coverage. | S |
| WC-004 | Verify WBT balances independently against authenticated state, with exact 256-bit quantities. | S |
| WC-005 | Minimize RPC bytes and round trips with equivalent proof semantics. | S |
| WC-006 | Encode multi-account proofs without duplicate node payloads, preserving verification. | S |
| WC-007 | Restore an offline wallet with authenticated differential sync and expiry. | S |
| WC-008 | Reconcile canonical bridge asset/message states across L1/L2 accounting boundaries. | S |
| WC-009 | Verify withdrawal state and eligibility without bypassing challenge or maturity periods. | S |
| WC-010 | Establish idempotent settlement and no-double-acceptance in a local transactional ledger. | S |
| WC-011 | Parallelize independent WBT payment reconciliation while preserving serial-equivalent outputs. | A |
| WC-012 | Estimate WBT L2 execution and L1 data fees; measure prediction error. | A |
| WC-013 | Evaluate x402 compatibility using local/testnet fixtures and supported protocols; do not assume facilitator support. | A |
| WC-014 | Investigate current WB Soul compatibility and authorized attribute verification. | A |
| WC-015 | Benchmark account and deposit/withdrawal reconciliation on public fixtures and synthetic scale. | A |
| WC-016 | Specify selective disclosure of asset predicates without implying exchange-wide proof of solvency. | A |
| WC-017 | Recover safely after RPC failures, stale responses and reorgs in local tests. | A |
| WC-018 | Formalize SDK and contract invariants in controlled tests. | A |
| WC-019 | Compare Rust/C++/WASM kernels under matched inputs and outputs. | S |
| WC-020 | Formalize verification/ledger core in Lean and check implementation refinement boundaries. | S |

## Candidate lemmas and theorems (not established)

1. Shared-path preservation: if the canonical node encoding is preserved, merge identical content-addressed nodes without changing each reconstructed path.
2. Compression equivalence: for valid inputs under pinned codec limits, decode(encode(proof)) is semantically equivalent to proof.
3. Information lower bound: determine a communication lower bound under a defined query distribution, side information and verification model.
4. Delta reconstruction: given an authenticated base and complete authenticated update, reconstruct the specified target state and verify its root.
5. Finality propagation: define sufficient conditions for deriving a settlement claim from authenticated L1 evidence and the configured OP Stack rules.
6. Migration continuity: under a documented complete mapping and exception list, prove preserved fields match; partial coverage implies only sampled continuity.
7. Asset conservation: reconcile supply changes with explicitly modeled issuance, burns, fees and bridge inflight liabilities.
8. Commutativity of independent ledger transitions under disjoint read/write sets or a proved alternative condition.
9. No double acceptance under atomic unique consumption and correct rollback/recovery assumptions.
10. Cache invalidation under root, chain ID, configuration version and freshness changes.
11. Offline convergence for finite updates with authenticated anchors, complete delivery and a stated chain-selection rule.
12. Proof split/composition: independent verified subproofs under a common authenticated anchor imply their conjunction.
13. Integer equivalence under defined 256-bit arithmetic semantics, overflow handling and serialization.
14. Streaming space complexity: bound auxiliary memory under explicit input ordering, buffers and node lifetime assumptions.
15. Settlement acceptance policy: only permit the claim supported by the observed finality tier, expiry and policy.
16. Revocation propagation under bounded staleness and authenticated updates.
17. Cross-domain proof adaptation under explicit chain/context separation; no universal equivalence assumed.
18. Joint communication/computation objective under declared cost weights and feasible encodings.
19. Withdrawal state transitions for a fixed valid dispute game; explicitly handle invalidation and re-proving.
20. Composition of independently verified predicates with consistent anchors and trust assumptions.

## Registered candidate catalog (2026-12-26)

[100 candidate propositions](conjectures.tsv) across the 20 parent areas (five per area). [300 linked work packages](questions.tsv), three per proposition: theory, counterexample, verification. Each parent has 15 tasks. This replaces the provisional unequal allocation. See [initial screening](REVIEW.md); not 300 independent mathematical questions or 100 novel conjectures. Do not mark a parent solved from partial evidence.

## First evidence gates

1. Pin upstream commits and record earlier test evidence; verify redistribution permission.
2. Obtain permitted public Whitechain mainnet/testnet fixtures, chain configuration, block hashes and state roots. Record data availability gaps. Distinguish independent authentication from provider-reported values.
3. Reproduce proof inclusion/exclusion with an independent reference verifier. Reject wrong-root, wrong-chain and malformed fixtures in local tests.
4. Check migration snapshot availability before global claims; otherwise report sample coverage only.
5. Compare compression to raw, gzip and an optimized deduplicated reference, not only an intentionally inefficient baseline. Separate cold and warm paths; include parsing/serialization, peak RSS and actual bytes where feasible.
6. Scale locally to one million distinct inputs or clearly labeled replays; no high-volume public RPC load.
7. Formalize selected lemmas in Lean with theorem statements, assumptions, no sorry/admit, pinned versions and executed build logs.
8. Release SDK installation and reproduction commands only after they work. Mainnet transactions and audit require separately approved funding/resources.

## Evidence record

Each result must record ID, status (candidate / matched-known / counterexample / tested / formally-proved / independently-reproduced), sources, commit, assumptions, baseline, actual metrics, failures, raw evidence and limitations. No automatic promotion from text similarity, benchmark claims, or a formal proof of a weaker abstraction.

## Additional acceptance tests

[Ten follow-up checks](extension.tsv) and [SQLite recovery and Lean evidence](restart.md). For the next WC-002, WC-011 and WC-020 reviews include WCE-04, WCE-03 and WCE-10 respectively.

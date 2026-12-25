# Initial screening, 2026-12-26

- 20 parent research areas (WC-001..020); 5 hypotheses/design propositions per area (WCC-001..100).
- Each proposition has three distinct work packages: theory/assumptions, counterexamples, and verification (WCQ-001..300). These are 300 tasks, not 300 independent mathematical conjectures. Area allocation is now 15 tasks per parent, replacing the provisional uneven distribution in the roadmap.
- Exact same-text/ID counts: 100/100 hypotheses; 300/300 tasks, no duplicate literal within either file.
- Upstream Mathematical-Knowledge-Base match.py (483 records) and integrated/scan.py (1,309 records) were fetched and Git blob-verified:
  - match.py 6648f91c91ea6ff27d4d955b5e1c18febf88a0ef / records.tsv be35b0c9a5f9b03fd6cd08b35c7a0ad7371b591c
  - integrated/scan.py 89cb8bfb0b8b6ac665370896a249b6ace0214069 / integrated/catalog.tsv 6f5e0f6695958b5512d6d056e8d28d8c8ac3cbe9
- Both scanners processed 400 rows, no parse failures, 400 weak nearest-neighbour flags and zero literal/review flags. Text similarity does not determine mathematical equivalence. General work-package suffixes influence scores. There is intentional parent-child overlap; these are not independent discoveries. Other repository catalogs and primary literature have not yet been exhaustively screened.

## Initial semantic grouping (do not double count)

| Candidate IDs | Existing mathematical pattern | Status |
|---|---|---|
| WCC-011, WCC-036, WCC-071 | conservation/accounting identity; complete matching and explicit exceptions required | known pattern; not global migration or bridge proof |
| WCC-021, WCC-026, WCC-027 | set/dictionary deduplication and reversible encoding under an exact lookup assumption | known pattern, implementation proof pending |
| WCC-031, WCC-033 | exact reconstruction vs missing data and unauthenticated state; scalar delta lemma is much weaker than trie reconstruction | related only |
| WCC-043, WCC-044, WCC-084 | validity and time/root binding; distinct state-machine conditions | shared abstract guards |
| WCC-038, WCC-046, WCC-048, WCC-064, WCC-072 | atomic unique consumption/idempotency; same set abstraction for WCC-046/064 | one shared model; separate interface refinement |
| WCC-051, WCC-054 | commutativity of distinct operations vs aggregation | related; parallel execution proof pending |
| WCC-016, WCC-018, WCC-091, WCC-094 | reversible exact integer representation and implementation agreement | shared refinement requirement, not equivalent in full |
| WCC-086, WCC-098 | induction on transitions; same abstract invariant theorem | map to one theorem; contract refinement pending |
| WCC-076, WCC-077, WCC-080 | information disclosure under observable predicates | known information-theoretic pattern; privacy protocol analysis pending |
| WCC-022, WCC-023, WCC-025, WCC-030, WCC-055, WCC-059, WCC-070 | workload-dependent empirical hypotheses | not pure mathematical theorems |

All 100 items remain candidates, including known principles, design requirements and empirical hypotheses. No claim of 100 original conjectures, or 300 independent unsolved mathematical problems. The review status is not final; obtain original sources, compare assumptions and document both implications or counterexamples before promotion.

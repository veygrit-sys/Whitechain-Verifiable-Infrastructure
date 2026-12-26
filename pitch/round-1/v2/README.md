# Whitechain Verifiable Infrastructure | Round 1 v2
Private proposal by Husky LLC / Husky合同会社 • 2026-12-26 JST • Independent, not official Whitechain or WhiteBIT software.

## Deliverables / 納品物
| Language | PDF (36 pages) | Editable PowerPoint (36 slides) |
|---|---|---|
| English | [Whitechain_Round1_v2_EN.pdf](Whitechain_Round1_v2_EN.pdf) | [Whitechain_Round1_v2_EN.pptx](Whitechain_Round1_v2_EN.pptx) |
| 日本語 | [Whitechain_Round1_v2_JA.pdf](Whitechain_Round1_v2_JA.pdf) | [Whitechain_Round1_v2_JA.pptx](Whitechain_Round1_v2_JA.pptx) |

[Chart data / グラフ元データ](data/chart-data.csv) • [Evidence manifest / 出典台帳](data/evidence-manifest.tsv) • [Verification / 資料検査](verification.txt) • [Notion](https://app.notion.com/p/442fa69cde54819c8782c7dca69dc7a7) • [Previous 18-page edition](../README.md).

36 slides in both languages, 16:9. Main exhibits first, technical appendix then funding and acceptance. Native PowerPoint shapes and editable text, not live Excel-linked charts. PDF is authoritative for print; install Inter and Noto Sans CJK JP for best fidelity.

## Evidence snapshot / 検証の境界
Latest [R6 research](https://github.com/veygrit-sys/Whitechain-Verifiable-Infrastructure/tree/65100bf57f0f3d2b4016e41617e83e8434f0abe7/research/verification/wc20-r6): 10,000 linked summaries (550 headers recomputed), 500 roots, 11,100 paths, 102,250 within-cohort pairs (49,734 changes). Wide 98.23%, mixed 85.56% P-byte reductions; complete source cache, no transport overhead. Separate historical samples: 1,000 paid receipts and 100 older partial output checks, not WBT-specific or independent finality. R6 candidate batch SDK active 40 rows 15.75x / 5.36% RSS savings; wide 40 rows 9.13x / −7.46%; mixed 50 rows 15.08x / −0.42%. 0/66 joint target. Network and native second verification excluded. R6 Lean 12 declarations + 10 finite checks, 68 related task IDs; not implementation refinement.

Historical R5:
Pinned [R5 source](https://github.com/veygrit-sys/Whitechain-Verifiable-Infrastructure/tree/a705adad6d0d6a8f87766d001fbd290501d7b3a0/research/verification/wc20-r5); latest repository HEAD inspected before publication: ed82f508d7570d1b3cdbb9e0c078b82580c41c87. R6 arrived during final publication and is incorporated; R5 comparisons remain historical. All graphs identify measurement, derivation, target or illustrative assumption. 22 source blobs preserved with Git SHA-1 provenance; no fresh network measurement or independent audit performed in this deck update.

- 140 roots; 5,730 within-cohort pairs (4,950 quiet and 780 active); 20 immediate pairs are a subset. Quiet 95.05% preload / active 80.16% delta P-packet byte reduction excludes headers, panel acquisition and transport; alpha historical shared-panel 20.35% uses different scope.
- Active x10 decoder 6.64x, RSS reduction 89.08% vs Python; 1.28x vs optimized native R4. Joint 20x / 90% goal reached in 0/28 paired trials vs each baseline. No SDK-wide acceleration claim. R5 seven-sample nearest-rank p95/p99 both equal maximum; not production tail-latency estimates.
- 5 R5 Lean declarations (4 invariants plus receipt treatment), not whole SDK implementation refinement. 86 of 600 questions topic-linked, not automatically solved. No independent L1 finality authentication, physical phone outage test, WBT-specific transaction benchmark, or security certification.
- $250k total and $130k proposed initial tranche; budget tiers and unit-economic assumptions are illustrative, not approved funding, incurred costs, or actual savings. Planned corpus expansions and adoption targets are not achieved results.

## Build / 編集・再生成
Python 3, PyMuPDF, fontTools, Inter and Noto Sans CJK JP; Node.js plus OpenAI artifact-tool runtime for editable PPTX export. Linux font paths are in generate.py; change as needed. Source code and intermediate native shape layout included. The prebuilt PPTX can be edited directly without the builder. The CSV is regenerated from bundled evidence and explicit scenario assumptions. No network, credentials, or payment needed for offline regeneration in a compatible runtime.

```sh
python generate.py
node build.mjs
python verify.py
```

Correctness checks: both PDFs opened and rendered; 72 pages, extractable text, bounds and key figures; both PPTX packages checked and re-exported through LibreOffice to 36 pages each. Not verified in the native Microsoft PowerPoint application. No independent numerical design score is claimed.

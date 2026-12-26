# Whitechain | Verifiable Infrastructure — Round 1

**Latest: [36-page bilingual v2 — R6 evidence, color PDF, editable originals and CSV](v2/README.md).** The 18-page edition below is historical.
Private technical partnership proposal by Husky LLC / Husky合同会社. 2026-12-26 JST. Independent, not official Whitechain / WhiteBIT software.

## Deliverables / 納品物

| Language | Submission PDF | Editable PowerPoint |
|---|---|---|
| English | [Whitechain_Round1_EN.pdf](Whitechain_Round1_EN.pdf) | [Whitechain_Round1_EN.pptx](Whitechain_Round1_EN.pptx) |
| 日本語 | [Whitechain_Round1_JA.pdf](Whitechain_Round1_JA.pdf) | [Whitechain_Round1_JA.pptx](Whitechain_Round1_JA.pptx) |

18 pages each, 16:9. PDF text is selectable and fonts are embedded. PowerPoint text, diagrams and chart bars are editable native shapes; they are not linked Excel chart objects. Use [generate.py](generate.py) and [chart-data.csv](data/chart-data.csv) for reproducible charts and further language/layout edits. PowerPoint may substitute fonts if Inter / Noto Sans CJK JP are not installed. PDF is authoritative for print.

## Sources and claim boundaries / 出典・主張の境界

- [Notion Round 1 source](https://app.notion.com/p/442fa69cde54819c8782c7dca69dc7a7) (private, read 2026-12-26 02:50:56 UTC). The PDF carries forward the proposal, realistic acceptance gates, roadmap, funding and adoption targets. Latest R5 replaces the previous headline benchmark; historical alpha remains clearly separated.
- [Pinned research snapshot a705adad](https://github.com/veygrit-sys/Whitechain-Verifiable-Infrastructure/tree/a705adad6d0d6a8f87766d001fbd290501d7b3a0) and [R5 methodology and limitations](https://github.com/veygrit-sys/Whitechain-Verifiable-Infrastructure/blob/a705adad6d0d6a8f87766d001fbd290501d7b3a0/research/verification/wc20-r5/README.md).
- [SDK guide](https://github.com/veygrit-sys/Whitechain-Verifiable-Infrastructure/blob/a705adad6d0d6a8f87766d001fbd290501d7b3a0/sdk/README.md) and [SDK audit](https://github.com/veygrit-sys/Whitechain-Verifiable-Infrastructure/blob/a705adad6d0d6a8f87766d001fbd290501d7b3a0/sdk/AUDIT.md).
- Later HEAD 63d151ec adds a [VCY-900 cross-reference](https://github.com/veygrit-sys/Whitechain-Verifiable-Infrastructure/blob/63d151ecde0ce9b395fb974e0f434af109ea227c/research/vcy900-ref.md), not a new verified Whitechain benchmark. Three-chain actual compatibility and all VCY-900 equivalence/original-source checks remain unverified. Do not count candidates as solved results.
- 5,730 distinct within-cohort comparisons are 4,950 quiet + 780 active; the 20 immediate pairs are a subset, not additional. Cross-root P-packet bytes omit panels, headers, initial cache acquisition and transport. Shared-panel bytes from alpha include their panel and are a separate measure.
- R5 active x10 speed + RSS calculations refer to the same workloads; earlier alpha measurements used different saved roots and harness. 20x and 90% simultaneously: 0/28 paired trials vs each baseline. Full SDK path does not demonstrate acceleration. No independent L1 finality, true phone outage, full implementation refinement, security certification, public users or funding approval.
- Requested total $250,000, initial $130,000, 6–9 months. The other tranches ($50k/$40k/$30k), workstream allocations and acceptance gates are proposals, not costs already incurred or promised funding.

## Graph data and provenance / グラフ元データ

[chart-data.csv](data/chart-data.csv) contains exact input numbers/units and status (measured vs proposed) for plotted comparisons and other key evidence. Data are frozen, not collected again. The nine raw files are copies of the pinned Git blobs; see [evidence-manifest.tsv](data/evidence-manifest.tsv) for original path and Git SHA-1. The canonical datasets and scripts remain in the linked research tree. R5 corpus limit and assumptions accompany each graph. No personal endpoints, raw addresses, keys or secret material are added to the deck.

## Build / 更新方法

Run on a free local environment with Python 3, PyMuPDF, fontTools and python-pptx, plus Inter (Regular/Bold) and Noto Sans CJK JP (Regular/Bold). The generator currently uses Linux font paths listed in its source; adjust paths for another OS. It converts a subset of Noto CJK CFF outlines to TrueType for reliable embedding, not a redistributable font package. No network or credentials are needed.

```sh
python generate.py
python verify.py
```

Edit the bilingual loc() strings, exact evidence (only when independently verified), or layout in generate.py, then regenerate both decks. The CSV is regenerated from the bundled raw evidence and explicit proposal data. Alternatively edit the PPTX directly and export it with local PowerPoint; direct PPTX edits are not automatically back-propagated into generate.py. Do not overwrite this evidence snapshot when new research arrives; version the next pitch.

## Review checklist / 品質検査

Both final PDFs reopened, rendered all 36 pages, checked text extraction, page count, 960×540 page size, font embedding, evidence and graph labels, and text bounds. Identified Japanese glyph mapping and clipping bugs were repaired. PPTX files reopened with python-pptx; native PowerPoint application rendering is not independently verified in this environment. No independent external reviewer score (including 99/100) is claimed. No paid service, external submission, or change to repository visibility.

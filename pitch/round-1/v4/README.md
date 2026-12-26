# Whitechain state proof SDK

Husky LLC, Round 1 technical partnership proposal, 26 December 2026. Private review edition.

| Language | PDF | Editable slides |
|---|---|---|
| English | [36 pages](Whitechain_Round1_v4_EN.pdf) | [PowerPoint](Whitechain_Round1_v4_EN.pptx) |
| 日本語 | [36ページ](Whitechain_Round1_v4_JA.pdf) | [PowerPoint](Whitechain_Round1_v4_JA.pptx) |

[Earlier edition](../v3/README.md) and [unchanged chart data](../v3/chart-data.csv). The initial $130,000 is included in the $250,000 proposal. We will evaluate paid infrastructure only after an award and cost approval. No award or expense is assumed.

## Reading the evidence

- Slides 2 and 11 use different baselines. [R6](../../../research/verification/wc20-r6/README.md) compared batches with the alpha SDK. [R7](../../../research/verification/wc20-r7/audit.log) replayed archived inputs against R6. Primary Rust passed both thresholds in 55 of 60 trials. All 60 met the RSS goal. Separate decompression tests reached 38 of 42. No live-network speed claim.
- Slide 13 assumes a [trusted Ethereum checkpoint](../../../research/verification/wc20-r7/README.md). The 100 historical contract matches do not establish withdrawal eligibility.
- Slides 26–28 cover [offline results](../../../research/verification/wc20-r7/results.jsonl), [synthetic state](../../../research/verification/wc20-r8/scale.log), [sample cross-checks](../../../research/verification/wc20-r8/cross.log), [update costs](../../../research/verification/wc20-r8/overlay.log) and [formal scope](../../../research/verification/wc20-r8/Capacity.lean). Rust checked all synthetic paths. The SDK comparison covers 512 accounts per size. The proposed billion-account test remains prospective.
- Each PowerPoint contains nine editable charts. Fonts are Inter and Noto Sans CJK JP. Earlier benchmark figures retain their original conditions.

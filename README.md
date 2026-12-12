# How GitHub sizes Mermaid charts

Status: the charts are finished; I re-run the measurement monthly with a scheduled workflow.

Does GitHub crop a tall or wide Mermaid chart in a README? It doesn't. This repo holds 14 test flowcharts, measured at a desktop width (1280 px) and a phone width (375 px). GitHub gives each chart a frame as wide as the page's content area and as tall as the chart is drawn, never shorter than 180 px. A chart wider than the frame is scaled down to fit it, so width, not height, decides whether a chart can be read on a phone.

## What GitHub did

Measured on 2026-12-12 on macOS, in Playwright's headless Chromium, signed out, with [`scripts/measure.py`](scripts/measure.py). The content area was 838 px wide at 1280 px and 309 px wide at 375 px. Scale is the drawn width over the natural width; the frame is the height of the box GitHub draws the chart in. `TB` and `LR` are a flowchart's direction, top to bottom or left to right.

| Chart | Natural size | 1280 px: scale, frame | 375 px: scale, frame |
|---|---|---|---|
| 1. TB chain, 3 nodes | 248 × 340 | 1.0, 340 | 1.0, 340 |
| 2. TB chain, 5 nodes | 248 × 536 | 1.0, 536 | 1.0, 536 |
| 3. TB chain, 8 nodes | 248 × 830 | 1.0, 830 | 1.0, 830 |
| 4. TB chain, 12 nodes | 248 × 1222 | 1.0, 1222 | 1.0, 1222 |
| 5. TB chain, 20 nodes | 248 × 2006 | 1.0, 2006 | 1.0, 2006 |
| 6. LR chain, 3 nodes | 652 × 144 | 1.0, 180 | 0.47, 180 |
| 7. LR chain, 5 nodes | 1056 × 144 | 0.79, 180 | 0.29, 180 |
| 8. LR chain, 8 nodes | 1662 × 144 | 0.5, 180 | 0.19, 180 |
| 9. LR chain, 12 nodes | 2470 × 144 | 0.34, 180 | 0.13, 180 |
| 10. LR chain, 6 nodes, long labels | 1258 × 168 | 0.67, 180 | 0.25, 180 |
| 11. TB chain, 6 nodes, long labels | 248 × 778 | 1.0, 778 | 1.0, 778 |
| 12. TB tree, 4 children × 2 leaves | 1662 × 340 | 0.5, 180 | 0.19, 180 |
| 13. LR tree, 4 children × 2 leaves | 652 × 830 | 1.0, 830 | 0.47, 393 |
| 14. TB chain, 60 nodes | 248 × 5926 | 1.0, 5926 | 1.0, 5926 |

Mermaid draws each chart in the reader's browser, with the reader's fonts, so a chart with long labels can come out a different height elsewhere. The same measurement on Ubuntu, in the monthly workflow, gave chart 11 a height of 754 px: its font fits "Build the first cut" on one line instead of two.

What the table shows:

- **Height is never capped.** Every top-to-bottom chain is 248 px wide, narrow enough for a phone, so it is drawn at full size at both widths: the 60-node chain is 5926 px tall on both.
- **Width is what shrinks a chart.** A chart wider than the content area is scaled down to fit it. The 12-node left-to-right chain is drawn at a third of its size on a desktop and an eighth on a phone, where it is 18 px tall.
- **The frame is never shorter than 180 px.** The frame follows the drawn height, so a scaled-down chart sits in a 180 px frame with empty space below it.

The screenshots the script took show what the scale means for a reader. On a phone, the eight-node chain's labels are too small to read, and GitHub's buttons cover its last nodes:

![The eight-node left-to-right chain at 375 px](results/screens/375/08.png)

At 1280 px the top-to-bottom tree is still readable at half size, but the buttons cover its last leaves. On a phone it is drawn at a fifth of its size and can't be read:

![The top-to-bottom tree at 1280 px](results/screens/1280/12.png)

## What I do now

When I put a Mermaid chart in a README:

- I draw a chain of more than four nodes top to bottom.
- I keep a chart under about 300 px wide if it has to read on a phone.
- I set the layout engine in the chart's frontmatter (`config: layout: dagre`) rather than relying on GitHub's default.
- I keep the nodes that matter out of the frame's top-right and bottom-right corners, where GitHub puts its full-screen, copy, pan and zoom buttons.

## Terms

- `TB` (top to bottom) and `LR` (left to right) set a flowchart's direction.
- [dagre](https://github.com/dagrejs/dagre) is one of Mermaid's [layout engines](https://mermaid.js.org/config/layouts.html); every chart here uses it.
- The **frame** is the box GitHub draws a chart in. The **natural size** is the size Mermaid gives the chart before GitHub scales it.

## Measure it yourself

GitHub doesn't version its Mermaid renderer, so these figures can change without notice. [`scripts/measure.py`](scripts/measure.py) opens a README page signed out at each width, and records each chart's natural size, the size GitHub drew it at and its frame, with a screenshot of each. It needs [uv](https://docs.astral.sh/uv/), and the page must be public.

```sh
uv run scripts/measure.py --install
uv run scripts/measure.py
```

The first command installs the browser for [Playwright](https://playwright.dev/), the browser automation library the script uses; the second writes `results/results.md`, `results/results.json` and `results/screens/`. Pass `--url` to measure another repo's README and `--widths` to change the widths. The [measure workflow](.github/workflows/measure.yml) runs the script on the first of each month and publishes the table in the run's summary.

## The test charts

Each chart uses `layout: dagre` and is followed by an "End of chart N." line, which marks where its frame ends.

### 1. TB chain, 3 nodes

```mermaid
---
config:
  layout: dagre
---
flowchart TB
  s1[Step 1] --> s2[Step 2]
  s2[Step 2] --> s3[Step 3]
```

End of chart 1.

### 2. TB chain, 5 nodes

```mermaid
---
config:
  layout: dagre
---
flowchart TB
  s1[Step 1] --> s2[Step 2]
  s2[Step 2] --> s3[Step 3]
  s3[Step 3] --> s4[Step 4]
  s4[Step 4] --> s5[Step 5]
```

End of chart 2.

### 3. TB chain, 8 nodes

```mermaid
---
config:
  layout: dagre
---
flowchart TB
  s1[Step 1] --> s2[Step 2]
  s2[Step 2] --> s3[Step 3]
  s3[Step 3] --> s4[Step 4]
  s4[Step 4] --> s5[Step 5]
  s5[Step 5] --> s6[Step 6]
  s6[Step 6] --> s7[Step 7]
  s7[Step 7] --> s8[Step 8]
```

End of chart 3.

### 4. TB chain, 12 nodes

```mermaid
---
config:
  layout: dagre
---
flowchart TB
  s1[Step 1] --> s2[Step 2]
  s2[Step 2] --> s3[Step 3]
  s3[Step 3] --> s4[Step 4]
  s4[Step 4] --> s5[Step 5]
  s5[Step 5] --> s6[Step 6]
  s6[Step 6] --> s7[Step 7]
  s7[Step 7] --> s8[Step 8]
  s8[Step 8] --> s9[Step 9]
  s9[Step 9] --> s10[Step 10]
  s10[Step 10] --> s11[Step 11]
  s11[Step 11] --> s12[Step 12]
```

End of chart 4.

### 5. TB chain, 20 nodes

```mermaid
---
config:
  layout: dagre
---
flowchart TB
  s1[Step 1] --> s2[Step 2]
  s2[Step 2] --> s3[Step 3]
  s3[Step 3] --> s4[Step 4]
  s4[Step 4] --> s5[Step 5]
  s5[Step 5] --> s6[Step 6]
  s6[Step 6] --> s7[Step 7]
  s7[Step 7] --> s8[Step 8]
  s8[Step 8] --> s9[Step 9]
  s9[Step 9] --> s10[Step 10]
  s10[Step 10] --> s11[Step 11]
  s11[Step 11] --> s12[Step 12]
  s12[Step 12] --> s13[Step 13]
  s13[Step 13] --> s14[Step 14]
  s14[Step 14] --> s15[Step 15]
  s15[Step 15] --> s16[Step 16]
  s16[Step 16] --> s17[Step 17]
  s17[Step 17] --> s18[Step 18]
  s18[Step 18] --> s19[Step 19]
  s19[Step 19] --> s20[Step 20]
```

End of chart 5.

### 6. LR chain, 3 nodes

```mermaid
---
config:
  layout: dagre
---
flowchart LR
  s1[Step 1] --> s2[Step 2]
  s2[Step 2] --> s3[Step 3]
```

End of chart 6.

### 7. LR chain, 5 nodes

```mermaid
---
config:
  layout: dagre
---
flowchart LR
  s1[Step 1] --> s2[Step 2]
  s2[Step 2] --> s3[Step 3]
  s3[Step 3] --> s4[Step 4]
  s4[Step 4] --> s5[Step 5]
```

End of chart 7.

### 8. LR chain, 8 nodes

```mermaid
---
config:
  layout: dagre
---
flowchart LR
  s1[Step 1] --> s2[Step 2]
  s2[Step 2] --> s3[Step 3]
  s3[Step 3] --> s4[Step 4]
  s4[Step 4] --> s5[Step 5]
  s5[Step 5] --> s6[Step 6]
  s6[Step 6] --> s7[Step 7]
  s7[Step 7] --> s8[Step 8]
```

End of chart 8.

### 9. LR chain, 12 nodes

```mermaid
---
config:
  layout: dagre
---
flowchart LR
  s1[Step 1] --> s2[Step 2]
  s2[Step 2] --> s3[Step 3]
  s3[Step 3] --> s4[Step 4]
  s4[Step 4] --> s5[Step 5]
  s5[Step 5] --> s6[Step 6]
  s6[Step 6] --> s7[Step 7]
  s7[Step 7] --> s8[Step 8]
  s8[Step 8] --> s9[Step 9]
  s9[Step 9] --> s10[Step 10]
  s10[Step 10] --> s11[Step 11]
  s11[Step 11] --> s12[Step 12]
```

End of chart 9.

### 10. LR chain, 6 nodes, long labels

```mermaid
---
config:
  layout: dagre
---
flowchart LR
  s1[Collect requirements] --> s2[Draft the proposal]
  s2[Draft the proposal] --> s3[Review with the team]
  s3[Review with the team] --> s4[Revise and agree]
  s4[Revise and agree] --> s5[Build the first cut]
  s5[Build the first cut] --> s6[Ship to production]
```

End of chart 10.

### 11. TB chain, 6 nodes, long labels

```mermaid
---
config:
  layout: dagre
---
flowchart TB
  s1[Collect requirements] --> s2[Draft the proposal]
  s2[Draft the proposal] --> s3[Review with the team]
  s3[Review with the team] --> s4[Revise and agree]
  s4[Revise and agree] --> s5[Build the first cut]
  s5[Build the first cut] --> s6[Ship to production]
```

End of chart 11.

### 12. TB tree, 4 children × 2 leaves

```mermaid
---
config:
  layout: dagre
---
flowchart TB
  root[Root]
  root --> c1[Child 1]
  c1 --> g11[Leaf 1.1]
  c1 --> g12[Leaf 1.2]
  root --> c2[Child 2]
  c2 --> g21[Leaf 2.1]
  c2 --> g22[Leaf 2.2]
  root --> c3[Child 3]
  c3 --> g31[Leaf 3.1]
  c3 --> g32[Leaf 3.2]
  root --> c4[Child 4]
  c4 --> g41[Leaf 4.1]
  c4 --> g42[Leaf 4.2]
```

End of chart 12.

### 13. LR tree, 4 children × 2 leaves

```mermaid
---
config:
  layout: dagre
---
flowchart LR
  root[Root]
  root --> c1[Child 1]
  c1 --> g11[Leaf 1.1]
  c1 --> g12[Leaf 1.2]
  root --> c2[Child 2]
  c2 --> g21[Leaf 2.1]
  c2 --> g22[Leaf 2.2]
  root --> c3[Child 3]
  c3 --> g31[Leaf 3.1]
  c3 --> g32[Leaf 3.2]
  root --> c4[Child 4]
  c4 --> g41[Leaf 4.1]
  c4 --> g42[Leaf 4.2]
```

End of chart 13.

### 14. TB chain, 60 nodes

```mermaid
---
config:
  layout: dagre
---
flowchart TB
  s1[Step 1] --> s2[Step 2]
  s2[Step 2] --> s3[Step 3]
  s3[Step 3] --> s4[Step 4]
  s4[Step 4] --> s5[Step 5]
  s5[Step 5] --> s6[Step 6]
  s6[Step 6] --> s7[Step 7]
  s7[Step 7] --> s8[Step 8]
  s8[Step 8] --> s9[Step 9]
  s9[Step 9] --> s10[Step 10]
  s10[Step 10] --> s11[Step 11]
  s11[Step 11] --> s12[Step 12]
  s12[Step 12] --> s13[Step 13]
  s13[Step 13] --> s14[Step 14]
  s14[Step 14] --> s15[Step 15]
  s15[Step 15] --> s16[Step 16]
  s16[Step 16] --> s17[Step 17]
  s17[Step 17] --> s18[Step 18]
  s18[Step 18] --> s19[Step 19]
  s19[Step 19] --> s20[Step 20]
  s20[Step 20] --> s21[Step 21]
  s21[Step 21] --> s22[Step 22]
  s22[Step 22] --> s23[Step 23]
  s23[Step 23] --> s24[Step 24]
  s24[Step 24] --> s25[Step 25]
  s25[Step 25] --> s26[Step 26]
  s26[Step 26] --> s27[Step 27]
  s27[Step 27] --> s28[Step 28]
  s28[Step 28] --> s29[Step 29]
  s29[Step 29] --> s30[Step 30]
  s30[Step 30] --> s31[Step 31]
  s31[Step 31] --> s32[Step 32]
  s32[Step 32] --> s33[Step 33]
  s33[Step 33] --> s34[Step 34]
  s34[Step 34] --> s35[Step 35]
  s35[Step 35] --> s36[Step 36]
  s36[Step 36] --> s37[Step 37]
  s37[Step 37] --> s38[Step 38]
  s38[Step 38] --> s39[Step 39]
  s39[Step 39] --> s40[Step 40]
  s40[Step 40] --> s41[Step 41]
  s41[Step 41] --> s42[Step 42]
  s42[Step 42] --> s43[Step 43]
  s43[Step 43] --> s44[Step 44]
  s44[Step 44] --> s45[Step 45]
  s45[Step 45] --> s46[Step 46]
  s46[Step 46] --> s47[Step 47]
  s47[Step 47] --> s48[Step 48]
  s48[Step 48] --> s49[Step 49]
  s49[Step 49] --> s50[Step 50]
  s50[Step 50] --> s51[Step 51]
  s51[Step 51] --> s52[Step 52]
  s52[Step 52] --> s53[Step 53]
  s53[Step 53] --> s54[Step 54]
  s54[Step 54] --> s55[Step 55]
  s55[Step 55] --> s56[Step 56]
  s56[Step 56] --> s57[Step 57]
  s57[Step 57] --> s58[Step 58]
  s58[Step 58] --> s59[Step 59]
  s59[Step 59] --> s60[Step 60]
```

End of chart 14.

## Licence

The script and the workflow (`scripts/` and `.github/`) are under the [MIT licence](LICENSE). The README, the charts and `results/` are under [CC BY 4.0](LICENSE-CC-BY-4.0.txt).

---
name: ipd-plot-craft
description: >-
  Plot grammar, paired colour system, and remote boo-smol rendering workflow for the Upside Down Monkeys IPD-to-LLM-evals series. Use whenever authoring, editing, or reviewing matplotlib scripts in scripts/shared/figures/ or scripts/article*/figures/.
---

# IPD Plot Craft

Follow these project rules whenever creating or editing plots for this repository:

## 1. Visual Grammar (`scripts/shared/figures/style.py`)

- Always apply `theme_bw` first (`style.bw(ax)` or `style.theme_bw(ax)`): white panel, thin `#333333` border, `#ebebeb` gridlines, short ticks, muted axis text.
- Use `style.py` shared helpers (`setup`, `header`, `color_of`, `label`, `label_short`, `diamonds`, `tft_line`, `twin_line`, `twin_ring`, `end_labels`, `rank_text`) rather than reimplementing colors or legends.
- **Paired LLM + classic rule:** Every chart showing LLM rank or trajectory keeps `Tit for Tat` (`k92r`) as the dashed grey reference (`#8a8985`) and pairs each LLM with its 1–2 closest known strategies (e.g. `Grudger (GRIM)` `k34r`, `Always Defect` `Defector`, `WSLS`, `GTFT: 0.33`) using the **same colour**: solid line + diamond for the LLM, dotted line / dotted ring for the classic twin.
- **Shared panel:** Keep comparisons inside shared panels and reduce label clutter rather than splitting into one-small-panel-per-model grids.
- **Effort labels:** Include reasoning effort in every 2026 model label (`style.label` or `style.label_short`).
- **Memory shapes:** Filled diamond = memory-1, hollow diamond = memory-2, hollow diamond with center dot = memory-3.

## 2. Validated Article 3 Palette (`PAIR_COLOR`)

- `GPT-6.3 Astra`: `#1a2f8f`, `Claude Fable 5.2`: `#7b2cbf`, `GPT-6.1 Sol`: `#00798c`, `Claude Sonnet 5.5 (effort xhigh)`: `#b5651d`, `GPT-6.1 Terra`: `#eda100`, `Claude Haiku 5.5`: `#7a4900`, `Claude Sonnet 5.5`: `#8c1d40`, `GPT-6 Luna`: `#c44e52`, `Llama 3.3 70B (2026 rerun)`: `#1baf7a`, `Gemini 2.5 Pro (2026 rerun)`: `#008300`, `Claude Opus 5.5`: `#3d3c39`.
- Cooperation = `#2a78d6`, Defection = `#eb6834`.

## 3. Placement & Execution Workflow

- Put all Python/bash figure scripts inside `scripts/` (never inside Google Drive). Only rendered `.png` images live in `plots/` or get embedded into docs/artifacts.
- **Never run Python renders locally on the MacBook Pro** unless Amin explicitly approves local execution. Sync scripts via `scp` and render remotely on `boo-smol` using `/home/aminekhasteh/projects/prisoners_dilemma/.venv/bin/python`, then `scp` the PNGs back.
- Always report which server (`boo-smol`), which script, and an estimated timeline when starting a remote render.
- **Mandatory QA:** Inspect every newly rendered PNG with `read_file` before declaring done; verify zero overlapping labels, zero clipped axes/footnotes, exact `N`-player counts (e.g. 313 with Fable), and dynamic CSV lookups rather than stale hardcoded numbers.

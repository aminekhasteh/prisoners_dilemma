#!/usr/bin/env bash
# Redraw every Article 2 figure into OUT_DIR (default: figures/).
# Part 1 of the post (Pal et al.'s five, memory-1 and memory-2) stays on its own fields, 277 and 282 players: its data
# is frozen in data/part1/ (made by prep_data.py and prep_m2.py from results/ and results_m2/, as on main before the
# 307-player update). Part 2 (the newer models, memory-3, SSE) uses the final 307-player field: the optional
# RESULTS_DIR (scripts/article2_llm_field/results_m3) refreshes data/ first.
# Usage: bash make_all.sh [OUT_DIR] [RESULTS_DIR]
# data/winners.csv is not refreshed here: it needs Knight et al.'s data (see prep_winners.py).
set -euo pipefail
cd "$(dirname "$0")"
OUT=${1:-figures}; PY=${PY:-python3}
mkdir -p "$OUT"
if [ -n "${2:-}" ]; then $PY prep_new.py "$2" data; fi
# the cover shows all eleven chatbots of the post; the earlier five-chatbot layout is kept as an alternative
$PY cover.py data/llm_strategies.csv "$OUT/article2_cover.png" --new=data/new_llm_memory1.csv --dpi=180
$PY cover.py data/llm_strategies.csv "$OUT/article2_cover_five.png" --dpi=180
$PY llm_strategies.py data/llm_strategies.csv "$OUT/llm_strategies.png" --winners=data/part1/winners.csv
$PY llm_strategies.py data/llm_strategies.csv "$OUT/new_llm_strategies.png" --new=data/new_llm_memory1.csv --winners=data/winners.csv
$PY llm_rank_63.py data/part1/field_63.csv "$OUT/llm_rank_63.png"
$PY llm_rank_lines.py data/part1/ranks_by_setting.csv noise "$OUT/llm_rank_noise.png"
$PY llm_rank_lines.py data/part1/ranks_by_setting.csv length "$OUT/llm_rank_by_length.png"
$PY llm_m1_vs_m2.py data/part1/m2_ranks.csv "$OUT/llm_m1_vs_m2.png"
# the same two charts for Pal et al.'s memory-2 strategies (282-player field)
$PY llm_rank_lines.py data/part1/ranks_by_setting_m2.csv noise "$OUT/llm_rank_noise_m2.png" --m2
$PY llm_rank_lines.py data/part1/ranks_by_setting_m2.csv length "$OUT/llm_rank_by_length_m2.png" --m2
# the same two in one plot, the shared 63-turn no-noise point in the middle (Amin, 2026-12-04)
$PY llm_rank_lines.py data/part1/ranks_by_setting_m2.csv both "$OUT/llm_m2_length_noise.png" --m2
# New models: needs data/new_ranks.csv (prep_new.py RESULTS_DIR data)
if [ -f data/new_ranks.csv ]; then
  $PY llm_new_rank.py data/new_ranks.csv "$OUT/llm_new_rank.png"
  $PY llm_memory_steps.py data/new_ranks.csv "$OUT/llm_memory_steps.png"
  $PY llm_new_rank_lines.py data/new_ranks.csv noise "$OUT/new_llm_rank_noise.png"
  # the by-length chart needs the longer games (standard_per_tournament.csv in RESULTS_DIR)
  if grep -q '^s308,' data/new_ranks.csv; then
    $PY llm_new_rank_lines.py data/new_ranks.csv length "$OUT/new_llm_rank_by_length.png"
  fi
fi
# SSE of every chatbot strategy next to classic ones (needs data/sse_llm.csv and data/sse_field.csv from prep_sse.py)
if [ -f data/sse_llm.csv ]; then $PY llm_sse.py data/sse_llm.csv data/sse_field.csv "$OUT/llm_sse.png"; fi
# Part 1: the replication check (the paper's Llama and Gemini next to ours, with the paper's wording)
$PY llm_replication.py ../article2_llm_field/pal2026_memory1_treatments.csv ../article2_llm_field/new_llm_memory1_by_wording.csv "$OUT/llm_replication.png"

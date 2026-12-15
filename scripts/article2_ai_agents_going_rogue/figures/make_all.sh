#!/usr/bin/env bash
# Render all Article 2 ("Can Game Theory Tell Us Something About AI Agents Going Rogue?") figures into OUT_DIR.
# Usage: bash make_all.sh [OUT_DIR]
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-python3}
OUT=${1:-../../../plots/article2_ai_agents_going_rogue}
mkdir -p "$OUT"

IN=../../../data/article2_ai_agents_going_rogue/figure_inputs
DATA2=../../../data/article2_ai_agents_going_rogue
DATA3=../../../data/article3_newer_llms
SHARED=../../shared/figures

$PY "$SHARED/cover.py" "$IN/llm_strategies.csv" "$OUT/article2_cover_five.png" --dpi=180
$PY "$SHARED/llm_strategies.py" "$IN/llm_strategies.csv" "$OUT/llm_strategies.png" --winners="$IN/winners.csv"
$PY llm_rank_63.py "$IN/field_63.csv" "$OUT/llm_rank_63.png"
$PY llm_rank_lines.py "$IN/ranks_by_setting.csv" noise "$OUT/llm_rank_noise.png"
$PY llm_rank_lines.py "$IN/ranks_by_setting.csv" length "$OUT/llm_rank_by_length.png"
$PY llm_m1_vs_m2.py "$IN/m2_ranks.csv" "$OUT/llm_m1_vs_m2.png"
$PY llm_rank_lines.py "$IN/ranks_by_setting_m2.csv" noise "$OUT/llm_rank_noise_m2.png" --m2
$PY llm_rank_lines.py "$IN/ranks_by_setting_m2.csv" length "$OUT/llm_rank_by_length_m2.png" --m2
$PY llm_m2_circular.py "$IN/ranks_by_setting_m2.csv" "$OUT/llm_m2_circular.png"
$PY llm_replication.py "$DATA2/pal2026_memory1_treatments.csv" "$DATA3/new_llm_memory1_by_wording.csv" "$OUT/llm_replication.png"

#!/usr/bin/env bash
# Render all Article 1 ("How Nice Should You Be According to Game Theory?") figures into OUT_DIR.
# Usage: bash make_all.sh [OUT_DIR]
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-python3}
OUT=${1:-../../../plots/article1_how_nice_game_theory}
mkdir -p "$OUT"

RES_195=../../../results/article1_how_nice_game_theory/v2_195
RES_272=../../../results/article1_how_nice_game_theory/knight_272
DATA_272=../../../data/article1_how_nice_game_theory/knight_272
OPP_SEQ=$(cat "$DATA_272/cover_opponent_140.txt")

$PY payoffs.py "$OUT/payoffs.png"
$PY sse_math_p.py "$OUT/sse_math_p.png"
$PY sse_math_recipe.py "$OUT/sse_math_recipe.png"
$PY sse_math_sheet.py "$OUT/sse_math_sheet.png"
$PY sse_explained.py "$OUT/sse_explained.png"
$PY sse_table.py "$OUT/sse_nice_nasty_table.png"
$PY r2_table.py "$RES_195/holdout_r2.csv" "$OUT/r2_table.png"
$PY old_model_on_new.py "$RES_272/old_model_on_272.csv" "$OUT/old_model_on_new_strategies.png"
$PY make_figures_272.py "$RES_272" "$OUT"
$PY sse_moves_circular_272.py "$RES_272/sse_ranking_fullnames.csv" "$DATA_272/cover_moves_140.csv" "$OPP_SEQ" "$OUT/sse_moves_circular_272.png" --full
$PY sse_moves_circular_272.py "$RES_272/sse_ranking_fullnames.csv" "$DATA_272/cover_moves_140.csv" "$OPP_SEQ" "$OUT/cover_272.png" --landscape --intro

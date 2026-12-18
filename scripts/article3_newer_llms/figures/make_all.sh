#!/usr/bin/env bash
# Render all Article 3 (Newer LLMs, Memory-3, and Nash Exploitability) figures into OUT_DIR.
# Optional 2nd argument RESULTS_DIR refreshes data/article3_newer_llms/figure_inputs/new_ranks.csv first
# (results/article3_newer_llms/field_313_fable: the 313-player field with GPT-6.3 Astra and Claude Fable 5.2).
# Usage: bash make_all.sh [OUT_DIR] [RESULTS_DIR]
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-python3}
OUT=${1:-../../../plots/article3_newer_llms}
mkdir -p "$OUT"

IN2=../../../data/article2_ai_agents_going_rogue/figure_inputs
IN3=../../../data/article3_newer_llms/figure_inputs
DATA3=../../../data/article3_newer_llms
SHARED=../../shared/figures

if [ -n "${2:-}" ]; then
  $PY prep_new.py "$2" "$IN3"
fi

# the newer models, then the ones elicited after the 307-player field was finished (GPT-6.3 Astra and Claude Fable 5.2)
NEW="$DATA3/new_llm_memory1.csv,$DATA3/late_llm_memory1.csv"
M2="$DATA3/new_llm_memory2.csv,$DATA3/late_llm_memory2.csv"
$PY "$SHARED/cover.py" "$IN2/llm_strategies.csv" "$OUT/article3_cover.png" --new="$NEW" --dpi=180
$PY cover_hybrid.py "$M2" "$OUT/article3_cover_hybrid_v1.png" --mode=branching --dpi=180
$PY "$SHARED/llm_strategies.py" "$IN2/llm_strategies.csv" "$OUT/new_llm_strategies.png" --new="$NEW" --winners="$IN3/winners.csv"
$PY llm_niceness_noise.py "$DATA3" ../../../results/article3_newer_llms/field_313_fable "$OUT/llm_niceness_noise.png"
$PY llm_new_rank.py "$IN3/new_ranks.csv" "$OUT/llm_new_rank.png"
$PY llm_memory_steps.py "$IN3/new_ranks.csv" "$OUT/llm_memory_steps.png"
$PY llm_memory_circular.py "$IN3/new_ranks.csv" "$OUT/llm_memory_circular.png"
$PY llm_eval_quadrant.py "$IN3/new_ranks.csv" "$OUT/llm_eval_quadrant.png"
$PY llm_leaderboard.py "$IN3/new_ranks.csv" "$OUT/llm_leaderboard.png" --results=../../../results/article3_newer_llms/field_313_fable
$PY llm_leaderboard_compact.py "$IN3/new_ranks.csv" "$OUT/llm_leaderboard_compact.png" --results=../../../results/article3_newer_llms/field_313_fable
$PY llm_new_rank_lines.py "$IN3/new_ranks.csv" noise "$OUT/new_llm_rank_noise.png"
$PY llm_m1_rank_lines.py "$IN3/new_ranks.csv" noise "$OUT/llm_m1_rank_noise.png"
if grep -q '^s308,' "$IN3/new_ranks.csv"; then
  $PY llm_new_rank_lines.py "$IN3/new_ranks.csv" length "$OUT/new_llm_rank_by_length.png"
  $PY llm_m1_rank_lines.py "$IN3/new_ranks.csv" length "$OUT/llm_m1_rank_by_length.png"
fi
if [ -f "$IN3/sse_llm.csv" ]; then
  $PY llm_sse.py "$IN3/sse_llm.csv" "$IN3/sse_field.csv" "$OUT/llm_sse.png"
fi
$PY ../nash/plot_nash.py "$OUT/nash_exploitability.png"

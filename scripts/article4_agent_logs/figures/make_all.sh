#!/usr/bin/env bash
# Render all 5 Article 4 (Real-World AI Agent Logs: Cooperate, Friction, and Defect) figures into OUT_DIR.
# Reads committed figure inputs & Phase 2 summary CSVs; requires no access to gitignored data/external/.
# Usage: bash make_all.sh [OUT_DIR]
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-python3}
OUT=${1:-../../../plots/article4_agent_logs}
mkdir -p "$OUT"

IN4=../../../data/article4_agent_logs/figure_inputs
RES4=../../../results/article4_agent_logs

$PY fig1_aihw_cover.py "$IN4/aihw_events_30m.csv" "$RES4/episodes_30m.csv" "$OUT/article4_cover_aihw_timeline.png" --dpi=200
$PY fig2_gap_elbow.py "$RES4/gap_distribution.csv" "$OUT/gap_elbow_distribution.png" --dpi=200
$PY fig3_aihw_transitions_pause.py "$RES4/transition_matrices.csv" "$RES4/friction_burst_proxy.csv" "$OUT/aihw_transitions_and_pause.png" --dpi=200
$PY fig4_cross_source_map.py "$RES4/source_escalation_metrics.csv" "$OUT/cross_source_escalation_map.png" --dpi=200
$PY fig5_gap_sensitivity.py "$RES4/sensitivity_by_gap.csv" "$RES4/transition_matrices.csv" "$OUT/idle_gap_sensitivity.png" --dpi=200

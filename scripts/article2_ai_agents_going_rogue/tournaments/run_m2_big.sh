#!/usr/bin/env bash
# Memory-2 runs on compute-server (16 threads): no noise first (standard at 63 turns, then all five lengths, reusing the
# 63-turn pairs), then noise5 and noise1. Needs the memory-1 pairs in results/pairs (copied from helper-server).
# Resumable: rerun the same command after a stop. Usage: ./run_m2_big.sh [processes]   (log: results_m2/run_m2_big.log)
set -uo pipefail
cd "$(dirname "$0")"
PY=~/.local/share/axelrod-probe-venv/bin/python
P=${1:-16}
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
RES=../../../results/article2_ai_agents_going_rogue/field_282_pal_m2
mkdir -p "$RES"
ts() { TZ=America/New_York date '+%F %I:%M %p %Z'; }
# $? must be saved before the echo: "$(ts)" in the same line resets it, so the old logs always said "exit 0".
FAILED=()
step() {
    echo "=== $(ts) start: $*"
    nice -n 10 "$PY" run_m2_field.py "$@" --processes "$P"
    local rc=$?
    echo "=== $(ts) exit $rc: $*"
    ((rc == 0)) || FAILED+=("[$*]")
    return $rc
}
step standard --turns 63 && cp "$RES/standard_per_tournament.csv" "$RES/standard63_per_tournament.csv" && cp "$RES/standard_summary.csv" "$RES/standard63_summary.csv"
step standard
step noise5
step noise1
if ((${#FAILED[@]})); then
    echo "=== $(ts) FAILED (rerun the same command to resume): ${FAILED[*]}"
    exit 1
fi
echo "=== $(ts) all done"

#!/usr/bin/env bash
# Late models (run_late_field.py, 307 + 3 players per model; GPT-6.3 Astra, then Claude Fable 5.2) on boo-server-big. Runs the 63-turn
# conditions (standard, noise5, noise1), then standard at all five lengths. Needs the pairs/ folders of field_277_pal_m1,
# field_282_pal_m2, field_297_intermediate and field_307_final. Resumable: rerun the same command after a stop.
# Usage: ./run_late_big.sh [processes]   (log: results/article3_newer_llms/field_313_fable/run_late_big.log)
set -uo pipefail
cd "$(dirname "$0")"
PY=~/.local/share/axelrod-probe-venv/bin/python
P=${1:-16}
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
RES=../../../results/article3_newer_llms/field_313_fable
mkdir -p "$RES"
ts() { TZ=America/New_York date '+%F %I:%M %p %Z'; }
# $? must be saved before the echo: "$(ts)" in the same line resets it.
FAILED=()
step() {
    echo "=== $(ts) start: $*"
    nice -n 10 "$PY" run_late_field.py "$@" --processes "$P"
    local rc=$?
    echo "=== $(ts) exit $rc: $*"
    ((rc == 0)) || FAILED+=("[$*]")
    return $rc
}
step standard --turns 63 && cp "$RES/standard_per_tournament.csv" "$RES/standard63_per_tournament.csv" && cp "$RES/standard_summary.csv" "$RES/standard63_summary.csv"
step noise5
step noise1
step standard
if ((${#FAILED[@]})); then
    echo "=== $(ts) FAILED (rerun the same command to resume): ${FAILED[*]}"
    exit 1
fi
echo "=== $(ts) all done"

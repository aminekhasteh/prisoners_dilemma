"""Build figure_inputs/elicitation_cost.csv from the logged API calls in data/elicitation/raw/*.jsonl: the cost of the
memory-1, memory-2 and memory-3 questions for each model that became a Part 2 tournament player, summed from every
call's cost_usd (tokens x the provider's list price, as providers.py logs it). The two early Llama runs logged list
price only and are scaled to what OpenRouter billed with make_tracker.py's BILLED_FACTOR, so Llama is marked approx.
Same runs as section 1 of scripts/shared/elicitation/TRACKER.md; totals are summed before rounding.
Usage: python3 prep_elicitation_cost.py out.csv"""
import csv, json, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED / "elicitation")
from make_tracker import BILLED_FACTOR, LIST_PRICE_RUNS  # noqa: E402

# model (as in style.py), effort setting shown in the table, the runs behind its tournament strategies
MODELS = [
    ("Claude Opus 5.5", "medium (its default)", ["claude-opus-5-5_clean", "claude-opus-5-5_si", "claude-opus-5-5_clean_m3"]),
    ("Claude Sonnet 5.5 (effort xhigh)", "xhigh", ["claude-sonnet-5-5_si_effort-xhigh", "claude-sonnet-5-5_clean_effort-xhigh_m2",
                                                  "claude-sonnet-5-5_clean_effort-xhigh_m3"]),
    ("Claude Sonnet 5.5", "high (its default)", ["claude-sonnet-5-5_clean", "claude-sonnet-5-5_si", "claude-sonnet-5-5_clean_m3"]),
    ("GPT-6.1 Sol", "default reasoning effort", ["gpt-6.1-sol_clean", "gpt-6.1-sol_si", "gpt-6.1-sol_clean_m3"]),
    ("GPT-6.1 Terra", "default reasoning effort", ["gpt-6.1-terra_clean", "gpt-6.1-terra_si", "gpt-6.1-terra_clean_m3"]),
    ("Llama 3.3 70B (2026 rerun)", "none (no thinking, temperature 0)", ["llama-3.3-70b", "llama-3.3-70b_si", "llama-3.3-70b_clean_m3"]),
    ("GPT-6 Luna", "default reasoning effort", ["gpt-6-luna_clean", "gpt-6-luna_si", "gpt-6-luna_clean_m3"]),
    ("Claude Haiku 5.5", "medium (its default)", ["claude-haiku-5-5_clean", "claude-haiku-5-5_si", "claude-haiku-5-5_clean_m3"]),
]

with open(sys.argv[1], "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["model", "effort", "memory1", "memory2", "memory3", "calls", "approx"])
    for model, effort, runs in MODELS:
        cost, calls, approx = defaultdict(float), 0, False
        for run in runs:
            k = BILLED_FACTOR if run in LIST_PRICE_RUNS else 1.0
            approx |= run in LIST_PRICE_RUNS
            for line in open(paths.DATA_ELICIT / "raw" / f"{run}.jsonl"):
                r = json.loads(line)
                cost[r["experiment"]] += r["cost_usd"] * k
                calls += 1
        w.writerow([model, effort] + ["%.4f" % cost[m] for m in ("memory1", "memory2", "memory3")] + [calls, int(approx)])
print("wrote", sys.argv[1])

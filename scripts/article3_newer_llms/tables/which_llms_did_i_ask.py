"""Build the Datawrapper table "Which LLMs did I ask?" (Part 2) in data/article3_newer_llms/tables/:
which_llms_did_i_ask.csv (model, effort setting, total API cost) and its spec which_llms_did_i_ask.json (the wording
around the table and the table settings), which scripts/shared/datawrapper/dw.py checks and publishes.

Cost is summed from every logged call's cost_usd in data/elicitation/raw/*.jsonl (tokens x the provider's list price, as
providers.py logs it) over the memory-1, memory-2 and memory-3 runs behind each model's tournament strategies, the same
runs as section 1 of scripts/shared/elicitation/TRACKER.md. The two early Llama runs logged list price only and are
scaled to what OpenRouter billed with make_tracker.py's BILLED_FACTOR, so Llama's cost is approximate. Totals are summed
before rounding, so a row can be a cent off the sum of TRACKER.md's rounded cells.

Datawrapper does not document the table keys under "visualize". The ones used here were confirmed on the first
publish (16 Dec 2026): all were stored and show in the published table.
Claude Fable 5.2's runs (17 Dec 2026) come from PR 50; its memory-3 run asked each question 25 times instead of 50.
Usage: python3 which_llms_did_i_ask.py"""
import csv, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED / "elicitation")
from make_tracker import BILLED_FACTOR, LIST_PRICE_RUNS  # noqa: E402

NAME = "which_llms_did_i_ask"
# model and effort setting as the article words them, then the runs behind the model's tournament strategies
MODELS = [
    ("Claude Opus 5.5", "medium (its default)", ["claude-opus-5-5_clean", "claude-opus-5-5_si", "claude-opus-5-5_clean_m3"]),
    ("Claude Sonnet 5.5", "high (its default)", ["claude-sonnet-5-5_clean", "claude-sonnet-5-5_si", "claude-sonnet-5-5_clean_m3"]),
    ("Claude Haiku 5.5", "medium (its default)", ["claude-haiku-5-5_clean", "claude-haiku-5-5_si", "claude-haiku-5-5_clean_m3"]),
    ("GPT-6.1 Sol", "default reasoning effort", ["gpt-6.1-sol_clean", "gpt-6.1-sol_si", "gpt-6.1-sol_clean_m3"]),
    ("GPT-6.1 Terra", "default reasoning effort", ["gpt-6.1-terra_clean", "gpt-6.1-terra_si", "gpt-6.1-terra_clean_m3"]),
    ("GPT-6 Luna", "default reasoning effort", ["gpt-6-luna_clean", "gpt-6-luna_si", "gpt-6-luna_clean_m3"]),
    ("GPT-6.3 Astra", "default reasoning effort", ["gpt-6.3-astra_clean", "gpt-6.3-astra_si", "gpt-6.3-astra_clean_m3"]),
    # memory-3 at 25 answers per question, not 50 (its API balance; the note under the table says so)
    ("Claude Fable 5.2", "high (its default)", ["claude-fable-5-2_clean", "claude-fable-5-2_si", "claude-fable-5-2_clean_m3"]),
    ("Claude Sonnet 5.5, thinking harder", "xhigh", ["claude-sonnet-5-5_si_effort-xhigh", "claude-sonnet-5-5_clean_effort-xhigh_m2",
                                                    "claude-sonnet-5-5_clean_effort-xhigh_m3"]),
    ("Llama 3.3 70B", "no effort setting, temperature 0", ["llama-3.3-70b", "llama-3.3-70b_si", "llama-3.3-70b_clean_m3"]),
]

rows, calls, approx = [], 0, set()
for model, effort, runs in MODELS:
    cost = 0.0
    for run in runs:
        k = BILLED_FACTOR if run in LIST_PRICE_RUNS else 1.0
        if run in LIST_PRICE_RUNS:
            approx.add(model)
        for line in open(paths.DATA_ELICIT / "raw" / f"{run}.jsonl"):
            cost += json.loads(line)["cost_usd"] * k
            calls += 1
    rows.append((model, effort, cost))
rows.sort(key=lambda r: -r[2])  # already in the order the table sorts to
total = sum(r[2] for r in rows)
assert approx == {"Llama 3.3 70B"}, "the note under the table names Llama as the one approximate cost"

spec = {
    "title": "Which LLMs did I ask?",
    "type": "tables",
    "data": f"{NAME}.csv",
    "metadata": {
        "describe": {
            "intro": "Effort is how much a model may think before it answers. Total cost is what all of its answers came to.",
            "byline": "",
            "source-name": "My own API logs",
            "source-url": "",
            "aria-description": f"Table of the {len(rows)} language models I asked, the effort setting each ran on and its total "
                                f"API cost, from ${rows[0][2]:.2f} for {rows[0][0]} down to ${rows[-1][2]:.2f} for {rows[-1][0]}.",
        },
        "annotate": {
            "notes": f"{calls:,} API calls for ${total:.2f} in total, across memory-1, memory-2 and memory-3. "
                     "Cost is tokens used times each provider's list price. Llama's cost is approximate. "
                     "Claude Fable 5.2 answered each memory-3 question 25 times instead of 50.",
        },
        "visualize": {
            "sortTable": True,
            "sortBy": "Total cost",
            "sortDirection": "desc",
            "columns": {
                "Model": {"style": {"bold": True}},
                "Total cost": {"format": "$0.00", "showAsBar": True},
            },
        },
    },
}

out = paths.DATA_ART3 / "tables"
out.mkdir(parents=True, exist_ok=True)
with open(out / f"{NAME}.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["Model", "Effort setting", "Total cost"])
    w.writerows((model, effort, "%.2f" % cost) for model, effort, cost in rows)
(out / f"{NAME}.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
print(f"wrote {out / NAME}.csv and .json: {len(rows)} models, {calls:,} calls, ${total:.2f}")

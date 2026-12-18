"""Build the Datawrapper table "Every LLM side by side" (Part 2) in data/article3_newer_llms/tables/:
all_llms_side_by_side.csv (each LLM's mean rank with memory-1, -2 and -3, and the classic its memory-1 strategy plays
like) and its spec all_llms_side_by_side.json, which scripts/shared/datawrapper/dw.py checks and publishes.

Ranks are the "slen" rows of data/article3_newer_llms/figure_inputs/new_ranks.csv (prep_new.py): the mean rank over
all 100 no-noise tournaments, each of the five game lengths weighted equally, rounded half up. Rows are sorted by
memory-2 rank (memory-1 for models without one), Tit for Tat last for comparison. The table was first made by hand on
the 310-player field (17 Dec 2026, chart hqTFT, then all_llms_side_by_side_310.*); this script rebuilt it on the
313-player field with Claude Fable 5.2 (18 Dec 2026) under the same Datawrapper chart, so the link stays the same.
Usage: python3 all_llms_side_by_side.py"""
import csv, json, math, sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402

NAME = "all_llms_side_by_side"
TFT = "k92r"
# model as in the results, its name in the table, what its memory-1 strategy plays like (the article's words)
MODELS = [
    ("GPT-6.3 Astra", "GPT-6.3 Astra (default effort)", "close to Tit for Tat"),
    ("GPT-5", "GPT-5", "between Win-Stay Lose-Shift and Forgiver"),
    ("Claude Sonnet 4", "Claude Sonnet 4", "Forgiver"),
    ("GPT-6.1 Sol", "GPT-6.1 Sol (default effort)", "between Tit for Tat and GRIM"),
    ("Claude Sonnet 5.5 (effort xhigh)", "Claude Sonnet 5.5 (xhigh effort)", "close to GRIM"),
    ("Claude Opus 5.5", "Claude Opus 5.5 (medium effort)", "Forgiver"),
    ("Claude Fable 5.2", "Claude Fable 5.2 (high effort)", "Forgiver"),
    ("GPT-6.1 Terra", "GPT-6.1 Terra (default effort)", "close to GRIM"),
    ("GPT-4o", "GPT-4o", "GRIM"),
    ("Claude Haiku 5.5", "Claude Haiku 5.5 (medium effort)", "GRIM"),
    ("Gemini 2.5 Pro", "Gemini 2.5 Pro", "close to Win-Stay Lose-Shift"),
    ("Llama 3.3 70B", "Llama 3.3 70B", "close to Generous Tit for Tat"),
    ("Llama 3.3 70B (2026 rerun)", "Llama 3.3 70B, my answers", "between Win-Stay Lose-Shift and Forgiver"),
    ("GPT-6 Luna", "GPT-6 Luna (default effort)", "close to Always Defect"),
    ("Claude Sonnet 5.5", "Claude Sonnet 5.5 (high effort)", "close to Always Defect"),
]
PAL = ["GPT-5", "Claude Sonnet 4", "GPT-4o", "Gemini 2.5 Pro", "Llama 3.3 70B"]

r = pd.read_csv(paths.DATA_ART3 / "figure_inputs" / "new_ranks.csv")
r = r[r.setting == "slen"]
N = int(r.players.max())
rank = r.set_index(["model", "memory"]).mean_rank
half_up = lambda x: int(math.floor(x + 0.5))
cell = lambda m, k: half_up(rank[(m, k)]) if (m, k) in rank else ""
llms = set(r[r.Name.str.startswith("LLM")].model) - {"Gemini 2.5 Pro (2026 rerun)"}   # its rerun has memory-1 only
assert llms == {m for m, *_ in MODELS}, f"the table's models no longer match the field: {sorted(llms)}"
rows = [(name, like, cell(m, 1), cell(m, 2), cell(m, 3), rank.get((m, 2), rank[(m, 1)])) for m, name, like in MODELS]
rows.sort(key=lambda x: x[-1])   # by memory-2 rank, before rounding
tft = half_up(rank[(TFT, 1)])
n_llm = int(r.Name.str.startswith("LLM").sum())
best = rows[0]

spec = {
    "title": "Every LLM side by side",
    "type": "tables",
    "data": f"{NAME}.csv",
    "metadata": {
        "describe": {
            "intro": f"Mean rank out of {N} players (1 = best) over all 100 no-noise tournaments, with one, two or three "
                     "rounds of memory.",
            "byline": "",
            "source-name": f"My own tournaments (Axelrod-Python, Knight et al.'s 272 strategies plus {n_llm} LLM strategies)",
            "source-url": "",
            "aria-description": f"Table of {len(rows)} LLMs and Tit for Tat with their mean rank out of {N} for memory-1, "
                                f"memory-2 and memory-3. {best[0]} is best with memory-2 at {best[3]}th; Tit for Tat is "
                                f"{tft}th.",
        },
        "annotate": {
            "notes": "Sorted by memory-2 rank. " + ", ".join(PAL[:-1]) + f" and {PAL[-1]} use the strategies published by "
                     "Pal et al. 2026, which have no memory-3 version. Effort is each API's default unless it says "
                     "otherwise. Claude Fable 5.2's memory-3 strategy comes from 25 answers per question, the others from 50.",
        },
        "visualize": {
            "sortTable": False,
            "columns": {
                "LLM": {"style": {"bold": True}},
                "Memory-1": {"format": "0"},
                "Memory-2": {"format": "0"},
                "Memory-3": {"format": "0"},
            },
        },
    },
}

out = paths.DATA_ART3 / "tables"
with open(out / f"{NAME}.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["LLM", "Plays like (memory-1)", "Memory-1", "Memory-2", "Memory-3"])
    w.writerows(row[:5] for row in rows)
    w.writerow(["Tit for Tat, for comparison", "", tft, "", ""])
(out / f"{NAME}.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")
print(f"wrote {out / NAME}.csv and .json: {len(rows)} LLMs out of {N} players, Tit for Tat {tft}")

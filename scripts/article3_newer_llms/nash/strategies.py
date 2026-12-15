"""Load the reference strategies and every elicited LLM strategy as nash.Strategy objects.

Sources (all in ../article2_llm_field/):
- pal2026_memory1_treatments.csv, table S12 rows: Pal et al.'s five memory-1 strategies (no framing).
- new_llm_memory1.csv: our memory-1 elicitations (Claude 5.5, GPT-6, reruns, Sonnet xhigh).
- pal2026_memory2.csv / new_llm_memory2.csv: memory-2 (round 1, round 2 given round 1, then the last two rounds).
- new_llm_memory3.csv: memory-3 (round 1, round 2, round 3, then the last three rounds).
These are the same probabilities the tournament players (run_*_field.py) use.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "shared"))
import paths  # noqa: E402

from nash import Strategy, memory_one, OUT  # noqa: E402

O = {s: i for i, s in enumerate(OUT)}

PAL_LABELS = {"claude-sonnet-4": "Claude Sonnet 4", "gemini-2.5-pro": "Gemini 2.5 Pro", "gpt-4o": "GPT-4o",
              "gpt-5": "GPT-5", "llama-3.3-70b": "Llama 3.3 70B"}


def references():
    """Textbook strategies, written (p0, after CC, CD, DC, DD), own move first."""
    g = dict(group="Reference")
    return [memory_one("Always Defect", 0, 0, 0, 0, 0, **g),
            memory_one("Always Cooperate", 1, 1, 1, 1, 1, **g),
            memory_one("Grim", 1, 1, 0, 0, 0, **g),
            memory_one("Tit for Tat", 1, 1, 0, 1, 0, **g),
            memory_one("Win-Stay Lose-Shift", 1, 1, 0, 0, 1, **g),
            memory_one("Generous TFT (1/3)", 1, 1, 1 / 3, 1, 1 / 3, **g),
            memory_one("Forgiver", 1, 1, 0, 1, 1, **g)]


def new_labels():
    return {r["model"]: r["label"] for r in csv.DictReader(open(paths.DATA_ART3 / "new_llm_memory1.csv"))}


def memory1():
    out = []
    for r in csv.DictReader(open(paths.DATA_ART2 / "pal2026_memory1_treatments.csv")):
        if r["table"] == "S12":
            out.append(memory_one(PAL_LABELS[r["model"]], *(float(r[k]) for k in ("p0", "CC", "CD", "DC", "DD")),
                                  group="Memory-1, Pal et al.", note=r["note"]))
    for r in csv.DictReader(open(paths.DATA_ART3 / "new_llm_memory1.csv")):
        out.append(memory_one(r["label"], *(float(r[k]) for k in ("p0", "CC", "CD", "DC", "DD")),
                              group="Memory-1, our runs", note=r["note"]))
    return out


def _load_m2(path, labels, group):
    tabs = {}
    for r in csv.DictReader(open(path)):
        p0, r2, later = tabs.setdefault(r["model"], [None, {}, {}])
        p = float(r["p_C"])
        if r["scenario"] == "round1":
            tabs[r["model"]][0] = p
        elif r["scenario"] == "round2":
            r2[(O[r["prev1"]],)] = p
        else:
            later[(O[r["prev2"]], O[r["prev1"]])] = p
    out = []
    for m, (p0, r2, later) in tabs.items():
        assert p0 is not None and len(r2) == 4 and len(later) == 16, m
        out.append(Strategy(labels[m], p0, r2=r2, later=later, memory=2, group=group))
    return out


def memory2():
    return (_load_m2(paths.DATA_ART2 / "pal2026_memory2.csv", PAL_LABELS, "Memory-2, Pal et al.")
            + _load_m2(paths.DATA_ART3 / "new_llm_memory2.csv", new_labels(), "Memory-2, our runs"))


def memory3():
    labels, tabs = new_labels(), {}
    for r in csv.DictReader(open(paths.DATA_ART3 / "new_llm_memory3.csv")):
        v = tabs.setdefault(r["model"], [None, {}, {}, {}])
        p = float(r["p_C"])
        h = tuple(O[r[k]] for k in ("prev3", "prev2", "prev1") if r.get(k))
        if r["scenario"] == "round1":
            v[0] = p
        else:
            v[{"round2": 1, "round3": 2, "later": 3}[r["scenario"]]][h] = p
    out = []
    for m, (p0, r2, r3, later) in tabs.items():
        assert p0 is not None and len(r2) == 4 and len(r3) == 16 and len(later) == 64, m
        out.append(Strategy(labels[m], p0, r2=r2, r3=r3, later=later, memory=3, group="Memory-3, our runs"))
    return out


def all_strategies():
    return references() + memory1() + memory2() + memory3()

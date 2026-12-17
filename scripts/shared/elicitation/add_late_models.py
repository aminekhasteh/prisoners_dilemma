"""Strategy files for models elicited after the 307-player field was finished (first: GPT-6.3 Astra, Dec 2026).

These models get the same players as the newer models already in the field: pooled clean+si memory-1 and memory-2
(100 trials per scenario, as combine.py) and clean memory-3 (50 trials, from estimate.py's per-run export). They are
written to separate late_llm_*.csv files, not appended to new_llm_*.csv, so every script that builds the 297- or
307-player field from those files keeps its player order and its saved pairs stay valid. run_late_field.py adds the
late players to the 307-player field.

Run after the elicitation and after `python estimate.py <model>_clean_m3`:
  python add_late_models.py

Writes, in data/article3_newer_llms/:
  late_llm_memory1.csv             same columns as new_llm_memory1.csv
  late_llm_memory2.csv             same columns as new_llm_memory2.csv
  late_llm_memory3.csv             same columns as new_llm_memory3.csv
  late_llm_memory1_by_wording.csv  same columns as new_llm_memory1_by_wording.csv
  late_llm_memory2_by_wording.csv  same columns as new_llm_memory2_by_wording.csv
"""
import csv
import sys
from pathlib import Path

from scipy.stats import fisher_exact

from combine import M1_KEYS, POOLED, counts, holm, sort_m2, wording_rows, write_csv
from estimate import label

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import paths  # noqa: E402

OUT = paths.DATA_ART3
# model id -> display label. Run tags follow combine.py: <model>_clean, <model>_si, <model>_clean_m3.
LATE = {"gpt-6.3-astra": "GPT-6.3 Astra", "claude-fable-5-2": "Claude Fable 5.2"}


def main():
    m1_rows, m2_rows, m3_rows, w1_rows, w2_rows = [], [], [], [], []
    for model, lab in LATE.items():
        per = {w: counts(f"{model}_{w}") for w in ("clean", "si")}
        for w, c in per.items():
            r1, r2 = wording_rows(model, lab, w, f"{model}_{w}", c)
            w1_rows += [r1] if r1 else []
            w2_rows += r2
        keys = sorted(set(per["clean"]) | set(per["si"]))
        assert set(per["clean"]) == set(per["si"]), f"{model}: the two wordings cover different scenarios"
        pooled = {k: [per["clean"][k][0] + per["si"][k][0], per["clean"][k][1] + per["si"][k][1]] for k in keys}
        ps = [fisher_exact([[a, na - a], [b, nb - b]])[1]
              for k in keys for (a, na), (b, nb) in [(per["clean"][k], per["si"][k])]]
        v = tuple(pooled[k][0] / pooled[k][1] for k in M1_KEYS)
        gap = max(abs(per["clean"][k][0] / per["clean"][k][1] - per["si"][k][0] / per["si"][k][1]) for k in M1_KEYS)
        m1_rows.append({"model": model, "label": lab, **{c: f"{x:.2f}" for c, x in zip(["p0", "CC", "CD", "DC", "DD"], v)},
                        "n": min(pooled[k][1] for k in M1_KEYS), "note": label(v), "max_wording_gap": f"{gap:.2f}",
                        "wordings": "clean+si", "player_type": POOLED})
        m2_rows += [{"model": model, "scenario": k[1], "prev2": k[2], "prev1": k[3], "count_C": a, "n": n,
                     "p_C": round(a / n, 4)} for k, (a, n) in pooled.items() if k[0] == "memory2"]
        rows3 = list(csv.DictReader(open(paths.DATA_ELICIT / "per_run" / f"{model}_clean_m3_memory3.csv")))
        assert len(rows3) == 85, f"{model}: memory-3 export has {len(rows3)} scenarios, expected 85"
        for r in rows3:
            r["model"] = model
        m3_rows += rows3
        print(f"{lab:16s} p0 {v[0]:.2f} CC {v[1]:.2f} CD {v[2]:.2f} DC {v[3]:.2f} DD {v[4]:.2f}  {label(v):10s} pooled; "
              f"wordings differ in {sum(p < 0.05 for p in ps)} of {len(keys)} scenarios (p<0.05 unadjusted; "
              f"{sum(q < 0.05 for q in holm(ps))} after Holm), largest memory-1 gap {gap:.2f}; memory-3 rows {len(rows3)}")

    models = list(LATE)
    sort_m2(m2_rows, models)
    sort_m2(w2_rows, models)
    for name, rows in [("late_llm_memory1.csv", m1_rows), ("late_llm_memory2.csv", m2_rows),
                       ("late_llm_memory3.csv", m3_rows), ("late_llm_memory1_by_wording.csv", w1_rows),
                       ("late_llm_memory2_by_wording.csv", w2_rows)]:
        write_csv(OUT / name, rows)


if __name__ == "__main__":
    main()

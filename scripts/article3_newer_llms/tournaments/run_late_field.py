"""Article 2 Part 2: add models elicited after the 307-player field (late_llm_*.csv, first GPT-6.3 Astra) to it.

The first 307 players are built exactly as in run_m3_field.py (same files, same order), so every older pair file
still lines up. Each late model then adds three players at index 307 on, in this order: "LLM: <label>" (pooled
memory-1), "LLM-m2: <label>" (pooled memory-2) and "LLM-m3: <label>" (clean memory-3). With GPT-6.3 Astra alone:
310 players.

Only the late players' matches are played: against the 307 and among themselves (3 x 307 + 3 = 924 pairs per
tournament with one late model). The rest is read from the older pair files: field_277_pal_m1, field_282_pal_m2,
field_297_intermediate and field_307_final.

Late models already played in an earlier late run keep their indices, and their pairs are read from that run's folder
(--prev-late-out, with --prev-late players) instead of being played again. Second late model, Claude Fable 5.2: the
first 3 late players (GPT-6.3 Astra) come from field_310_astra, and only Fable's 3 x 310 + 3 = 933 pairs are played,
into field_313_fable. For the Astra-only run use --prev-late 0 --out .../field_310_astra.

Usage (axelrod venv, OPENBLAS_NUM_THREADS=1):
  python run_late_field.py standard --turns 63
  python run_late_field.py noise5
Outputs in results/article3_newer_llms/field_313_fable/: pairs/ (resumable jsonl), <condition>_per_tournament.csv,
<condition>_summary.csv."""
import argparse, re, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_ART2_TOURN)
sys.path.insert(0, str(HERE))

import run_llm_field as base  # noqa: E402
import run_m2_field as m2f  # noqa: E402
import run_m3_field as m3f  # noqa: E402  (installs the memory-3 player in base.make_player / spec_params)
import run_new_field as newf  # noqa: E402


def late_specs(args):
    """The late players' specs in field order. Fills m2f.M2 and m3f.M3 with the late models' vectors."""
    m1 = newf.load_memory1(args.late_m1)
    m2 = m2f.load_memory2(args.late_m2)
    m3 = m3f.load_memory3(args.late_m3)
    assert set(m2) == set(m3) == {r[0] for r in m1}, "late models must have memory-1, memory-2 and memory-3 rows"
    clash = (set(m2) & set(m2f.M2)) | (set(m3) & set(m3f.M3))
    assert not clash, f"late models already in the 307-player field: {clash}"
    m2f.M2.update(m2)
    m3f.M3.update(m3)
    specs = []
    for model, lab, p0, fv in m1:
        specs += [(f"LLM: {lab}", "llm", (p0, fv), False), (f"LLM-m2: {lab}", "m2", model, False),
                  (f"LLM-m3: {lab}", "m3", model, False)]
    return specs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("condition", choices=base.CONDITIONS)
    ap.add_argument("--turns", type=int, nargs="+")
    ap.add_argument("--seeds", type=int, nargs="+")
    ap.add_argument("--reps", type=int, default=250)
    ap.add_argument("--processes", type=int, default=4)
    ap.add_argument("--old-reps", type=int, default=250, help="repetitions in the older pair files")
    ap.add_argument("--m1-out", type=Path, default=paths.RES_ART2 / "field_277_pal_m1")
    ap.add_argument("--m2-out", type=Path, default=paths.RES_ART2 / "field_282_pal_m2")
    ap.add_argument("--new-out", type=Path, default=paths.RES_ART3 / "field_297_intermediate")
    ap.add_argument("--m3-out", type=Path, default=paths.RES_ART3 / "field_307_final")
    ap.add_argument("--new-m1", type=Path, default=paths.DATA_ART3 / "new_llm_memory1.csv")
    ap.add_argument("--new-m2", type=Path, default=paths.DATA_ART3 / "new_llm_memory2.csv")
    ap.add_argument("--new-m3", type=Path, default=paths.DATA_ART3 / "new_llm_memory3.csv")
    ap.add_argument("--late-m1", type=Path, default=paths.DATA_ART3 / "late_llm_memory1.csv")
    ap.add_argument("--late-m2", type=Path, default=paths.DATA_ART3 / "late_llm_memory2.csv")
    ap.add_argument("--late-m3", type=Path, default=paths.DATA_ART3 / "late_llm_memory3.csv")
    ap.add_argument("--prev-late-out", type=Path, default=paths.RES_ART3 / "field_310_astra",
                    help="folder of an earlier late run whose late players are reused")
    ap.add_argument("--prev-late", type=int, default=3, help="late players already played in --prev-late-out")
    for k, v in base.DEFAULTS.items():
        ap.add_argument(f"--{k}", type=Path, default=paths.RES_ART3 / "field_313_fable" if k == "out" else v)
    args = base.ARGS = ap.parse_args()
    noise, folder, lengths = base.CONDITIONS[args.condition]
    turns_list = args.turns or lengths
    seeds = args.seeds or sorted({int(m.group(1)) for f in (args.knight / folder).glob(f"full_{turns_list[0]}_turns_*_seed_summary.csv")
                                  if (m := re.search(r"_(\d+)_seed_summary", f.name))})

    specs, n_old, pal1, pal2, new, m3 = m3f.build_field(args, folder)
    assert len(specs) == 307, len(specs)
    specs += late_specs(args)
    late = range(m3.stop, len(specs))
    prev = range(late.start, late.start + args.prev_late)   # already played in --prev-late-out
    todo = range(prev.stop, late.stop)                      # played here
    assert len(todo) > 0, "no new late players"
    names = [s[0] for s in specs]
    assert len(set(names)) == len(names), "duplicate player names"
    base.SPECS = specs
    base.limit_meta_teams(specs)
    for s in specs:
        base.make_player(s)
    kind = {i: {"llm": 1, "m2": 2, "m3": 3}[s[1]] for i, s in enumerate(specs) if s[1] in ("llm", "m2", "m3")}
    source = {i: ("Pal et al. 2026" if i < new.start else "new elicitation" if i < late.start
                  else "new elicitation (late)") for i in kind}

    args.out.mkdir(parents=True, exist_ok=True); (args.out / "pairs").mkdir(exist_ok=True)
    tag = args.condition if args.reps == 250 else f"{args.condition}_{args.reps}reps"
    want_old = {"m1": 5 * n_old + 10, "m2": 5 * (n_old + 5) + 10,
                "new": len(new) * pal2.stop + len(new) * (len(new) - 1) // 2,
                "m3": len(m3) * new.stop + len(m3) * (len(m3) - 1) // 2,
                "late": len(prev) * late.start + len(prev) * (len(prev) - 1) // 2}
    per_t, skipped = [], []
    for turns in turns_list:
        for seed in seeds:
            stem, knight_reps = base.knight_files(folder, turns, seed)
            tasks = [(i, j, turns, noise, seed, args.reps) for i in todo for j in range(len(specs)) if j < todo.start or j > i]
            print(f"{args.condition} late: {turns} turns, seed {seed}, {len(tasks)} pairs x {args.reps} reps", flush=True)
            t0 = time.time()
            fname = f"{args.condition}_{turns}t_seed{seed}_{args.reps}reps.jsonl"
            got = base.run_pairs(tasks, args.out / "pairs" / fname)
            wanted = {(t[0], t[1]) for t in tasks}
            pairs = {k: v for k, v in got.items() if k in wanted}
            print(f"  done in {time.time() - t0:.0f} s wall", flush=True)
            oname = f"{args.condition}_{turns}t_seed{seed}_{args.old_reps}reps.jsonl"
            old = {"m1": {k: v for k, v in m2f.read_pairs(args.m1_out / "pairs" / oname).items()
                          if k[0] in pal1 and k[1] < pal2.start},
                   "m2": {k: v for k, v in m2f.read_pairs(args.m2_out / "pairs" / oname).items()
                          if k[0] in pal2 and k[1] < new.start},
                   "new": {k: v for k, v in m2f.read_pairs(args.new_out / "pairs" / oname).items()
                           if k[0] in new and k[1] < m3.start},
                   "m3": {k: v for k, v in m2f.read_pairs(args.m3_out / "pairs" / oname).items()
                          if k[0] in m3 and k[1] < late.start},
                   "late": {k: v for k, v in m2f.read_pairs(args.prev_late_out / "pairs" / oname).items()
                            if k[0] in prev and k[1] < prev.stop} if prev else {}}
            if any(len(old[k]) != want_old[k] for k in old):
                print("  older pairs missing (" + ", ".join(f"{k} {len(old[k])} of {want_old[k]}" for k in old) +
                      "); run the earlier scripts first", flush=True)
                skipped.append((turns, seed, "older pairs missing"))
                continue
            for v in old.values():
                pairs.update(v)
            for row in base.combine(pairs, n_old, turns, stem, knight_reps):
                i = names.index(row["Name"])
                row["memory"] = kind.get(i, ""); row["source"] = source.get(i, "")
                per_t.append(dict(condition=args.condition, noise=noise, turns=turns, seed=seed, reps=args.reps, **row))
            base.write(args.out / f"{tag}_per_tournament.csv", per_t)

    by = {}
    for r in per_t:
        by.setdefault(r["Name"], []).append(r)
    summ = [dict(Name=n, llm=rs[0]["llm"], memory=rs[0]["memory"], source=rs[0]["source"], tournaments=len(rs),
                 **{k: float(np.mean([r[k] for r in rs])) for k in
                    ["mean_score", "median_score", "rank", "normalized_rank", "cooperation_rate"]})
            for n, rs in by.items()]
    summ.sort(key=lambda r: r["normalized_rank"])
    complete = base.coverage(per_t, turns_list, seeds, skipped)
    if summ:
        base.write(args.out / base.summary_name(tag, complete), summ)
    print(f"\n{args.condition}: LLM players among {len(specs)}")
    for r in summ:
        if r["llm"]:
            print(f"  {r['Name']:36} rank {r['rank']:6.1f}  norm rank {r['normalized_rank']:.3f}  "
                  f"score {r['mean_score']:.3f}  coop {r['cooperation_rate']:.3f}")
    if not complete:
        sys.exit(1)


if __name__ == "__main__":
    main()

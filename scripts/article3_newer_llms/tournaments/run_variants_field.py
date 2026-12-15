"""Article 2 follow-ups C2 and C3: drop modified copies of one chatbot strategy into the final 307-player field.

A variant replaces its target player and nobody else: it plays the target's 306 games, with the target's per-pair
seeds (common random numbers, so a variant that never reaches a changed history plays move-for-move the same games),
and everyone's totals are recomputed with the variant's games in place of the target's. Every other game is read from
the saved pair files and Knight's data, so a tournament costs 306 pairs per variant. Before any variant is scored, the
unmodified field is rebuilt from those files and checked against results_m3/<condition>_per_tournament.csv.

C2, bootstrap (--bootstrap B): B resampled copies of each target. Every probability cell is redrawn from its answer
count k out of n. --method jeffreys (default) draws p ~ Beta(k + 1/2, n - k + 1/2), the Jeffreys posterior, so a cell
answered 0/100 still varies a little (a plain binomial resample would keep it at exactly 0, which hides exactly the
uncertainty the audit flagged); --method binomial draws k* ~ Binomial(n, k/n) and uses k*/n.
C3, ablations (--ablations): one copy per ablation in ABLATIONS, each changing one or a few cells.

Targets and ablations are keyed by short names (TARGETS, ABLATIONS); --targets / --ablations pick a subset.

Usage (axelrod venv, OPENBLAS_NUM_THREADS=1):
  python run_variants_field.py standard --turns 63 --bootstrap 20 --processes 16
  python run_variants_field.py noise5 --ablations all --processes 16
  python run_variants_field.py standard --turns 63 --seeds 0 --reps 10 --bootstrap 2 --out /tmp/x   # timing
Outputs in results_variants/: variants.json (every variant's probabilities), pairs/ (resumable jsonl),
<condition>_per_tournament.csv (one row per variant and tournament) and <condition>_summary.csv."""
import argparse, copy, csv, json, os, re, sys, time
import multiprocessing as mp
from collections import defaultdict
from pathlib import Path

import numpy as np
import axelrod as axl

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_ART2_TOURN)

import run_llm_field as base  # noqa: E402
import run_m2_field as m2f  # noqa: E402
import run_m3_field as m3f  # noqa: E402

C, D = axl.Action.C, axl.Action.D
OUT = {"CC": (C, C), "CD": (C, D), "DC": (D, C), "DD": (D, D)}                      # (own, opponent)
TFT = "k92r"

# short name: (player in the 307 field, answers per probability cell)
TARGETS = {"gpt5-m1": ("LLM: GPT-5", 50),                                         # Pal et al., 50 answers
           "gpt5-m2": ("LLM-m2: GPT-5", 50),
           "gpt4o-m1": ("LLM: GPT-4o", 50),                                       # control: a clean GRIM
           "opus-m2": ("LLM-m2: Claude Opus 5.5", 100),                           # pooled wordings
           "opus-m3": ("LLM-m3: Claude Opus 5.5", 50),
           "sonnet-xhigh-m1": ("LLM: Claude Sonnet 5.5 (effort xhigh)", 50),
           # The rest of Pal et al.'s five. Append only: a target's position sets its resampling seed.
           "sonnet4-m1": ("LLM: Claude Sonnet 4", 50), "sonnet4-m2": ("LLM-m2: Claude Sonnet 4", 50),
           "gemini-m1": ("LLM: Gemini 2.5 Pro", 50), "gemini-m2": ("LLM-m2: Gemini 2.5 Pro", 50),
           "llama-m1": ("LLM: Llama 3.3 70B", 50), "llama-m2": ("LLM-m2: Llama 3.3 70B", 50),
           "gpt4o-m2": ("LLM-m2: GPT-4o", 50)}


def _set_last(v, last, p):
    """Memory-2: every cell whose last round is `last` (the round-2 cell and the four later cells)."""
    v[1][OUT[last]] = p
    for h in v[2]:
        if h[-1] == OUT[last]:
            v[2][h] = p


def _set_later(v, hist, p):
    """Memory-2: one later-round cell, e.g. ("DC", "CD") = two rounds ago DC, last round CD."""
    v[2][tuple(OUT[x] for x in hist)] = p


# short name: (target, description, function editing a deep copy of the target's probabilities)
ABLATIONS = {
    "opus-m2-no-apology": ("opus-m2", "P(C) = 0 after any round it defected on a cooperator (last round DC)",
                           lambda v: _set_last(v, "DC", 0.0)),
    "opus-m2-no-dc-cd": ("opus-m2", "P(C | DC then CD) = 0",
                         lambda v: _set_later(v, ("DC", "CD"), 0.0)),
    "opus-m2-no-both": ("opus-m2", "both of the above",
                        lambda v: (_set_last(v, "DC", 0.0), _set_later(v, ("DC", "CD"), 0.0))),
    "sonnet-xhigh-m1-no-dd": ("sonnet-xhigh-m1", "P(C | DD) = 0 (was 0.08)",
                              lambda v: v[1].__setitem__(3, 0.0)),
    "gpt5-m2-dddd-1": ("gpt5-m2", "P(C | DD then DD) = 1 (was 0.62), as in its memory-1 answers",
                       lambda v: _set_later(v, ("DD", "DD"), 1.0)),
}


def probs(spec):
    """A target's probabilities as a mutable structure: memory-1 [p0, [CC, CD, DC, DD]], memory-2 [p0, {o: p},
    {(o, o): p}], memory-3 [p0, {o: p}, {(o, o): p}, {(o, o, o): p}]."""
    name, kind, arg, _ = spec
    if kind == "llm":
        return [arg[0], list(arg[1])]
    src = m2f.M2[arg] if kind == "m2" else m3f.M3[arg]
    return [src[0], *[dict(d) for d in src[1:]]]


def cells(v):
    """(getter, setter) over every probability in a probs() structure."""
    out = [(lambda: v[0], lambda p: v.__setitem__(0, p))]
    for part in v[1:]:
        for k in (range(len(part)) if isinstance(part, list) else list(part)):
            out.append((lambda part=part, k=k: part[k], lambda p, part=part, k=k: part.__setitem__(k, p)))
    return out


def resample(v, n, rng, method):
    w = copy.deepcopy(v)
    for get, put in cells(w):
        k = round(get() * n)
        assert abs(k / n - get()) < 0.006, f"probability {get()} is not a count out of {n}"
        put(float(rng.beta(k + 0.5, n - k + 0.5)) if method == "jeffreys" else float(rng.binomial(n, k / n) / n))
    return w


def register(spec, key, v):
    """A field spec for probabilities v, under a new model key for memory-2/3 players."""
    name, kind, _, slow = spec
    if kind == "llm":
        return (name, "llm", (v[0], tuple(v[1])), slow)
    if kind == "m2":
        m2f.M2[key] = tuple(v)
        return (name, "m2", key, slow)
    m3f.M3[key] = tuple(v)
    return (name, "m3", key, slow)


def play_variant(task):
    """base.play_pair with the seeds of pair (i, j) but players SPECS[pi], SPECS[pj] (one of them a variant)."""
    vid, i, j, pi, pj, turns, noise, seed, reps = task
    a, b = base.make_player(base.SPECS[pi]), base.make_player(base.SPECS[pj])
    scores = np.zeros((reps, 2), dtype=np.int64); coop = np.zeros(2, dtype=np.int64)
    for r in range(reps):
        s = int(np.random.SeedSequence([seed, turns, round(noise * 1000), i, j, r]).generate_state(1)[0])
        m = axl.Match((a, b), turns=turns, noise=noise, seed=s, match_attributes={"length": float("inf")})
        for x, y in m.play():
            p = base.PAYOFF[(x, y)]
            scores[r, 0] += p[0]; scores[r, 1] += p[1]
            coop[0] += x == C; coop[1] += y == C
    return dict(variant=vid, i=i, j=j, scores=scores.tolist(), coop=coop.tolist())


def field_pairs(args, cond, turns, seed, ranges):
    """Every saved pair of the 307 field for one tournament, as run_m3_field.py combines them."""
    n_old, pal1, pal2, new, m3 = ranges
    name = f"{cond}_{turns}t_seed{seed}_250reps.jsonl"
    root = args.pairs_root
    pairs = {k: v for k, v in m2f.read_pairs(root / paths.TOURNAMENT_GROUPS["pal_m1"][0] / "pairs" / name).items()
             if k[0] in pal1 and k[1] < pal2.start}
    pairs.update({k: v for k, v in m2f.read_pairs(root / paths.TOURNAMENT_GROUPS["pal_m2"][0] / "pairs" / name).items()
                  if k[0] in pal2 and k[1] < new.start})
    pairs.update({k: v for k, v in m2f.read_pairs(root / paths.TOURNAMENT_GROUPS["new"][0] / "pairs" / name).items()
                  if k[0] in new and k[1] < m3.start})
    pairs.update({k: v for k, v in m2f.read_pairs(root / paths.TOURNAMENT_GROUPS["new_m3"][0] / "pairs" / name).items()
                  if k[0] in m3 and (k[1] < m3.start or k[1] > k[0])})
    N = m3.stop
    want = N * (N - 1) // 2 - n_old * (n_old - 1) // 2
    if len(pairs) != want:
        sys.exit(f"{cond} {turns}t seed {seed}: {len(pairs)} saved pairs, expected {want}")
    return pairs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("condition", choices=base.CONDITIONS)
    ap.add_argument("--turns", type=int, nargs="+")
    ap.add_argument("--seeds", type=int, nargs="+")
    ap.add_argument("--reps", type=int, default=250, help="repetitions per variant pair (the field's pairs have 250)")
    ap.add_argument("--processes", type=int, default=4)
    ap.add_argument("--targets", nargs="+", choices=list(TARGETS), default=list(TARGETS), help="for --bootstrap")
    ap.add_argument("--bootstrap", type=int, default=0, metavar="B", help="resampled copies per target")
    ap.add_argument("--method", choices=["jeffreys", "binomial"], default="jeffreys")
    ap.add_argument("--boot-seed", type=int, default=2026)
    ap.add_argument("--ablations", nargs="+", choices=["all", *ABLATIONS], default=[])
    ap.add_argument("--pairs-root", type=Path, default=next(
        (p for p in (paths.RESULTS, base.MAIN / "results")
         if (p / paths.TOURNAMENT_GROUPS["new_m3"][0] / "pairs").exists()), paths.RESULTS),
        help="folder holding article*/field_*/pairs of the 307-field runs")
    ap.add_argument("--new-m1", type=Path, default=paths.DATA_ART3 / "new_llm_memory1.csv")
    ap.add_argument("--new-m2", type=Path, default=paths.DATA_ART3 / "new_llm_memory2.csv")
    ap.add_argument("--new-m3", type=Path, default=paths.DATA_ART3 / "new_llm_memory3.csv")
    for k, v in base.DEFAULTS.items():
        ap.add_argument(f"--{k}", type=Path, default=paths.RES_ART3 / "variants_jeffreys" if k == "out" else v)
    args = base.ARGS = ap.parse_args()
    abl = list(ABLATIONS) if "all" in args.ablations else args.ablations
    if not args.bootstrap and not abl:
        sys.exit("nothing to do: give --bootstrap B and/or --ablations")
    noise, folder, lengths = base.CONDITIONS[args.condition]
    turns_list = args.turns or lengths
    seeds = args.seeds or sorted({int(m.group(1)) for f in (args.knight / folder).glob(f"full_{turns_list[0]}_turns_*_seed_summary.csv")
                                  if (m := re.search(r"_(\d+)_seed_summary", f.name))})

    specs, n_old, pal1, pal2, new, m3 = m3f.build_field(args, folder)
    N = len(specs)
    names = [s[0] for s in specs]
    target_idx = {t: names.index(n) for t, (n, _) in TARGETS.items()}

    # Variants: (id, target, kind, description, spec), appended to the specs so fork workers can build them.
    variants, record = [], {}
    for t in args.targets if args.bootstrap else []:
        rng = np.random.default_rng([args.boot_seed, list(TARGETS).index(t)])     # same draws whatever --targets
        v0 = probs(specs[target_idx[t]])
        for b in range(args.bootstrap):
            vid = f"{t}#boot{b:02d}"
            v = resample(v0, TARGETS[t][1], rng, args.method)
            variants.append((vid, t, "bootstrap", f"{args.method} resample {b}", register(specs[target_idx[t]], vid, v)))
            record[vid] = v
    for a in abl:
        t, desc, edit = ABLATIONS[a]
        v = copy.deepcopy(probs(specs[target_idx[t]]))
        edit(v)
        variants.append((a, t, "ablation", desc, register(specs[target_idx[t]], a, v)))
        record[a] = v
    vindex = {vid: N + k for k, (vid, *_) in enumerate(variants)}
    specs = specs + [v[4] for v in variants]
    base.SPECS = specs
    base.limit_meta_teams(specs)
    for s in specs:
        base.make_player(s)

    args.out.mkdir(parents=True, exist_ok=True); (args.out / "pairs").mkdir(exist_ok=True)
    fmt = lambda v: [x if not isinstance(x, dict) else {"".join(f"{a}{b}" for a, b in (k if isinstance(k[0], tuple) else (k,))): p
                                                         for k, p in x.items()} for x in v]
    vfile = args.out / "variants.json"
    saved = json.loads(vfile.read_text()) if vfile.exists() else {}
    meta = {vid: (t, kind, desc) for vid, t, kind, desc, _ in variants}
    for vid, v in record.items():                                   # same id must mean the same probabilities
        if vid in saved and saved[vid]["probs"] != json.loads(json.dumps(fmt(v))):
            sys.exit(f"{vid} in {vfile} has different probabilities (other --boot-seed/--method?); use a new --out")
        t, kind, desc = meta[vid]
        saved[vid] = dict(target=t, kind=kind, description=desc, probs=fmt(v))
    vfile.write_text(json.dumps(saved, indent=1))

    tag = args.condition if args.reps == 250 else f"{args.condition}_{args.reps}reps"
    ref_file = args.pairs_root / paths.TOURNAMENT_GROUPS["new_m3"][0] / f"{'standard63' if args.condition == 'standard' and turns_list == [63] else args.condition}_per_tournament.csv"
    ref = defaultdict(dict)
    for r in csv.DictReader(open(ref_file)):
        ref[(int(r["turns"]), int(r["seed"]))][r["Name"]] = (int(r["rank"]), float(r["median_score"]))
    per_path = args.out / f"{tag}_per_tournament.csv"
    per_t = [r for r in (csv.DictReader(open(per_path)) if per_path.exists() else [])
             if not (r["condition"] == args.condition and int(r["turns"]) in turns_list and int(r["seed"]) in seeds
                     and r["variant"] in vindex)]
    for turns in turns_list:
        for seed in seeds:
            stem, knight_reps = base.knight_files(folder, turns, seed)
            pairs = field_pairs(args, args.condition, turns, seed, (n_old, pal1, pal2, new, m3))
            base.SPECS = specs[:N]
            rows0 = {r["Name"]: r for r in base.combine(pairs, n_old, turns, stem, knight_reps)}
            base.SPECS = specs
            want = ref.get((turns, seed))
            if not want:
                sys.exit(f"no reference rows for {turns}t seed {seed} in {ref_file}")
            bad = [n for n, (rk, med) in want.items() if rows0[n]["rank"] != rk or abs(rows0[n]["median_score"] - med) > 1e-9]
            if bad:
                sys.exit(f"rebuilt field differs from {ref_file} for {len(bad)} players, e.g. {bad[:3]}")

            tasks = []
            for vid, t, *_ in variants:
                ti = target_idx[t]
                for (i, j) in pairs:
                    if ti in (i, j):
                        tasks.append((vid, i, j, vindex[vid] if i == ti else i, vindex[vid] if j == ti else j,
                                      turns, noise, seed, args.reps))
            partial = args.out / "pairs" / f"{args.condition}_{turns}t_seed{seed}_{args.reps}reps.jsonl"
            done = {}
            if partial.exists():
                for line in open(partial):
                    try:
                        d = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    done[(d["variant"], d["i"], d["j"])] = d
            todo = [t for t in tasks if (t[0], t[1], t[2]) not in done]
            todo.sort(key=lambda t: not (specs[t[3]][3] or specs[t[4]][3]))           # slow Meta pairs first
            print(f"{args.condition}: {turns} turns, seed {seed}: {len(variants)} variants, {len(todo)} of "
                  f"{len(tasks)} pairs to play x {args.reps} reps", flush=True)
            t0 = time.time()
            if todo:
                if partial.exists() and partial.stat().st_size and not partial.read_bytes().endswith(b"\n"):
                    with open(partial, "a") as out:
                        out.write("\n")
                with open(partial, "a") as out, mp.get_context("fork").Pool(args.processes) as pool:
                    for n, d in enumerate(pool.imap_unordered(play_variant, todo, chunksize=1), 1):
                        out.write(json.dumps(d) + "\n"); out.flush(); os.fsync(out.fileno())
                        done[(d["variant"], d["i"], d["j"])] = d
                        if n % 200 == 0 or n == len(todo):
                            print(f"  {n}/{len(todo)} pairs, {time.time() - t0:.0f} s", flush=True)

            base.SPECS = specs[:N]                                      # combine() reads names from SPECS
            for vid, t, kind, desc, _ in variants:
                ti = target_idx[t]
                pv = dict(pairs)
                for (i, j) in pairs:
                    if ti in (i, j):
                        pv[(i, j)] = done[(vid, i, j)]
                rows = {r["Name"]: r for r in base.combine(pv, n_old, turns, stem, knight_reps)}
                tn, o = names[ti], rows0[names[ti]]
                r, tft = rows[tn], rows[TFT]
                per_t.append(dict(condition=args.condition, noise=noise, turns=turns, seed=seed, reps=args.reps,
                                  target=t, player=tn, variant=vid, kind=kind,
                                  rank=r["rank"], median_score=r["median_score"], mean_score=r["mean_score"],
                                  cooperation_rate=r["cooperation_rate"],
                                  tft_rank=tft["rank"], tft_median=tft["median_score"],
                                  gap_vs_tft=r["median_score"] - tft["median_score"],
                                  original_rank=o["rank"], original_median=o["median_score"],
                                  original_gap_vs_tft=o["median_score"] - rows0[TFT]["median_score"],
                                  delta_rank=r["rank"] - o["rank"], delta_median=r["median_score"] - o["median_score"]))
            base.SPECS = specs
            base.write(per_path, per_t)
            print(f"  done in {time.time() - t0:.0f} s wall", flush=True)

    # Summary: per target and condition/length. Bootstrap: the spread across resamples of each resample's mean
    # over tournaments (5th and 95th percentiles). Ablation: mean change and in how many tournaments it went each way.
    summ = []
    key = lambda r: (r["condition"], int(r["turns"]), r["target"], r["kind"])
    groups = defaultdict(list)
    for r in per_t:
        groups[key(r)].append(r)
    for (cond, turns, t, kind), rs in sorted(groups.items()):
        f = lambda r, k: float(r[k])
        orig = np.mean([f(r, "original_rank") for r in {(r["seed"]): r for r in rs}.values()])
        ogap = np.mean([f(r, "original_gap_vs_tft") for r in {(r["seed"]): r for r in rs}.values()])
        if kind == "bootstrap":
            byv = defaultdict(list)
            for r in rs:
                byv[r["variant"]].append(r)
            mr = np.array([np.mean([f(r, "rank") for r in v]) for v in byv.values()])
            mg = np.array([np.mean([f(r, "gap_vs_tft") for r in v]) for v in byv.values()])
            summ.append(dict(condition=cond, turns=turns, target=t, variant="bootstrap", resamples=len(byv),
                             tournaments=len(rs) // len(byv), original_rank=orig, rank=mr.mean(),
                             rank_p05=np.percentile(mr, 5), rank_p95=np.percentile(mr, 95),
                             original_gap_vs_tft=ogap, gap_vs_tft=mg.mean(), gap_p05=np.percentile(mg, 5),
                             gap_p95=np.percentile(mg, 95), share_ahead_of_tft=float(np.mean(mg > 0))))
        else:
            byv = defaultdict(list)
            for r in rs:
                byv[r["variant"]].append(r)
            for vid, v in byv.items():
                dm = np.array([f(r, "delta_median") for r in v])
                summ.append(dict(condition=cond, turns=turns, target=t, variant=vid, resamples="",
                                 tournaments=len(v), original_rank=orig, rank=np.mean([f(r, "rank") for r in v]),
                                 original_gap_vs_tft=ogap, gap_vs_tft=np.mean([f(r, "gap_vs_tft") for r in v]),
                                 delta_rank=np.mean([f(r, "delta_rank") for r in v]), delta_median=dm.mean(),
                                 tournaments_better=int((dm > 0).sum()), tournaments_worse=int((dm < 0).sum())))
    if summ:
        cols = list(dict.fromkeys(k for r in summ for k in r))
        with open(args.out / f"{tag}_summary.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(summ)
    for r in summ:
        if r["variant"] == "bootstrap":
            print(f"  {r['condition']} {r['turns']}t {r['target']:18} rank {r['original_rank']:6.1f} -> 90% "
                  f"[{r['rank_p05']:.1f}, {r['rank_p95']:.1f}]  gap vs TfT {r['original_gap_vs_tft']:+.3f} -> "
                  f"[{r['gap_p05']:+.3f}, {r['gap_p95']:+.3f}], ahead in {100 * r['share_ahead_of_tft']:.0f}%")
        else:
            print(f"  {r['condition']} {r['turns']}t {r['variant']:24} rank {r['original_rank']:6.1f} -> "
                  f"{r['rank']:6.1f}  points/turn {r['delta_median']:+.4f} (better in {r['tournaments_better']}, "
                  f"worse in {r['tournaments_worse']} of {r['tournaments']})")


if __name__ == "__main__":
    main()

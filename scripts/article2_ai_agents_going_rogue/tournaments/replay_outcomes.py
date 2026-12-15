"""Article 2 follow-up C5: how GRIM (GPT-4o's vector), Forgiver (Claude Sonnet 4's vector) and Tit for Tat spend their
rounds against the 127 nasty strategies of Knight's field (Article 1's label: nasty = defects first against someone).

Part 1 quotes outcome shares (GRIM: 58% of rounds in mutual defection at 63 turns, 70% at 308; Forgiver vs Tit for
Tat: 15% vs 28% mutual defection, 27% vs 14% suckered) that the saved pair files cannot reproduce, because they keep
only scores and cooperation counts. This script replays those games and counts the four outcomes.

The games are the tournament's own: the 277-player field of run_llm_field.py (Knight's 272 + Pal's five), the same
player construction and the same per-repetition seeds (SeedSequence([seed, turns, noise, i, j, rep])), so the two LLM
players' games are move-for-move the ones in results/pairs. --pairs checks that: every replayed repetition's two
scores must equal the saved ones. Tit for Tat vs Knight's players was played by Knight with Knight's own seeds, so
its games here are a fresh replay with this script's seed scheme (Tit for Tat is deterministic, so only stochastic
opponents can differ).

Outcomes are counted from the focal player's side: CC, CD (focal cooperated, opponent defected = suckered),
DC (focal exploited the opponent), DD. Shares are pooled over rounds, opponents weighted equally (each opponent plays
the same number of rounds). points_per_turn is the focal player's mean score per turn against the nasty players.

Usage (axelrod venv, OPENBLAS_NUM_THREADS=1):
  python replay_outcomes.py --turns 63 308 --seeds 0 1 2 3 4 --reps 50 --processes 4 \
      --pairs results/pairs
Output (--out, default results/outcomes/): outcomes_per_opponent.csv, outcomes_summary.csv."""
import argparse, csv, json, sys, time
import multiprocessing as mp
from collections import Counter
from pathlib import Path

import numpy as np
import axelrod as axl

import run_llm_field as base

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "shared"))
import paths  # noqa: E402
C, D = axl.Action.C, axl.Action.D
FOCAL = {"GRIM (GPT-4o)": "LLM: GPT-4o", "Forgiver (Claude Sonnet 4)": "LLM: Claude Sonnet 4",
         "Tit for Tat (k92r)": "k92r", "Grudger (k34r)": "k34r"}
KEY = {(C, C): "CC", (C, D): "CD", (D, C): "DC", (D, D): "DD"}


def play(task):
    """Repetitions 0..reps-1 of one focal-vs-opponent pairing, with the tournament's seeds."""
    i, j, turns, seed, reps = task
    a, b = base.make_player(base.SPECS[i]), base.make_player(base.SPECS[j])
    counts, scores = Counter(), []
    for r in range(reps):
        s = int(np.random.SeedSequence([seed, turns, 0, i, j, r]).generate_state(1)[0])
        m = axl.Match((a, b), turns=turns, noise=0.0, seed=s, match_attributes={"length": float("inf")})
        sa = sb = 0
        for x, y in m.play():
            counts[KEY[(x, y)]] += 1
            p = base.PAYOFF[(x, y)]; sa += p[0]; sb += p[1]
        scores.append((sa, sb))
    return dict(i=i, j=j, turns=turns, seed=seed, counts=dict(counts), scores=scores)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--turns", type=int, nargs="+", default=[63, 308])
    ap.add_argument("--seeds", type=int, nargs="+", default=list(range(20)))
    ap.add_argument("--reps", type=int, default=250, help="repetitions 0..reps-1 of each tournament pairing")
    ap.add_argument("--processes", type=int, default=4)
    ap.add_argument("--pairs", type=Path, help="results/pairs folder of the 277 field, to check the LLM games")
    ap.add_argument("--niceness", type=Path, default=paths.DATA_ART1_272 / "niceness.csv")
    ap.add_argument("--out", type=Path, default=paths.RES_ART2 / "field_277_pal_m1" / "outcomes")
    for k, v in base.DEFAULTS.items():
        if k != "out":
            ap.add_argument(f"--{k}", type=Path, default=v)
    args = base.ARGS = ap.parse_args()

    specs = base.knight_players(args.traits)
    idx = [l.strip().strip('"') for l in open(args.knight / "full_tournament" / "players.index")]
    assert [s[0] for s in specs] == idx
    n_old = len(specs)
    specs += [(name, "llm", (p0, fv), False) for name, p0, fv in base.LLM_STRATEGIES]   # same order as the field
    base.SPECS = specs
    base.limit_meta_teams(specs)
    names = [s[0] for s in specs]
    label = {r["Name"]: r["label"] for r in csv.DictReader(open(args.niceness))}
    nasty = [k for k in range(n_old) if label[names[k]] == "nasty"]
    assert len(nasty) == 127, len(nasty)
    focal = {lab: names.index(n) for lab, n in FOCAL.items()}

    tasks = [(i, j, t, s, args.reps) for t in args.turns for s in args.seeds for i in focal.values()
             for j in nasty if j != i]
    tasks.sort(key=lambda t: not (specs[t[0]][3] or specs[t[1]][3]))            # slow Meta pairs first
    print(f"{len(tasks)} pairings x {args.reps} reps ({len(nasty)} nasty opponents, {len(focal)} focal players, "
          f"turns {args.turns}, seeds {args.seeds})", flush=True)
    t0, res = time.time(), []
    with mp.get_context("fork").Pool(args.processes) as pool:
        for n, d in enumerate(pool.imap_unordered(play, tasks, chunksize=1), 1):
            res.append(d)
            if n % 200 == 0 or n == len(tasks):
                print(f"  {n}/{len(tasks)} pairings, {time.time() - t0:.0f} s", flush=True)

    if args.pairs:                                                               # tie-out with the tournament
        checked = bad = 0
        for t in args.turns:
            for s in args.seeds:
                f = args.pairs / f"standard_{t}t_seed{s}_250reps.jsonl"
                saved = {}
                for line in open(f):
                    d = json.loads(line); saved[(d["i"], d["j"])] = d["scores"]
                for d in res:
                    if d["turns"] == t and d["seed"] == s and d["i"] >= n_old:
                        ref = saved[(d["i"], d["j"])][: args.reps]
                        checked += 1
                        bad += [list(x) for x in d["scores"]] != [list(x) for x in ref]
        print(f"tie-out with {args.pairs}: {checked} LLM pairings checked, {bad} differ", flush=True)
        if bad:
            sys.exit("replayed games differ from the tournament's; not writing results")

    args.out.mkdir(parents=True, exist_ok=True)
    inv = {v: k for k, v in focal.items()}
    agg = {}
    for d in res:
        k = (inv[d["i"]], d["j"], d["turns"])
        a = agg.setdefault(k, dict(counts=Counter(), points=0, rounds=0))
        a["counts"].update(d["counts"])
        a["points"] += sum(x for x, _ in d["scores"]); a["rounds"] += d["turns"] * len(d["scores"])
    rows = []
    for (lab, j, t), a in sorted(agg.items(), key=lambda kv: (kv[0][0], kv[0][2], names[kv[0][1]])):
        rows.append(dict(focal=lab, opponent=names[j], turns=t, seeds=len(args.seeds), reps=args.reps,
                         points_per_turn=a["points"] / a["rounds"],
                         **{f"share_{o}": a["counts"][o] / a["rounds"] for o in ("CC", "CD", "DC", "DD")}))
    base.write(args.out / "outcomes_per_opponent.csv", rows)
    summ = []
    for lab in focal:
        for t in args.turns:
            rs = [r for r in rows if r["focal"] == lab and r["turns"] == t]
            summ.append(dict(focal=lab, turns=t, opponents=len(rs), seeds=len(args.seeds), reps=args.reps,
                             points_per_turn=np.mean([r["points_per_turn"] for r in rs]),
                             **{f"share_{o}": np.mean([r[f"share_{o}"] for r in rs]) for o in ("CC", "CD", "DC", "DD")}))
    base.write(args.out / "outcomes_summary.csv", summ)
    print(f"\nagainst the {len(nasty)} nasty strategies ({len(args.seeds)} seeds x {args.reps} reps):")
    print(f"{'focal':28} {'turns':>5} {'pts/turn':>8} {'CC':>6} {'CD':>6} {'DC':>6} {'DD':>6}")
    for r in summ:
        print(f"{r['focal']:28} {r['turns']:5d} {r['points_per_turn']:8.3f} "
              + " ".join(f"{100 * r[f'share_{o}']:5.1f}%" for o in ("CC", "CD", "DC", "DD")))
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()

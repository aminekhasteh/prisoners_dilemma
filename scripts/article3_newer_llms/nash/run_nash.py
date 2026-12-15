"""Best response, self-play payoff and exploitability for every reference and LLM strategy.

Writes results/nash_all.csv (every strategy x setting) and prints the main table (delta = 0.99, noise 0/1/5%).
Settings: continuation delta in {0.99 (Pal et al.'s w = 0.01), 62/63 (expected length 63)}, noise in {0, 1%, 5%};
plus a fixed, known 63-round game (deviator knows the end; the strategy does not) at noise 0, 1% and 5%.

Usage: ~/projects/prisoners_dilemma/.venv/bin/python run_nash.py   (needs numpy only; runs in a few seconds)
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "shared"))
import paths  # noqa: E402

from nash import self_play, best_response, play, fixed_horizon, describe_policy, STATES  # noqa: E402
from strategies import all_strategies, references  # noqa: E402
TOL = 1e-6                       # gains below this (points per round) count as zero
DELTAS = {"w=0.01 (delta 0.99)": 0.99, "expected 63 rounds": 62 / 63}
NOISES = [0.0, 0.01, 0.05]
ALLD = np.zeros(len(STATES))


def rows():
    for s in all_strategies():
        for dname, d in DELTAS.items():
            for eps in NOISES:
                v_self, coop_self = self_play(s, d, eps)
                v_br, pol = best_response(s, d, eps)
                v_alld, s_vs_alld, _ = play(ALLD, s, d, eps)
                br_desc, br_coop = describe_policy(pol, s, d, eps)
                _, s_vs_br, _ = play(pol, s, d, eps)
                gain = max(v_br - v_self, 0.0)
                # how the deviator gains: at the strategy's expense ("exploit"), or by being kinder than a copy of
                # the strategy is to itself, leaving the strategy no worse off ("be kinder")
                how = "" if gain < TOL else "exploit" if s_vs_br < v_self - TOL else "be kinder"
                yield dict(strategy=s.name, group=s.group, memory=s.memory, horizon=dname, delta=round(d, 6),
                           noise=eps, self_payoff=v_self, self_coop=coop_self, best_reply_payoff=v_br,
                           gain_per_round=gain, gain_per_game=gain / (1 - d), nash=gain < TOL,
                           alld_payoff=v_alld, best_reply=br_desc, best_reply_coop=br_coop,
                           strategy_vs_best_reply=s_vs_br, how=how)
        for eps in NOISES:
            v_br, v_self = fixed_horizon(s, 63, eps)
            gain = max(v_br - v_self, 0.0)
            yield dict(strategy=s.name, group=s.group, memory=s.memory, horizon="fixed 63, end known to deviator",
                       delta="", noise=eps, self_payoff=v_self, self_coop="", best_reply_payoff=v_br,
                       gain_per_round=gain, gain_per_game=gain * 63, nash=gain < TOL, alld_payoff="",
                       best_reply="", best_reply_coop="", strategy_vs_best_reply="", how="")


def main():
    out = list(rows())
    out_dir = paths.RES_ART3 / "nash"
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "nash_all.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        for r in out:
            w.writerow({k: (f"{v:.6f}" if isinstance(v, float) else v) for k, v in r.items()})
    key = "w=0.01 (delta 0.99)"
    main_rows = [r for r in out if r["horizon"] == key]
    print(f"{'strategy':38s} {'group':22s}  self  gain/game @0%   1%    5%   how @0%  1%  5%")
    names = dict.fromkeys((r["strategy"], r["group"]) for r in main_rows)
    for n, g in names:
        rr = {r["noise"]: r for r in main_rows if r["strategy"] == n and r["group"] == g}
        print(f"{n:38s} {g:22s} {rr[0.0]['self_payoff']:5.2f} {rr[0.0]['gain_per_game']:8.2f} "
              f"{rr[0.01]['gain_per_game']:6.2f} {rr[0.05]['gain_per_game']:6.2f}   {rr[0.0]['how']:9s} {rr[0.01]['how']:9s} {rr[0.05]['how']}")


if __name__ == "__main__":
    main()

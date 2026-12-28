"""Test whether idle-gap episodes can stand in for separate agents, and retest the pause result.

The Transluce release has no session, agent, IP or URL fields. Each included report has only a
second-level timestamp, a method class (C / D1 / D2) and a templated reason. So any split into
"agents" has to come from timing alone. This script asks how far timing can take us.

Tests (all written to ``results/article4_agent_logs/validation/``):

1. ``gap_mixture.csv``: Gaussian mixtures on log10 gaps (k = 1..7, BIC) plus Hartigan's dip test.
   Is there a separate "between runs" gap mode, and does it sit near 30 minutes?
2. ``reset_by_gap.csv``: after a D1/D2 scan, how often is the next scan C, by gap length.
   If long gaps mark new runs, this "reset" rate should jump at the cutoff.
3. ``boundary_shift_test.csv``: are behaviour mixes more different across idle-gap episodes than
   across the same-sized episodes moved to random positions on the timeline (circular shift)?
4. ``simulation_abc_accepted.csv`` + ``simulation_abc_summary.json`` + ``simulation_scenarios.csv``: simulated AIHW-like logs with a known
   number of agents. (a) Named scenarios show when the 30-minute rule recovers agents.
   (b) Approximate Bayesian computation: which agent counts reproduce the observed episode counts?
5. ``pause_tests.csv``: C->D vs C->C wait, with tests that respect episodes (per-episode Wilcoxon,
   within-episode permutation, episode cluster bootstrap, mixed model) next to the old step-level
   Mann-Whitney.
6. ``switch_tests.csv``: C->D (escalation) vs D->C (de-escalation) wait. Is the pause specific to
   escalating, or does any change of type follow a pause?

This sits next to the current method; it changes nothing in segment_episodes.py or the figures.

Usage:
    python3 scripts/article4_agent_logs/validate_segmentation.py [--n-sims 20000] [--workers 4]
"""
from __future__ import annotations

import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, mannwhitneyu, wilcoxon

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))
import paths  # noqa: E402

PKG_SUBDIR = "urlquery-agent-activity-2026-09-22-v5"
STATE_MAP = {"source_request": 0, "indirection": 1, "custom_program": 2}
CUTS_MIN = (15, 30, 60)
OUT = paths.RES_ART4 / "validation"
SITES = ("AIHW", "UNM digital library", "DataUSA")  # the three incidents Transluce wrote up


def scopes(d: pd.DataFrame):
    """Yield (name, rows) for each incident site and for all 40 sources pooled."""
    for site in SITES:
        yield site, d[d["data_source"] == site]
    yield "ALL", d



# ----------------------------------------------------------------------------- data

def load_events() -> pd.DataFrame:
    pkg = paths.external_path("transluce_agent_activity") / "raw" / PKG_SUBDIR
    reports = pd.read_csv(pkg / "all-reports.csv", low_memory=False)
    sources = pd.read_csv(pkg / "report-sources.csv", low_memory=False)
    d = reports[reports["disposition"] == "included"].merge(
        sources[["report_id", "data_source"]], on="report_id", how="inner")
    d["state"] = d["broad_class"].map(STATE_MAP).astype(int)
    d["ts"] = pd.to_datetime(d["report_date_utc"], utc=True)
    d = d.sort_values(["data_source", "ts", "report_id"]).reset_index(drop=True)
    d["t"] = (d["ts"] - pd.Timestamp("1970-01-01", tz="UTC")).dt.total_seconds()
    d["gap"] = d.groupby("data_source")["t"].diff()
    return d


def add_episodes(d: pd.DataFrame, cut_min: int) -> pd.DataFrame:
    d = d.copy()
    new = d["gap"].isna() | (d["gap"] > cut_min * 60)
    d["ep"] = d["data_source"] + "_" + new.groupby(d["data_source"]).cumsum().astype(str)
    d["prev"] = d.groupby("ep")["state"].shift()
    return d


# ----------------------------------------------------------------------------- 1-3

def gap_mixture(d: pd.DataFrame) -> pd.DataFrame:
    from sklearn.mixture import GaussianMixture
    import diptest

    rng = np.random.default_rng(1)
    rows = []
    for scope, sub in scopes(d):
        g = sub["gap"].dropna().to_numpy()
        x = np.log10(g + rng.uniform(0, 1, len(g)))  # spread whole-second rounding
        dip, p_dip = diptest.diptest(x)
        fits = []
        for k in range(1, 8):
            m = GaussianMixture(k, n_init=8, random_state=0).fit(x.reshape(-1, 1))
            fits.append((m.bic(x.reshape(-1, 1)), k, m))
        bic, k, m = min(fits, key=lambda f: f[0])
        order = np.argsort(m.means_.ravel())
        grid = np.linspace(0, 7, 7001).reshape(-1, 1)
        slow = order[-1]
        takeover = 10 ** grid[np.argmax(m.predict_proba(grid)[:, slow] > 0.5)][0]
        for rank, i in enumerate(order):
            rows.append({
                "scope": scope, "n_gaps": len(g), "dip": dip, "p_dip": p_dip, "best_k": k,
                "component": rank + 1, "mean_sec": 10 ** m.means_.ravel()[i],
                "sd_log10": float(np.sqrt(m.covariances_.ravel()[i])), "weight": m.weights_[i],
                "slowest_takes_over_sec": takeover,
                "n_gaps_over_30min": int((g > 1800).sum()), "n_gaps_over_1h": int((g > 3600).sum()),
            })
    return pd.DataFrame(rows)


def reset_by_gap(d: pd.DataFrame) -> pd.DataFrame:
    d = d.copy()
    d["prev"] = d.groupby("data_source")["state"].shift()
    x = d.dropna(subset=["gap"])
    bins = [-1, 0, 5, 60, 300, 900, 1800, 3600, 21600, 1e12]
    labels = ["0s", "1-5s", "5-60s", "1-5m", "5-15m", "15-30m", "30-60m", "1-6h", ">6h"]
    rows = []
    for scope, _ in scopes(d):
        s = x if scope == "ALL" else x[x["data_source"] == scope]
        s = s.assign(gb=pd.cut(s["gap"], bins, labels=labels))
        for gb, g in s.groupby("gb", observed=True):
            after_d = g[g["prev"] > 0]
            rows.append({"scope": scope, "gap_bin": gb, "n_steps": len(g),
                         "share_same_type": (g["state"] == g["prev"]).mean(),
                         "n_after_D": len(after_d),
                         "share_reset_to_C_after_D": (after_d["state"] == 0).mean() if len(after_d) else np.nan})
    return pd.DataFrame(rows)


def boundary_shift_test(d: pd.DataFrame, n_perm: int = 2000) -> pd.DataFrame:
    return pd.concat([_boundary_shift_site(d, site, n_perm) for site in SITES], ignore_index=True)


def _boundary_shift_site(d: pd.DataFrame, site: str, n_perm: int) -> pd.DataFrame:
    a = d[d["data_source"] == site].reset_index(drop=True)
    s = a["state"].to_numpy()
    n = len(s)
    rng = np.random.default_rng(11)

    def chi2_per_scan(bounds: np.ndarray) -> float:
        seg = np.zeros(n, int)
        seg[bounds] = 1
        tab = pd.crosstab(np.cumsum(seg), s).to_numpy()
        return chi2_contingency(tab[tab.sum(1) > 0])[0] / n

    rows = []
    for cut in CUTS_MIN:
        b = np.flatnonzero(a["gap"].fillna(0).to_numpy() > cut * 60)
        obs = chi2_per_scan(b)
        null = []
        for k in rng.integers(1, n, n_perm):
            bb = np.sort((b + k) % n)
            null.append(chi2_per_scan(bb[bb > 0]))
        null = np.array(null)
        rows.append({"site": site, "cut_min": cut, "n_episodes": len(b) + 1, "chi2_per_scan_observed": obs,
                     "chi2_per_scan_null_mean": null.mean(),
                     "null_95pct": np.percentile(null, 95),
                     "p_one_sided": (np.sum(null >= obs) + 1) / (n_perm + 1)})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- 4: simulation

_SIM: dict = {}


def _sim_init(fast_gaps: np.ndarray, n_scans: int, window: float) -> None:
    _SIM.update(fast=fast_gaps, N=n_scans, T=window)


def simulate(R: int, p_pause: float, pause_min: float, rng: np.random.Generator,
             serial: bool = False) -> tuple[np.ndarray, np.ndarray]:
    """R agents. Each agent's gaps are resampled AIHW gaps of 5 min or less; a share p_pause of its
    steps are instead long pauses (lognormal, median pause_min). Agents start at uniform random
    times over the AIHW window (so they can overlap), or one after another if serial."""
    fast, N, T = _SIM["fast"], _SIM["N"], _SIM["T"]
    mu = N / R
    n = 1 + rng.negative_binomial(1.0, 1.0 / (1.0 + max(mu - 1, 1e-9)), size=R)
    starts = rng.uniform(0, T, R)
    times, labs, cur = [], [], 0.0
    for i in range(R):
        k = n[i] - 1
        gaps = rng.choice(fast, k)
        pause = rng.random(k) < p_pause
        gaps[pause] = rng.lognormal(np.log(pause_min * 60), 0.5, pause.sum())
        rel = np.concatenate([[0.0], np.cumsum(gaps)])
        if serial:
            times.append(cur + rel)
            cur += rel[-1] + rng.uniform(2, 6) * 3600
        else:
            times.append(starts[i] + rel)
        labs.append(np.full(n[i], i))
    t, lab = np.concatenate(times), np.concatenate(labs)
    o = np.argsort(t, kind="stable")
    return t[o], lab[o]


def n_episodes(t: np.ndarray, cut_min: int) -> int:
    return 1 + int((np.diff(t) > cut_min * 60).sum())


def recovery(t: np.ndarray, lab: np.ndarray, cut_min: int) -> dict:
    from sklearn.metrics import adjusted_rand_score

    ep = np.concatenate([[0], np.cumsum(np.diff(t) > cut_min * 60)])
    df = pd.DataFrame({"e": ep, "l": lab})
    R, E = df["l"].nunique(), int(ep[-1] + 1)
    return {"true_agents": R, "episodes": E, "ari": adjusted_rand_score(lab, ep),
            "share_episodes_one_agent": (df.groupby("e")["l"].nunique() == 1).mean(),
            "share_agents_split": (df.groupby("l")["e"].nunique() > 1).mean()}


def _abc_chunk(args: tuple[int, int]) -> list[dict]:
    seed, n = args
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        R = int(round(np.exp(rng.uniform(np.log(5), np.log(2000)))))
        p = rng.uniform(0, 0.08)
        m = float(np.exp(rng.uniform(np.log(5), np.log(180))))
        t, lab = simulate(R, p, m, rng)
        row = {"R": R, "p_pause": p, "pause_median_min": m,
               "gaps_over_15min": int((np.diff(t) > 900).sum())}
        for c in CUTS_MIN:
            row[f"E{c}"] = n_episodes(t, c)
        row.update({f"{k}_30m": v for k, v in recovery(t, lab, 30).items()})
        out.append(row)
    return out


def run_simulations(d: pd.DataFrame, n_sims: int, workers: int) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    a = d[d["data_source"] == "AIHW"]
    tt = np.sort(a["t"].to_numpy())[1:]  # drop the lone 18 May scan, a month before the rest
    g = np.diff(tt)
    fast = g[g <= 300].astype(float)
    window = float(tt[-1] - tt[0])
    observed = {f"E{c}": n_episodes(tt, c) for c in CUTS_MIN}
    observed["gaps_over_15min"] = int((g > 900).sum())
    _sim_init(fast, len(tt), window)

    rng = np.random.default_rng(3)
    scen_def = [
        ("A: 10 agents one after another, no long pauses", 10, 0.0, 20, True),
        ("B: 50 agents at random times, no long pauses", 50, 0.0, 20, False),
        ("C: 200 agents at random times, no long pauses", 200, 0.0, 20, False),
        ("D: 10 agents one after another, 3% of steps are ~45 min pauses", 10, 0.03, 45, True),
        ("E: 50 agents at random times, 3% of steps are ~20 min pauses", 50, 0.03, 20, False),
    ]
    scen_rows = []
    for name, R, p, m, serial in scen_def:
        r = pd.DataFrame([recovery(*simulate(R, p, m, rng, serial), 30) for _ in range(200)])
        scen_rows.append({"scenario": name, "true_agents": R, "median_episodes_30m": r["episodes"].median(),
                          "share_runs_episodes_le_agents": (r["episodes"] <= r["true_agents"]).mean(),
                          "median_ari": r["ari"].median(),
                          "median_share_episodes_one_agent": r["share_episodes_one_agent"].median(),
                          "median_share_agents_split": r["share_agents_split"].median()})

    chunks = [(100 + i, n_sims // workers) for i in range(workers)]
    with ProcessPoolExecutor(workers, initializer=_sim_init, initargs=(fast, len(tt), window)) as ex:
        sims = pd.DataFrame([row for part in ex.map(_abc_chunk, chunks) for row in part])
    dist = np.sqrt(sum((np.log(sims[f"E{c}"]) - np.log(observed[f"E{c}"])) ** 2 for c in CUTS_MIN)
                   + (np.log1p(sims["gaps_over_15min"]) - np.log1p(observed["gaps_over_15min"])) ** 2)
    sims["distance"] = dist
    sims["accepted"] = False
    sims.loc[sims.nsmallest(max(n_sims // 200, 50), "distance").index, "accepted"] = True
    return sims, pd.DataFrame(scen_rows), observed


# ----------------------------------------------------------------------------- 5-6: pause tests

def _within_episode_perm(lg: np.ndarray, flag: np.ndarray, groups: dict, rng, n_perm: int,
                         two_sided: bool) -> float:
    obs = lg[flag].mean() - lg[~flag].mean()
    hits = 0
    for _ in range(n_perm):
        f = flag.copy()
        for idx in groups.values():
            if len(idx) > 1:
                f[idx] = rng.permutation(f[idx])
        diff = lg[f].mean() - lg[~f].mean()
        hits += (abs(diff) >= abs(obs)) if two_sided else (diff >= obs)
    return (hits + 1) / (n_perm + 1)


def pause_tests(d: pd.DataFrame, n_perm: int = 2000, n_boot: int = 1000) -> pd.DataFrame:
    import statsmodels.formula.api as smf

    rng = np.random.default_rng(42)
    rows = []
    for cut in CUTS_MIN:
        e = add_episodes(d, cut)
        st = e[e["prev"] == 0].copy()
        st["esc"] = st["state"] > 0
        st["lg"] = np.log10(st["gap"] + 1)
        for scope, _ in scopes(d):
            s = (st if scope == "ALL" else st[st["data_source"] == scope]).reset_index(drop=True)
            per_ep_n = s.groupby("ep")["esc"].agg(["any", "all"])
            if s["esc"].sum() < 3 or (per_ep_n["any"] & ~per_ep_n["all"]).sum() < 2:
                rows.append({"cut_min": cut, "scope": scope, "n_C_to_D": int(s["esc"].sum()),
                             "n_C_to_C": int((~s["esc"]).sum()), "note": "too few escalations to test"})
                continue
            up, cc = s.loc[s["esc"], "gap"], s.loc[~s["esc"], "gap"]
            per_ep = s.groupby(["ep", "esc"])["lg"].median().unstack().reindex(columns=[False, True]).dropna()
            diff = per_ep[True] - per_ep[False]
            groups = s.groupby("ep").indices
            eps = list(groups)
            boot = []
            for _ in range(n_boot):
                x = s.iloc[np.concatenate([groups[eps[i]] for i in rng.integers(0, len(eps), len(eps))])]
                boot.append(x.loc[x["esc"], "gap"].median() - x.loc[~x["esc"], "gap"].median())
            try:
                mm = smf.mixedlm("lg ~ esc", s, groups=s["ep"]).fit()
                mm_ratio, mm_p = 10 ** mm.params["esc[T.True]"], mm.pvalues["esc[T.True]"]
            except Exception:  # small sites can fail to converge
                mm_ratio = mm_p = np.nan
            rows.append({
                "cut_min": cut, "scope": scope, "n_C_to_D": len(up), "n_C_to_C": len(cc),
                "median_wait_C_to_D_sec": up.median(), "median_wait_C_to_C_sec": cc.median(),
                "p_mannwhitney_steps_OLD": mannwhitneyu(up, cc).pvalue,
                "n_episodes_with_both": len(diff), "median_per_episode_ratio": 10 ** diff.median(),
                "p_wilcoxon_per_episode": wilcoxon(diff).pvalue if len(diff) >= 6 else np.nan,
                "p_permutation_within_episode": _within_episode_perm(
                    s["lg"].to_numpy(), s["esc"].to_numpy(), groups, rng, n_perm, two_sided=False),
                "boot_median_diff_lo95_sec": np.percentile(boot, 2.5),
                "boot_median_diff_hi95_sec": np.percentile(boot, 97.5),
                "mixed_model_ratio": mm_ratio,
                "p_mixed_model": mm_p,
            })
    return pd.DataFrame(rows)


def switch_tests(d: pd.DataFrame, n_perm: int = 2000) -> pd.DataFrame:
    rng = np.random.default_rng(7)
    rows = []
    for cut in CUTS_MIN:
        e = add_episodes(d, cut).dropna(subset=["prev"])
        for scope, _ in scopes(d):
            s = e if scope == "ALL" else e[e["data_source"] == scope]
            s = s[((s["prev"] == 0) & (s["state"] > 0)) | ((s["prev"] > 0) & (s["state"] == 0))].copy()
            s = s.reset_index(drop=True)
            s["up"] = s["state"] > 0
            s["lg"] = np.log10(s["gap"] + 1)
            if s["up"].sum() < 3 or (~s["up"]).sum() < 3:
                rows.append({"cut_min": cut, "scope": scope, "n_escalations_C_to_D": int(s["up"].sum()),
                             "n_deescalations_D_to_C": int((~s["up"]).sum()), "note": "too few switches to test"})
                continue
            per_ep = s.groupby(["ep", "up"])["lg"].median().unstack().reindex(columns=[False, True]).dropna()
            diff = per_ep[True] - per_ep[False]
            rows.append({
                "cut_min": cut, "scope": scope,
                "n_escalations_C_to_D": int(s["up"].sum()), "n_deescalations_D_to_C": int((~s["up"]).sum()),
                "median_wait_escalation_sec": s.loc[s["up"], "gap"].median(),
                "median_wait_deescalation_sec": s.loc[~s["up"], "gap"].median(),
                "n_episodes_with_both": len(diff), "median_per_episode_ratio": 10 ** diff.median(),
                "p_wilcoxon_per_episode": wilcoxon(diff).pvalue if len(diff) >= 6 else np.nan,
                "p_permutation_within_episode_two_sided": _within_episode_perm(
                    s["lg"].to_numpy(), s["up"].to_numpy(), s.groupby("ep").indices, rng, n_perm, True),
            })
    return pd.DataFrame(rows)


def wait_by_transition(d: pd.DataFrame) -> pd.DataFrame:
    name = {0: "C", 1: "D1", 2: "D2"}
    parts = []
    for site in SITES:
        e = add_episodes(d[d["data_source"] == site], 30).dropna(subset=["prev"])
        t = e.groupby(["prev", "state"])["gap"].agg(n="size", median_wait_sec="median",
                                                     share_same_second=lambda x: (x == 0).mean())
        t.index = [f"{name[int(i)]}->{name[int(j)]}" for i, j in t.index]
        parts.append(t.rename_axis("transition").reset_index().assign(site=site))
    return pd.concat(parts, ignore_index=True)


def behaviour_tests(d: pd.DataFrame, n_perm: int = 2000) -> pd.DataFrame:
    """Per-site behaviour at 15/30/60 min, and whether the three sites differ.

    Differences are tested by permuting whole episodes between sites (the episode, not the scan,
    is the unit), with a chi-square statistic on the pooled counts."""
    rng = np.random.default_rng(9)
    rows = []
    for cut in CUTS_MIN:
        eps = []
        for site in SITES:
            e = add_episodes(d[d["data_source"] == site], cut)
            for _, g in e.groupby("ep"):
                st = g["state"].to_numpy()
                m = np.zeros((3, 3), int)
                np.add.at(m, (st[:-1], st[1:]), 1)
                eps.append({"site": site, "n": len(st), "start_C": int(st[0] == 0), "not_start_C": int(st[0] != 0),
                            "escalate": int((st > 0).any()), "no_escalate": int(not (st > 0).any()),
                            "D_to_D": m[1:, 1:].sum(), "D_to_C": m[1:, 0].sum(),
                            "C_to_D": m[0, 1:].sum(), "C_to_C": m[0, 0]})
        eps = pd.DataFrame(eps)
        for site, g in eps.groupby("site", sort=False):
            rows.append({"cut_min": cut, "site": site, "episodes": len(g),
                         "single_scan_episodes": int((g["n"] == 1).sum()),
                         "pct_start_C": 100 * g["start_C"].mean(),
                         "pct_ever_escalate": 100 * g["escalate"].mean(),
                         "lock_in_pct_D_to_D": 100 * g["D_to_D"].sum() / max(g["D_to_D"].sum() + g["D_to_C"].sum(), 1),
                         "n_steps_from_D": int(g["D_to_D"].sum() + g["D_to_C"].sum()),
                         "pct_C_steps_that_escalate": 100 * g["C_to_D"].sum() / max(g["C_to_D"].sum() + g["C_to_C"].sum(), 1)})
        for metric, a, b in [("start_C", "start_C", "not_start_C"), ("ever_escalate", "escalate", "no_escalate"),
                             ("lock_in", "D_to_D", "D_to_C"), ("C_step_escalates", "C_to_D", "C_to_C")]:
            def stat(lab):
                tab = eps.groupby(lab)[[a, b]].sum().to_numpy(float)
                return chi2_contingency(tab + 1e-9)[0] if (tab.sum(0) > 0).all() else 0.0
            lab = eps["site"].to_numpy()
            obs = stat(lab)
            null = np.array([stat(rng.permutation(lab)) for _ in range(n_perm)])
            for big in (False, True):
                if big:  # same test on multi-scan episodes only (single scans can't escalate or lock in)
                    keep = eps["n"] > 1
                    sub, lab2 = eps[keep], eps.loc[keep, "site"].to_numpy()
                    def stat2(l):
                        tab = sub.groupby(l)[[a, b]].sum().to_numpy(float)
                        return chi2_contingency(tab + 1e-9)[0] if (tab.sum(0) > 0).all() else 0.0
                    o2 = stat2(lab2)
                    n2 = np.array([stat2(rng.permutation(lab2)) for _ in range(n_perm)])
                    rows.append({"cut_min": cut, "site": "3-site test, multi-scan episodes", "metric": metric,
                                 "chi2": o2, "p_permute_episodes": (np.sum(n2 >= o2) + 1) / (n_perm + 1)})
                else:
                    rows.append({"cut_min": cut, "site": "3-site test, all episodes", "metric": metric,
                                 "chi2": obs, "p_permute_episodes": (np.sum(null >= obs) + 1) / (n_perm + 1)})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- main

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-sims", type=int, default=20000)
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    d = load_events()
    print(f"{len(d):,} included reports, {int((d['data_source'] == 'AIHW').sum()):,} AIHW")

    steps = {
        "gap_mixture.csv": lambda: gap_mixture(d),
        "reset_by_gap.csv": lambda: reset_by_gap(d),
        "boundary_shift_test.csv": lambda: boundary_shift_test(d),
        "wait_by_transition_30m.csv": lambda: wait_by_transition(d),
        "pause_tests.csv": lambda: pause_tests(d),
        "switch_tests.csv": lambda: switch_tests(d),
        "behaviour_3sites.csv": lambda: behaviour_tests(d),
    }
    for fname, fn in steps.items():
        df = fn()
        df.to_csv(OUT / fname, index=False)
        print(f"wrote {fname}")

    sims, scen, observed = run_simulations(d, args.n_sims, args.workers)
    scen.to_csv(OUT / "simulation_scenarios.csv", index=False)
    # the accepted runs are what the write-up uses; the full 20k-row table stays out of git
    sims[sims["accepted"]].to_csv(OUT / "simulation_abc_accepted.csv", index=False)
    derived = paths.external_path("transluce_agent_activity") / "derived"
    derived.mkdir(parents=True, exist_ok=True)
    sims.to_csv(derived / "simulation_abc_all.csv", index=False)
    acc = sims[sims["accepted"]]
    summary = {
        "observed": observed, "n_sims": len(sims), "n_accepted": len(acc),
        "accepted_agents_median": float(acc["R"].median()),
        "accepted_agents_90pct": [float(acc["R"].quantile(0.05)), float(acc["R"].quantile(0.95))],
        "accepted_share_episodes_le_agents": float((acc["E30"] <= acc["true_agents_30m"]).mean()),
        "accepted_ari_median": float(acc["ari_30m"].median()),
        "accepted_ari_90pct": [float(acc["ari_30m"].quantile(0.05)), float(acc["ari_30m"].quantile(0.95))],
        "spearman_agents_vs_episodes_all_sims": float(sims[["R", "E30"]].corr("spearman").iloc[0, 1]),
    }
    pd.Series(summary).to_json(OUT / "simulation_abc_summary.json", indent=2)
    print("wrote simulation files", summary)


if __name__ == "__main__":
    main()

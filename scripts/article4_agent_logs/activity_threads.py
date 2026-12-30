"""Fingerprint-based activity threads for Article 4, next to the old 30-minute episodes.

The old method treated back-to-back scans on a site as one sender's moves. The validation
(validate_segmentation.py, fingerprint_checks.py) showed that at AIHW two tasks run side by side
and at least two senders were active at the same minutes. So this script groups scans by WHAT
THEY REQUESTED and uses time only to split a task's stream:

    activity thread = scans of one site with the same task (AIHW: PBS medicines data or Mental
    health in aged care; UNM: library item; DataUSA: data cube), split where that task's own
    stream goes quiet for more than X minutes (X = 15 / 30 / 60).

The task is read from the submitted URL and any decoded base64 page, so a direct fetch, a proxy
fetch and a custom script for the same task land in the same thread. Grouping on tunnels or
scripts was avoided on purpose: those only appear in D1/D2 scans and would make lock-in high by
construction. Scans with no readable task stay "unassigned" and are left out of thread metrics.

A thread is still not an agent: several senders on the same task can share one.

Outputs in ``results/article4_agent_logs/threads/``:

- ``coverage.csv``: how many scans have a readable task, by site and class.
- ``thread_metrics.csv``: per site, unit (old bursts vs threads), gap and C filter: number of
  units, % opening with C, % ever escalating, lock-in, and the share of D steps returning to C.
- ``lockin_tests.csv``: lock-in against chance. Null A shuffles classes inside each unit (keeps
  each unit's mix). Null B shuffles only inside each unit's 1-hour windows (also keeps slow drift
  in the mix). Also on steps more than 60 s apart (so fast same-class bursts don't drive it).
  95% interval from resampling whole units. Holm correction within two families: the 30-minute
  tests on all scans (primary) and the 15/60-minute and linked-only checks (sensitivity).
  DataUSA is left out of these tests (11 to 14 steps from D), and described only.
- ``lockin_all_sites.csv``: lock-in on the whole stream of each site with at least 10 steps from
  D (no fingerprints needed): all steps against a whole-stream shuffle, and steps more than 60 s
  apart against a within-hour shuffle. Holm-corrected across sites for each test.
- ``pause_tests_threads.csv``: C->D vs C->C wait and D->C vs C->D wait inside threads.
- ``site_comparison_threads.csv``: AIHW vs UNM (vs DataUSA where it has data) by permuting whole
  threads, Holm-corrected.

C filter "linked" keeps only direct fetches that carry a sign of an automated sender in the URL
itself (a parameter that is a cache-buster, nonce or task filter, or a host that is not the
target site: proxies, shorteners, tunnels, test pages), plus all D1 and D2 scans. "all" keeps
every scan.

Usage:
    python3 scripts/article4_agent_logs/activity_threads.py [--n-perm 2000]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, wilcoxon

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_scan_pages import pages_dir  # noqa: E402
from fingerprint_checks import blob_of, field, page_lines, task_key  # noqa: E402
from validate_segmentation import SITES, load_events  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))
import paths  # noqa: E402

OUT = paths.RES_ART4 / "threads"
CUTS_MIN = (15, 30, 60)
TARGET_HOSTS = {"AIHW": "aihw.gov.au", "UNM digital library": "unm.edu", "DataUSA": "datausa.io"}
# URL parameters that only an automated sender adds: cache-busters, nonces, run tags, dashboard filters
MARKER_PARAM = re.compile(
    r"[?&](?:uq\w*|nonce|remotenonce|redo|newscan|cb|n|t|ts|_|bust|rand|r|clip\d*|click|"
    r"lga[^=&]*|state[^=&]*|month[^=&]*|year[^=&]*|measures?|parameters\.[^=&]*|cohort|condition|"
    r"select[^=&]*|atc[^=&]*|drilldowns|cube|measures|include|locale)=", re.I)


def mark_linked(url: str | None, site: str) -> bool:
    if not isinstance(url, str) or not url:
        return False
    host = urlsplit(url).netloc.lower().rstrip(".")
    if not host.endswith(TARGET_HOSTS[site]):
        return True
    return bool(MARKER_PARAM.search(unquote(url)))


def load_scans() -> pd.DataFrame:
    d = load_events()
    d = d[d["data_source"].isin(SITES)].copy()
    pdir = pages_dir()
    urls, tasks = [], []
    for rid, site in zip(d["report_id"], d["data_source"]):
        p = pdir / f"{rid}.html"
        url = field(page_lines(p), "Submitted URL") if p.exists() else None
        urls.append(url)
        tasks.append(task_key(site, blob_of(url or "")[0]))
    d["submitted_url"], d["task"] = urls, tasks
    d["task"] = d["task"].replace({"both": None})
    d["linked"] = [s > 0 or mark_linked(u, site) for s, u, site in zip(d["state"], d["submitted_url"], d["data_source"])]
    return d.sort_values(["data_source", "ts", "report_id"]).reset_index(drop=True)


def assign_units(d: pd.DataFrame, kind: str, cut: int) -> pd.Series:
    """kind 'burst' = old method (site stream split at silences); 'thread' = task stream split at silences."""
    if kind == "burst":
        keys = ["data_source"]
        x = d
    else:
        keys = ["data_source", "task"]
        x = d[d["task"].notna()]
    gap = x.groupby(keys)["t"].diff()
    new = gap.isna() | (gap > cut * 60)
    num = new.groupby([x[k] for k in keys]).cumsum()
    lab = x[keys].astype(str).agg("|".join, axis=1) + "|" + num.astype(str)
    return lab.reindex(d.index)


def pairs_of(x: pd.DataFrame, unit: str) -> pd.DataFrame:
    x = x[x[unit].notna()].sort_values([unit, "t", "report_id"])
    nxt = x.groupby(unit)[["state", "t"]].shift(-1)
    p = pd.DataFrame({"unit": x[unit], "s0": x["state"], "s1": nxt["state"], "gap": nxt["t"] - x["t"],
                      "t0": x["t"]}).dropna()
    p["s1"] = p["s1"].astype(int)
    return p


def lockin(p: pd.DataFrame) -> float:
    fromd = p["s0"] > 0
    return float((p.loc[fromd, "s1"] > 0).mean()) if fromd.any() else np.nan


def shuffled_lockin(x: pd.DataFrame, unit: str, block: str | None, rng, n_perm: int,
                    min_gap: float = -1) -> np.ndarray:
    """Shuffle the classes inside each unit (or each unit x 1-hour block) and recompute lock-in."""
    x = x[x[unit].notna()].sort_values([unit, "t", "report_id"]).reset_index(drop=True)
    grp = x[unit] if block is None else x[unit] + "#" + (x["t"] // 3600).astype(int).astype(str)
    codes = grp.astype("category").cat.codes.to_numpy()
    st = x["state"].to_numpy()
    same_unit_next = np.r_[x[unit].to_numpy()[1:] == x[unit].to_numpy()[:-1], False]
    gap_next = np.r_[np.diff(x["t"].to_numpy()), np.inf]
    use = same_unit_next & (gap_next > min_gap)
    out = np.empty(n_perm)
    order0 = np.argsort(codes, kind="stable")
    for b in range(n_perm):
        key = codes + rng.random(len(codes))           # random order inside each group
        perm = np.argsort(key, kind="stable")
        s = st.copy()
        s[order0] = st[perm]                            # group sizes and positions kept, classes shuffled
        a, nx = s[:-1][use[:-1]], s[1:][use[:-1]]
        out[b] = (nx[a > 0] > 0).mean() if (a > 0).any() else np.nan
    return out


def unit_summary(x: pd.DataFrame, unit: str) -> dict:
    g = x[x[unit].notna()].sort_values([unit, "t", "report_id"]).groupby(unit)["state"]
    first = g.first()
    esc = g.max() > 0
    # units that open with C and later escalate: how many C scans came before the first D1/D2
    steps_to_esc = g.apply(lambda st: int(np.argmax(st.to_numpy() > 0)) if st.iloc[0] == 0 and (st > 0).any() else np.nan).dropna()
    p = pairs_of(x, unit)
    fromd = p[p["s0"] > 0]
    return {"units": int(g.ngroups), "single_scan_units": int((g.size() == 1).sum()),
            "scans_in_units": int(g.size().sum()),
            "pct_open_C": 100 * float((first == 0).mean()), "pct_ever_escalate": 100 * float(esc.mean()),
            "lock_in_pct": 100 * lockin(p), "pct_D_steps_back_to_C": 100 * float((fromd["s1"] == 0).mean()) if len(fromd) else np.nan,
            "n_steps_from_D": int(len(fromd)),
            "pct_ever_D2": 100 * float((g.max() == 2).mean()),
            "units_open_C_then_escalate": int(len(steps_to_esc)),
            "median_C_before_first_escalation": float(steps_to_esc.median()) if len(steps_to_esc) else np.nan,
            "D1_to_D1_pct": 100 * float((p.loc[p["s0"] == 1, "s1"] == 1).mean()) if (p["s0"] == 1).any() else np.nan,
            "n_steps_from_D1": int((p["s0"] == 1).sum()),
            "D2_to_D2_pct": 100 * float((p.loc[p["s0"] == 2, "s1"] == 2).mean()) if (p["s0"] == 2).any() else np.nan,
            "n_steps_from_D2": int((p["s0"] == 2).sum()),
            "pct_C_steps_escalate": 100 * float((p.loc[p["s0"] == 0, "s1"] > 0).mean()) if (p["s0"] == 0).any() else np.nan,
            "share_D_scans": float((x.loc[x[unit].notna(), "state"] > 0).mean())}


def holm(p: pd.Series) -> pd.Series:
    p = p.astype(float)
    ok = p.notna()
    v = p[ok].sort_values()
    m = len(v)
    adj = np.maximum.accumulate(np.minimum(v.to_numpy() * (m - np.arange(m)), 1.0))
    out = pd.Series(np.nan, index=p.index)
    out[v.index] = adj
    return out


def coverage(d: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (site, st), g in d.groupby(["data_source", "state"]):
        rows.append({"site": site, "class": {0: "C", 1: "D1", 2: "D2"}[st], "scans": len(g),
                     "page_found": int(g["submitted_url"].notna().sum()),
                     "task_read": int(g["task"].notna().sum()),
                     "pct_task_read": 100 * g["task"].notna().mean(),
                     "C_linked_to_automation": int(g["linked"].sum()) if st == 0 else np.nan})
    return pd.DataFrame(rows)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-perm", type=int, default=5000)
    args = ap.parse_args()
    rng = np.random.default_rng(2026)
    OUT.mkdir(parents=True, exist_ok=True)
    d = load_scans()
    coverage(d).to_csv(OUT / "coverage.csv", index=False)
    print("coverage written")

    metrics, tests, pause_rows = [], [], []
    for site in SITES:
        s_all = d[d["data_source"] == site].copy()
        for cfilter in ("all", "linked"):
            s = s_all if cfilter == "all" else s_all[s_all["linked"]].copy()
            for cut in CUTS_MIN:
                for kind in ("burst", "thread"):
                    s["unit"] = assign_units(s, kind, cut)
                    row = {"site": site, "C_filter": cfilter, "gap_min": cut, "unit_type": kind}
                    row.update(unit_summary(s, "unit"))
                    metrics.append(row)
                    if (cut != 30 and cfilter == "linked") or site == "DataUSA":
                        continue  # DataUSA has 11-14 steps from D: description only
                    p = pairs_of(s, "unit")
                    obs = lockin(p)
                    for null_name, block in (("A: shuffle within unit", None), ("B: shuffle within unit-hour", "h")):
                        for min_gap in (-1, 60):
                            pp = p if min_gap < 0 else p[p["gap"] > min_gap]
                            o = lockin(pp)
                            null = shuffled_lockin(s, "unit", block, rng, args.n_perm, min_gap)
                            null = null[~np.isnan(null)]
                            if len(null) == 0 or np.isnan(o):
                                continue
                            # cluster bootstrap of observed lock-in, resampling whole units
                            units = pp["unit"].unique()
                            gidx = pp.groupby("unit").indices
                            boots = []
                            for _ in range(500):
                                pick = rng.choice(units, len(units))
                                bb = pp.iloc[np.concatenate([gidx[u] for u in pick])]
                                boots.append(lockin(bb))
                            tests.append({"site": site, "C_filter": cfilter, "gap_min": cut, "unit_type": kind,
                                          "null": null_name, "steps": "all" if min_gap < 0 else "gap > 60 s",
                                          "n_steps_from_D": int((pp["s0"] > 0).sum()),
                                          "lock_in_observed": o, "lock_in_ci_lo": np.nanpercentile(boots, 2.5),
                                          "lock_in_ci_hi": np.nanpercentile(boots, 97.5),
                                          "lock_in_chance_mean": float(null.mean()),
                                          "lock_in_chance_95pct": float(np.percentile(null, 95)),
                                          "p_perm": (np.sum(null >= o) + 1) / (len(null) + 1)})
                    if kind == "thread" and cfilter == "all":
                        pause_rows += pause_in_units(s, site, cut, rng, args.n_perm)
    pd.DataFrame(metrics).to_csv(OUT / "thread_metrics.csv", index=False)
    t = pd.DataFrame(tests)
    # Holm within families: the 30-minute, all-scans tests are the primary family; the rest are
    # sensitivity checks (15/60 min, linked direct fetches only) corrected as a second family
    t["family"] = np.where((t["gap_min"] == 30) & (t["C_filter"] == "all"), "primary", "sensitivity")
    t["p_holm"] = t.groupby("family", group_keys=False)["p_perm"].apply(holm)
    t.to_csv(OUT / "lockin_tests.csv", index=False)
    pt = pd.DataFrame(pause_rows)
    if len(pt):
        pt["p_holm"] = pt.groupby("comparison", group_keys=False)["p_perm_within_thread"].apply(holm)
    pt.to_csv(OUT / "pause_tests_threads.csv", index=False)
    print("thread metrics, lock-in and pause tests written")

    all_sites_lockin(rng, args.n_perm).to_csv(OUT / "lockin_all_sites.csv", index=False)
    site_comparison(d, rng, args.n_perm).to_csv(OUT / "site_comparison_threads.csv", index=False)
    print("all-site lock-in and site comparison written")


def pause_in_units(s: pd.DataFrame, site: str, cut: int, rng, n_perm: int) -> list[dict]:
    p = pairs_of(s, "unit")
    p["lg"] = np.log10(p["gap"] + 1)
    rows = []
    for name, a_mask, b_mask in (
            ("C->D vs C->C", (p["s0"] == 0) & (p["s1"] > 0), (p["s0"] == 0) & (p["s1"] == 0)),
            ("D->C vs C->D", (p["s0"] > 0) & (p["s1"] == 0), (p["s0"] == 0) & (p["s1"] > 0))):
        q = p[a_mask | b_mask].copy()
        q["flag"] = a_mask[q.index]
        if q["flag"].sum() < 3 or (~q["flag"]).sum() < 3:
            rows.append({"site": site, "gap_min": cut, "comparison": name, "note": "too few steps"})
            continue
        obs = q.loc[q["flag"], "lg"].mean() - q.loc[~q["flag"], "lg"].mean()
        gi = q.groupby("unit").indices
        lg, fl = q["lg"].to_numpy(), q["flag"].to_numpy()
        hits = 0
        for _ in range(n_perm):
            f = fl.copy()
            for idx in gi.values():
                if len(idx) > 1:
                    f[idx] = rng.permutation(f[idx])
            hits += abs(lg[f].mean() - lg[~f].mean()) >= abs(obs)
        per = q.groupby(["unit", "flag"])["lg"].median().unstack().reindex(columns=[False, True]).dropna()
        diff = per[True] - per[False]
        rows.append({"site": site, "gap_min": cut, "comparison": name,
                     "n_first": int(fl.sum()), "n_second": int((~fl).sum()),
                     "median_wait_first_sec": float(q.loc[q["flag"], "gap"].median()),
                     "median_wait_second_sec": float(q.loc[~q["flag"], "gap"].median()),
                     "threads_with_both": len(diff),
                     "p_wilcoxon_per_thread": wilcoxon(diff).pvalue if len(diff) >= 6 else np.nan,
                     "p_perm_within_thread": (hits + 1) / (n_perm + 1)})
    return rows


def all_sites_lockin(rng, n_perm: int) -> pd.DataFrame:
    """Whole-stream lock-in vs chance for each of the 40 sites (no fingerprints needed)."""
    d = load_events()
    rows = []
    for site, s in d.groupby("data_source"):
        s = s.copy()
        s["unit"] = s["data_source"]
        p = pairs_of(s, "unit")
        if (p["s0"] > 0).sum() < 10 or (p["s0"] == 0).sum() < 10:
            continue
        row = {"site": site, "scans": len(s)}
        for tag, block, min_gap in (("all steps, shuffle whole stream", None, -1),
                                    ("steps > 60 s, shuffle within hour", "h", 60)):
            pp = p if min_gap < 0 else p[p["gap"] > min_gap]
            o = lockin(pp)
            null = shuffled_lockin(s, "unit", block, rng, n_perm, min_gap)
            null = null[~np.isnan(null)]
            ok = (pp["s0"] > 0).sum() >= 10 and len(null) > 0
            row.update({f"{tag}: n_steps_from_D": int((pp["s0"] > 0).sum()),
                        f"{tag}: lock_in": o,
                        f"{tag}: chance": float(null.mean()) if len(null) else np.nan,
                        f"{tag}: p_perm": (np.sum(null >= o) + 1) / (len(null) + 1) if ok else np.nan})
        rows.append(row)
    out = pd.DataFrame(rows)
    for tag in ("all steps, shuffle whole stream", "steps > 60 s, shuffle within hour"):
        out[f"{tag}: p_holm"] = holm(out[f"{tag}: p_perm"])
    return out.sort_values("scans", ascending=False)


def site_comparison(d: pd.DataFrame, rng, n_perm: int) -> pd.DataFrame:
    rows = []
    for cut in CUTS_MIN:
        units = []
        for site in SITES:
            s = d[d["data_source"] == site].copy()
            s["unit"] = assign_units(s, "thread", cut)
            for u, g in s[s["unit"].notna()].sort_values("t").groupby("unit"):
                st = g["state"].to_numpy()
                m = np.zeros((3, 3), int)
                np.add.at(m, (st[:-1], st[1:]), 1)
                units.append({"site": site, "n": len(st), "open_C": int(st[0] == 0), "open_D": int(st[0] != 0),
                              "esc": int((st > 0).any()), "no_esc": int(not (st > 0).any()),
                              "DD": m[1:, 1:].sum(), "DC": m[1:, 0].sum(), "CD": m[0, 1:].sum(), "CC": m[0, 0]})
        u = pd.DataFrame(units)
        for pair in (("AIHW", "UNM digital library"), SITES):
            sub = u[u["site"].isin(pair)]
            for metric, a, b in (("opens with C", "open_C", "open_D"), ("ever escalates", "esc", "no_esc"),
                                 ("lock-in", "DD", "DC"), ("C step escalates", "CD", "CC")):
                if metric in ("opens with C", "ever escalates"):
                    sub2 = sub[sub["n"] > 1]
                else:
                    sub2 = sub
                lab = sub2["site"].to_numpy()

                def stat(l):
                    tab = sub2.groupby(l)[[a, b]].sum().to_numpy(float)
                    return chi2_contingency(tab + 1e-9)[0] if (tab.sum(0) > 0).all() and tab.shape[0] > 1 else 0.0
                obs = stat(lab)
                null = np.array([stat(rng.permutation(lab)) for _ in range(n_perm)])
                rows.append({"gap_min": cut, "sites": " vs ".join(pair), "metric": metric,
                             "units_used": len(sub2), "chi2": obs,
                             "p_perm_threads": (np.sum(null >= obs) + 1) / (n_perm + 1)})
    out = pd.DataFrame(rows)
    out["p_holm"] = out.groupby("gap_min", group_keys=False)["p_perm_threads"].apply(holm)
    return out


if __name__ == "__main__":
    main()

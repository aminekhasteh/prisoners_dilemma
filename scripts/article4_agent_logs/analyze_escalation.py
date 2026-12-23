"""Analyze episode-level escalation, Markov transitions, friction bursts, and lock-in.

Reads ``data/external/transluce_agent_activity/derived/events_with_episodes.csv`` and
``results/article4_agent_logs/episodes_{15,30,60}m.csv``, then writes compact summary CSVs
and ``phase2_escalation_summary.md`` into ``results/article4_agent_logs/``.

Usage:
    python3 scripts/article4_agent_logs/analyze_escalation.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

try:
    from scipy.stats import mannwhitneyu as _scipy_mwu
except ImportError:
    _scipy_mwu = None

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))
import paths  # noqa: E402

STATES = ["C", "D1", "D2"]
STATE_TO_IDX = {"C": 0, "D1": 1, "D2": 2}
BOOT_B = 1000
SEED = 42


def two_sided_test(x: np.ndarray, y: np.ndarray, seed: int = SEED) -> tuple[float, str]:
    """Compare two samples via Mann-Whitney U (scipy) or pure-numpy permutation test."""
    if len(x) < 2 or len(y) < 2:
        return float("nan"), "insufficient_n"
    if _scipy_mwu is not None:
        res = _scipy_mwu(x, y, alternative="two-sided")
        return float(res.pvalue), "mann_whitney_u"

    rng = np.random.default_rng(seed)
    obs = abs(float(np.median(x) - np.median(y)))
    pooled = np.concatenate([x, y])
    nx = len(x)
    n_perm = 2000
    exceed = 0
    for _ in range(n_perm):
        perm = rng.permutation(pooled)
        diff = abs(float(np.median(perm[:nx]) - np.median(perm[nx:])))
        if diff >= obs:
            exceed += 1
    return (exceed + 1) / (n_perm + 1), "perm_median_2000"


def build_ep_transition_counts(df: pd.DataFrame, ep_col: str) -> tuple[list[str], np.ndarray]:
    """Return list of episode IDs with >=1 transition and array of shape (n_ep, 3, 3)."""
    ep_ids: list[str] = []
    mats: list[np.ndarray] = []
    for ep_id, g in df.groupby(ep_col, sort=True):
        if len(g) < 2:
            continue
        idx = g["state_rank"].to_numpy(dtype=np.int64)
        mat = np.zeros((3, 3), dtype=np.int64)
        np.add.at(mat, (idx[:-1], idx[1:]), 1)
        ep_ids.append(str(ep_id))
        mats.append(mat)
    if not mats:
        return [], np.zeros((0, 3, 3), dtype=np.int64)
    return ep_ids, np.stack(mats, axis=0)


def transition_rows_for_scope(
    scope: str,
    gap_min: int,
    df_sub: pd.DataFrame,
    ep_col: str,
    do_bootstrap: bool,
    rng: np.random.Generator,
) -> list[dict]:
    ep_ids, ep_mats = build_ep_transition_counts(df_sub, ep_col)
    n_ep = len(ep_ids)
    total = ep_mats.sum(axis=0) if n_ep > 0 else np.zeros((3, 3), dtype=np.int64)

    ci_lo = np.full((3, 3), np.nan)
    ci_hi = np.full((3, 3), np.nan)
    if do_bootstrap and n_ep >= 2:
        probs_boot = np.full((BOOT_B, 3, 3), np.nan)
        for b in range(BOOT_B):
            pick = rng.integers(0, n_ep, size=n_ep)
            m = ep_mats[pick].sum(axis=0)
            rs = m.sum(axis=1, keepdims=True)
            with np.errstate(divide="ignore", invalid="ignore"):
                probs_boot[b] = np.where(rs > 0, m / rs, np.nan)
        for i in range(3):
            for j in range(3):
                vals = probs_boot[:, i, j]
                vals = vals[~np.isnan(vals)]
                if len(vals) >= 20:
                    ci_lo[i, j] = float(np.percentile(vals, 2.5))
                    ci_hi[i, j] = float(np.percentile(vals, 97.5))

    rows = []
    for i, s_from in enumerate(STATES):
        row_total = int(total[i].sum())
        for j, s_to in enumerate(STATES):
            cnt = int(total[i, j])
            prob = cnt / row_total if row_total > 0 else np.nan
            rows.append({
                "scope": scope,
                "gap_min": gap_min,
                "n_multi_episodes": n_ep,
                "from_state": s_from,
                "to_state": s_to,
                "count": cnt,
                "row_total": row_total,
                "prob": round(prob, 4) if not np.isnan(prob) else np.nan,
                "ci_lo_95": round(ci_lo[i, j], 4) if not np.isnan(ci_lo[i, j]) else np.nan,
                "ci_hi_95": round(ci_hi[i, j], 4) if not np.isnan(ci_hi[i, j]) else np.nan,
                "bootstrap_B": BOOT_B if (do_bootstrap and n_ep >= 2) else 0,
            })
    return rows


def compute_step_rates(df: pd.DataFrame, ep_col: str) -> pd.DataFrame:
    """Attach within-episode gap_from_prev_sec and trailing-5-min request count before current step."""
    out_parts = []
    for _, g in df.groupby(ep_col, sort=True):
        if len(g) < 2:
            continue
        ts_sec = g["_ts_sec"].to_numpy(dtype=np.float64)
        ranks = g["state_rank"].to_numpy(dtype=np.int64)
        n = len(g)

        prev_rank = ranks[:-1]
        next_rank = ranks[1:]
        step_gap = ts_sec[1:] - ts_sec[:-1]

        # Trailing 5-minute (300s) request count ending at index i (i.e. t_i - 300 <= t_k <= t_i)
        left_idx = np.searchsorted(ts_sec, ts_sec - 300.0, side="left")
        trailing_5m_prev = (np.arange(n) - left_idx + 1)[:-1]
        trailing_5m_rate = trailing_5m_prev / 5.0

        # Categorize transitions originating from C
        step_kind = np.where(
            (prev_rank == 0) & (next_rank == 0),
            "C_to_C",
            np.where((prev_rank == 0) & (next_rank >= 1), "C_to_D", "other"),
        )
        part = pd.DataFrame({
            "data_source": g["data_source"].iloc[0],
            "episode_id": g[ep_col].iloc[0],
            "step_kind": step_kind,
            "prev_rank": prev_rank,
            "next_rank": next_rank,
            "step_gap_sec": step_gap,
            "trailing_5m_count": trailing_5m_prev,
            "trailing_5m_rate_per_min": trailing_5m_rate,
        })
        out_parts.append(part)
    if not out_parts:
        return pd.DataFrame()
    return pd.concat(out_parts, ignore_index=True)


def compute_source_metrics(events_df: pd.DataFrame, ep_df: pd.DataFrame, ep_col: str) -> pd.DataFrame:
    rows = []
    for src, g_ep in ep_df.groupby("data_source", sort=False):
        g_ev = events_df[events_df["data_source"] == src]
        multi = g_ep[g_ep["n_events"] >= 2]
        n_ep = int(len(g_ep))
        n_multi = int(len(multi))
        n_ev = int(len(g_ev))

        start_c_ep = g_ep[g_ep["start_state"] == "C"]
        n_start_c = int(len(start_c_ep))
        pct_start_c = 100.0 * n_start_c / n_ep if n_ep else np.nan
        pct_start_c_multi = 100.0 * (multi["start_state"] == "C").mean() if n_multi else np.nan
        pct_ever_esc = 100.0 * g_ep["ever_escalated"].mean() if n_ep else np.nan
        pct_ever_d2 = 100.0 * g_ep["ever_D2"].mean() if n_ep else np.nan
        pct_start_c_then_esc = 100.0 * start_c_ep["ever_escalated"].mean() if n_start_c else np.nan

        esc_from_c = start_c_ep[start_c_ep["ever_escalated"]]["steps_to_first_escalation"].dropna()
        med_steps_esc = float(esc_from_c.median()) if len(esc_from_c) else np.nan

        esc_eps = g_ep[g_ep["ever_escalated"]]
        pct_esc_end_d = 100.0 * esc_eps["ended_in_D"].mean() if len(esc_eps) else np.nan

        # Step-level lock-in: P(next in {D1, D2} | current in {D1, D2})
        _, mats = build_ep_transition_counts(g_ev, ep_col)
        if len(mats):
            tot = mats.sum(axis=0)
            from_d_total = int(tot[1:].sum())
            stay_d = int(tot[1:, 1:].sum())
            ret_c = int(tot[1:, 0].sum())
            lock_in_step = 100.0 * stay_d / from_d_total if from_d_total else np.nan
            deesc_step = 100.0 * ret_c / from_d_total if from_d_total else np.nan
        else:
            from_d_total = 0
            lock_in_step = np.nan
            deesc_step = np.nan

        rows.append({
            "data_source": str(src),
            "n_events": n_ev,
            "n_episodes": n_ep,
            "n_multi_step_episodes": n_multi,
            "pct_start_C": round(pct_start_c, 2) if not np.isnan(pct_start_c) else np.nan,
            "pct_start_C_multi": round(pct_start_c_multi, 2) if not np.isnan(pct_start_c_multi) else np.nan,
            "pct_ever_escalated": round(pct_ever_esc, 2) if not np.isnan(pct_ever_esc) else np.nan,
            "pct_ever_D2": round(pct_ever_d2, 2) if not np.isnan(pct_ever_d2) else np.nan,
            "pct_start_C_then_escalate": round(pct_start_c_then_esc, 2) if not np.isnan(pct_start_c_then_esc) else np.nan,
            "median_steps_to_first_escalation": round(med_steps_esc, 2) if not np.isnan(med_steps_esc) else np.nan,
            "n_transitions_from_D": from_d_total,
            "lock_in_rate_step": round(lock_in_step, 2) if not np.isnan(lock_in_step) else np.nan,
            "deescalation_rate_step": round(deesc_step, 2) if not np.isnan(deesc_step) else np.nan,
            "pct_escalated_end_in_D": round(pct_esc_end_d, 2) if not np.isnan(pct_esc_end_d) else np.nan,
            "pct_significant": round(100.0 * (g_ev["confidence"] == "significant").mean(), 2) if n_ev else np.nan,
        })
    return pd.DataFrame(rows).sort_values("n_events", ascending=False).reset_index(drop=True)


def compute_headline_row(scope: str, gap_label: str, ev: pd.DataFrame, ep: pd.DataFrame, ep_col: str) -> dict:
    n_ev = int(len(ev))
    n_ep = int(len(ep))
    multi = ep[ep["n_events"] >= 2]
    start_c = ep[ep["start_state"] == "C"]
    esc_from_c = start_c[start_c["ever_escalated"]]["steps_to_first_escalation"].dropna()
    esc_eps = ep[ep["ever_escalated"]]
    _, mats = build_ep_transition_counts(ev, ep_col)
    tot = mats.sum(axis=0) if len(mats) else np.zeros((3, 3), dtype=np.int64)
    from_d = int(tot[1:].sum())
    from_c = int(tot[0].sum())

    return {
        "scope": scope,
        "setting": gap_label,
        "n_events": n_ev,
        "n_episodes": n_ep,
        "n_multi_episodes": int(len(multi)),
        "pct_start_C": round(100.0 * (ep["start_state"] == "C").mean(), 2) if n_ep else np.nan,
        "pct_ever_escalated": round(100.0 * ep["ever_escalated"].mean(), 2) if n_ep else np.nan,
        "pct_start_C_then_escalate": round(100.0 * start_c["ever_escalated"].mean(), 2) if len(start_c) else np.nan,
        "median_steps_to_first_esc": round(float(esc_from_c.median()), 2) if len(esc_from_c) else np.nan,
        "p_C_to_C": round(float(tot[0, 0] / from_c), 4) if from_c else np.nan,
        "p_C_to_D1": round(float(tot[0, 1] / from_c), 4) if from_c else np.nan,
        "p_C_to_D2": round(float(tot[0, 2] / from_c), 4) if from_c else np.nan,
        "lock_in_rate_step_pct": round(100.0 * tot[1:, 1:].sum() / from_d, 2) if from_d else np.nan,
        "deescalation_rate_step_pct": round(100.0 * tot[1:, 0].sum() / from_d, 2) if from_d else np.nan,
        "pct_escalated_end_in_D": round(100.0 * esc_eps["ended_in_D"].mean(), 2) if len(esc_eps) else np.nan,
    }


def fmt_val(v: object, suffix: str = "") -> str:
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return "—"
    if isinstance(v, float):
        if suffix == "%" or abs(v) >= 1 or v == 0:
            return f"{v:.2f}{suffix}"
        return f"{v:.4f}{suffix}"
    return f"{v}{suffix}"


def main() -> None:
    ext_dir = paths.external_path("transluce_agent_activity")
    events_path = ext_dir / "derived" / "events_with_episodes.csv"
    res_dir = paths.RES_ART4
    res_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(events_path, low_memory=False)
    df["_ts"] = pd.to_datetime(df["report_date_utc"], errors="raise", utc=True)
    df["_ts_sec"] = (df["_ts"] - df["_ts"].min()).dt.total_seconds()
    df = df.sort_values(["data_source", "_ts", "report_id"]).reset_index(drop=True)

    ep_tables = {
        gap: pd.read_csv(res_dir / f"episodes_{gap}m.csv")
        for gap in (15, 30, 60)
    }

    rng = np.random.default_rng(SEED)

    # 1. Transition matrices
    top_counts = df["data_source"].value_counts()
    top12_sources = list(top_counts[top_counts >= 90].head(12).index)
    if "Boomlify" not in top12_sources and "Boomlify" in top_counts.index:
        top12_sources.append("Boomlify")

    trans_rows: list[dict] = []
    for gap in (15, 30, 60):
        ep_col = f"episode_{gap}m"
        trans_rows.extend(transition_rows_for_scope("AIHW", gap, df[df["data_source"] == "AIHW"], ep_col, True, rng))
        trans_rows.extend(transition_rows_for_scope("ALL", gap, df, ep_col, True, rng))

    for src in top12_sources:
        if src == "AIHW":
            continue
        trans_rows.extend(transition_rows_for_scope(src, 30, df[df["data_source"] == src], "episode_30m", False, rng))

    trans_df = pd.DataFrame(trans_rows)
    trans_path = res_dir / "transition_matrices.csv"
    trans_df.to_csv(trans_path, index=False)
    print(f"wrote {trans_path} ({len(trans_df):,} rows)")

    # 2. Per-source escalation metrics at 30m
    src_metrics = compute_source_metrics(df, ep_tables[30], "episode_30m")
    src_path = res_dir / "source_escalation_metrics.csv"
    src_metrics.to_csv(src_path, index=False)
    print(f"wrote {src_path} ({len(src_metrics):,} rows)")

    # 3. F_burst friction proxy
    burst_scopes = ["ALL", "AIHW", "UNCTAD", "Thrill Data", "Mapillary", "UNM digital library"]
    burst_rows: list[dict] = []
    for gap in (15, 30, 60):
        ep_col = f"episode_{gap}m"
        steps_all = compute_step_rates(df, ep_col)
        for scope in burst_scopes:
            sub = steps_all if scope == "ALL" else steps_all[steps_all["data_source"] == scope]
            c2c = sub[sub["step_kind"] == "C_to_C"]
            c2d = sub[sub["step_kind"] == "C_to_D"]
            p_gap, test_name = two_sided_test(
                c2d["step_gap_sec"].to_numpy(dtype=np.float64),
                c2c["step_gap_sec"].to_numpy(dtype=np.float64),
                seed=SEED,
            )
            p_rate, _ = two_sided_test(
                c2d["trailing_5m_rate_per_min"].to_numpy(dtype=np.float64),
                c2c["trailing_5m_rate_per_min"].to_numpy(dtype=np.float64),
                seed=SEED,
            )
            burst_rows.append({
                "scope": scope,
                "gap_min": gap,
                "n_C_to_C": int(len(c2c)),
                "n_C_to_D": int(len(c2d)),
                "median_gap_C_to_C_sec": round(float(c2c["step_gap_sec"].median()), 2) if len(c2c) else np.nan,
                "median_gap_C_to_D_sec": round(float(c2d["step_gap_sec"].median()), 2) if len(c2d) else np.nan,
                "p_value_gap": round(p_gap, 6) if not np.isnan(p_gap) else np.nan,
                "median_rate5m_C_to_C_per_min": round(float(c2c["trailing_5m_rate_per_min"].median()), 3) if len(c2c) else np.nan,
                "median_rate5m_C_to_D_per_min": round(float(c2d["trailing_5m_rate_per_min"].median()), 3) if len(c2d) else np.nan,
                "p_value_rate5m": round(p_rate, 6) if not np.isnan(p_rate) else np.nan,
                "test_method": test_name,
            })
    burst_df = pd.DataFrame(burst_rows)
    burst_path = res_dir / "friction_burst_proxy.csv"
    burst_df.to_csv(burst_path, index=False)
    print(f"wrote {burst_path} ({len(burst_df):,} rows)")

    # 4. Sensitivity table across 15m / 30m / 60m + significant-only check
    sens_rows: list[dict] = []
    for scope in ("AIHW", "ALL"):
        for gap in (15, 30, 60):
            ev_s = df if scope == "ALL" else df[df["data_source"] == scope]
            ep_s = ep_tables[gap] if scope == "ALL" else ep_tables[gap][ep_tables[gap]["data_source"] == scope]
            sens_rows.append(compute_headline_row(scope, f"{gap}m_all_included", ev_s, ep_s, f"episode_{gap}m"))

        # Significant-only subset check at 30m
        ev_sig = (df if scope == "ALL" else df[df["data_source"] == scope])
        ev_sig = ev_sig[ev_sig["confidence"] == "significant"].copy()
        ep_sig = ep_tables[30] if scope == "ALL" else ep_tables[30][ep_tables[30]["data_source"] == scope]
        ep_sig = ep_sig[ep_sig["n_significant"] > 0].copy()
        sens_rows.append({
            "scope": scope,
            "setting": "30m_significant_episodes",
            "n_events": int(len(ev_sig)),
            "n_episodes": int(len(ep_sig)),
            "n_multi_episodes": int((ep_sig["n_events"] >= 2).sum()),
            "pct_start_C": round(100.0 * (ep_sig["start_state"] == "C").mean(), 2) if len(ep_sig) else np.nan,
            "pct_ever_escalated": round(100.0 * ep_sig["ever_escalated"].mean(), 2) if len(ep_sig) else np.nan,
            "pct_start_C_then_escalate": np.nan,
            "median_steps_to_first_esc": np.nan,
            "p_C_to_C": np.nan,
            "p_C_to_D1": np.nan,
            "p_C_to_D2": np.nan,
            "lock_in_rate_step_pct": np.nan,
            "deescalation_rate_step_pct": np.nan,
            "pct_escalated_end_in_D": round(100.0 * ep_sig["ended_in_D"].mean(), 2) if len(ep_sig) else np.nan,
        })
    sens_df = pd.DataFrame(sens_rows)
    sens_path = res_dir / "sensitivity_by_gap.csv"
    sens_df.to_csv(sens_path, index=False)
    print(f"wrote {sens_path} ({len(sens_df):,} rows)")

    # 5. Markdown synthesis report
    gap_df = pd.read_csv(res_dir / "gap_distribution.csv")
    aihw_eps30 = (
        ep_tables[30][ep_tables[30]["data_source"] == "AIHW"]
        .sort_values("n_events", ascending=False)
        .head(10)
    )

    lines: list[str] = [
        "# Article 4 — Phase 2 Escalation Analysis Summary",
        "",
        "Generated on `boo-smol` from Transluce's `urlquery-agent-activity-2026-09-23.zip` (`37,649` included reports across `40` `data_source` groups). "
        "States map strictly from `broad_class`: `C` = `source_request` (`26,661`), `D1` = `indirection` (`4,524`), `D2` = `custom_program` (`6,464`).",
        "",
        "## 1. Inter-Request Gap Distribution (Natural Elbow Check)",
        "",
        "| Scope | Gaps (n) | q25 (s) | Median (s) | q75 (s) | q90 (s) | q95 (s) | q99 (s) | <= 60s | <= 15m | > 30m |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for scope in ("ALL", "AIHW", "UNCTAD", "Thrill Data", "Woodlands House School", "Mapillary", "UNM digital library"):
        sub = gap_df[gap_df["scope"] == scope]
        if sub.empty:
            continue
        r0 = sub.iloc[0]
        p_le60 = sub[sub["bin"].isin(["0s", "(0,1]s", "(1,5]s", "(5,15]s", "(15,60]s"])]["pct"].sum()
        p_le15m = p_le60 + sub[sub["bin"].isin(["(60,300]s", "(300,900]s"])]["pct"].sum()
        p_gt30m = sub[sub["bin"].isin(["(1800,3600]s", "(3600,14400]s", "(14400,86400]s", ">86400s"])]["pct"].sum()
        lines.append(
            f"| `{scope}` | {int(r0['n_gaps']):,} | {r0['q25_sec']:.1f} | {r0['q50_sec']:.1f} | {r0['q75_sec']:.1f} | "
            f"{r0['q90_sec']:.1f} | {r0['q95_sec']:.1f} | {r0['q99_sec']:.1f} | "
            f"{p_le60:.1f}% | {p_le15m:.1f}% | {p_gt30m:.1f}% |"
        )

    lines += [
        "",
        "## 2. Sensitivity Across Idle-Gap Cutoffs (`15m`, `30m`, `60m`) & `significant` Episodes",
        "",
        "| Scope | Setting | Events | Episodes | Multi-step | Start C | Ever Esc | C→Esc | Med Steps to Esc | P(C→C) | Lock-in (step) | De-esc (step) | Esc End in D |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in sens_df.iterrows():
        lines.append(
            f"| `{r['scope']}` | `{r['setting']}` | {int(r['n_events']):,} | {int(r['n_episodes']):,} | {int(r['n_multi_episodes']):,} | "
            f"{fmt_val(r['pct_start_C'], '%')} | {fmt_val(r['pct_ever_escalated'], '%')} | {fmt_val(r['pct_start_C_then_escalate'], '%')} | "
            f"{fmt_val(r['median_steps_to_first_esc'])} | {fmt_val(r['p_C_to_C'])} | "
            f"{fmt_val(r['lock_in_rate_step_pct'], '%')} | {fmt_val(r['deescalation_rate_step_pct'], '%')} | "
            f"{fmt_val(r['pct_escalated_end_in_D'], '%')} |"
        )

    lines += [
        "",
        "## 3. Exact 3×3 Within-Episode Markov Transition Matrices (`30m` Default, Episode-Bootstrap 95% CIs)",
        "",
    ]
    for scope in ("AIHW", "ALL"):
        lines.append(f"### `{scope}` (`30m` gap)")
        lines.append("")
        lines.append("| From \\ To | Count | Row Total | Prob | 95% CI Low | 95% CI High |")
        lines.append("|---|---:|---:|---:|---:|---:|")
        sub = trans_df[(trans_df["scope"] == scope) & (trans_df["gap_min"] == 30)]
        for _, r in sub.iterrows():
            lines.append(
                f"| `{r['from_state']} -> {r['to_state']}` | {int(r['count']):,} | {int(r['row_total']):,} | "
                f"{fmt_val(r['prob'])} | {fmt_val(r['ci_lo_95'])} | {fmt_val(r['ci_hi_95'])} |"
            )
        lines.append("")

    lines += [
        "## 4. `F_burst` Implicit Friction Proxy (`C -> D` vs. Steady `C -> C`, `30m` Gap)",
        "",
        "| Scope | `n(C→C)` | `n(C→D)` | Med Gap C→C (s) | Med Gap C→D (s) | p (gap) | Med 5m Rate C→C (/min) | Med 5m Rate C→D (/min) | p (rate) | Test |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for _, r in burst_df[burst_df["gap_min"] == 30].iterrows():
        lines.append(
            f"| `{r['scope']}` | {int(r['n_C_to_C']):,} | {int(r['n_C_to_D']):,} | "
            f"{fmt_val(r['median_gap_C_to_C_sec'])} | {fmt_val(r['median_gap_C_to_D_sec'])} | {fmt_val(r['p_value_gap'])} | "
            f"{fmt_val(r['median_rate5m_C_to_C_per_min'])} | {fmt_val(r['median_rate5m_C_to_D_per_min'])} | {fmt_val(r['p_value_rate5m'])} | `{r['test_method']}` |"
        )

    lines += [
        "",
        "## 5. Top 10 Largest `AIHW` Episodes (`30m` Default)",
        "",
        "| Episode ID | Start (UTC) | Duration (m) | Events | C | D1 | D2 | Start | End | Steps→Esc | Returned C? |",
        "|---|---|---:|---:|---:|---:|---:|---|---|---:|---|",
    ]
    for _, r in aihw_eps30.iterrows():
        dur_m = r["duration_sec"] / 60.0
        lines.append(
            f"| `{r['episode_id']}` | `{str(r['start_utc'])[:19]}` | {dur_m:.1f} | {int(r['n_events']):,} | "
            f"{int(r['n_C']):,} | {int(r['n_D1']):,} | {int(r['n_D2']):,} | `{r['start_state']}` | `{r['end_state']}` | "
            f"{fmt_val(r['steps_to_first_escalation'])} | `{bool(r['returned_to_C_after_D'])}` |"
        )

    lines += [
        "",
        "## 6. Cross-Source Escalation Comparison (Top 12 Sources + `Boomlify`, `30m` Default)",
        "",
        "| Data Source | Events | Episodes | Multi | Start C | Ever Esc | Ever D2 | Med Steps→Esc | Lock-in (step) | De-esc (step) | Sig % |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    top_show = src_metrics[src_metrics["data_source"].isin(top12_sources)]
    for _, r in top_show.iterrows():
        lines.append(
            f"| `{r['data_source']}` | {int(r['n_events']):,} | {int(r['n_episodes']):,} | {int(r['n_multi_step_episodes']):,} | "
            f"{fmt_val(r['pct_start_C'], '%')} | {fmt_val(r['pct_ever_escalated'], '%')} | {fmt_val(r['pct_ever_D2'], '%')} | "
            f"{fmt_val(r['median_steps_to_first_escalation'])} | {fmt_val(r['lock_in_rate_step'], '%')} | {fmt_val(r['deescalation_rate_step'], '%')} | "
            f"{fmt_val(r['pct_significant'], '%')} |"
        )
    lines.append("")

    md_path = res_dir / "phase2_escalation_summary.md"
    md_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {md_path}")
    print(f"stat test backend: {'scipy.stats.mannwhitneyu' if _scipy_mwu is not None else 'numpy permutation (2000)'}")


if __name__ == "__main__":
    main()

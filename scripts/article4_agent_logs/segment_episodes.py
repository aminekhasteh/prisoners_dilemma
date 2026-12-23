"""Segment Transluce urlquery.net included reports into idle-gap task episodes.

Reads the unpacked archive at ``data/external/transluce_agent_activity/raw/urlquery-agent-activity-2026-09-22-v5/``:
  - Filters ``all-reports.csv`` to ``disposition == "included"`` and inner-joins ``report-sources.csv``.
  - Maps ``broad_class`` to behavioral states: ``source_request -> C``, ``indirection -> D1``, ``custom_program -> D2``.
  - Exports inter-request gap distributions (log-spaced bins + quantiles) to ``results/article4_agent_logs/gap_distribution.csv``.
  - Writes row-level episode assignments to gitignored ``data/external/transluce_agent_activity/derived/events_with_episodes.csv``.
  - Writes compact episode summaries to ``results/article4_agent_logs/episodes_{15,30,60}m.csv``.

Usage:
    python3 scripts/article4_agent_logs/segment_episodes.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))
import paths  # noqa: E402

PKG_SUBDIR = "urlquery-agent-activity-2026-09-22-v5"
EXPECTED_INCLUDED = 37649

STATE_MAP = {
    "source_request": "C",
    "indirection": "D1",
    "custom_program": "D2",
}
STATE_RANK = {"C": 0, "D1": 1, "D2": 2}
RANK_TO_STATE = {0: "C", 1: "D1", 2: "D2"}

GAP_BINS = [
    ("0s", lambda s: s == 0),
    ("(0,1]s", lambda s: (s > 0) & (s <= 1)),
    ("(1,5]s", lambda s: (s > 1) & (s <= 5)),
    ("(5,15]s", lambda s: (s > 5) & (s <= 15)),
    ("(15,60]s", lambda s: (s > 15) & (s <= 60)),
    ("(60,300]s", lambda s: (s > 60) & (s <= 300)),
    ("(300,900]s", lambda s: (s > 300) & (s <= 900)),
    ("(900,1800]s", lambda s: (s > 900) & (s <= 1800)),
    ("(1800,3600]s", lambda s: (s > 1800) & (s <= 3600)),
    ("(3600,14400]s", lambda s: (s > 3600) & (s <= 14400)),
    ("(14400,86400]s", lambda s: (s > 14400) & (s <= 86400)),
    (">86400s", lambda s: s > 86400),
]

GAP_SCOPE_SOURCES = [
    "ALL",
    "AIHW",
    "UNCTAD",
    "Thrill Data",
    "Woodlands House School",
    "Mapillary",
    "UNM digital library",
]

QUANTILES = [0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95, 0.99]


def compute_gap_distribution(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for scope in GAP_SCOPE_SOURCES:
        sub = df if scope == "ALL" else df[df["data_source"] == scope]
        gaps = sub["gap_sec"].dropna().astype(float)
        n = int(len(gaps))
        if n == 0:
            continue
        q_vals = {f"q{int(q * 100):02d}_sec": round(float(gaps.quantile(q)), 2) for q in QUANTILES}
        for bin_label, pred in GAP_BINS:
            cnt = int(pred(gaps).sum())
            rows.append({
                "scope": scope,
                "n_gaps": n,
                "bin": bin_label,
                "count": cnt,
                "pct": round(100.0 * cnt / n, 3),
                **q_vals,
            })
    return pd.DataFrame(rows)


def assign_episodes(df: pd.DataFrame, gap_minutes: int) -> pd.Series:
    is_new = df["gap_sec"].isna() | (df["gap_sec"] > gap_minutes * 60.0)
    ep_num = is_new.groupby(df["data_source"]).cumsum().astype(int)
    return df["data_source"].astype(str) + f"__{gap_minutes}m_ep" + ep_num.astype(str).str.zfill(4)


def summarize_episodes(df: pd.DataFrame, ep_col: str) -> pd.DataFrame:
    records = []
    for ep_id, g in df.groupby(ep_col, sort=True):
        # g is already sorted by (_ts, report_id)
        ranks = g["state_rank"].to_numpy()
        states = g["state"].to_numpy()
        ts = g["_ts"]
        n_events = int(len(g))
        n_C = int((ranks == 0).sum())
        n_D1 = int((ranks == 1).sum())
        n_D2 = int((ranks == 2).sum())
        n_sig = int((g["confidence"] == "significant").sum())

        start_state = str(states[0])
        end_state = str(states[-1])
        max_rank = int(ranks.max())
        max_state = RANK_TO_STATE[max_rank]

        ever_d_idx = np.flatnonzero(ranks >= 1)
        ever_escalated = bool(len(ever_d_idx) > 0)
        ever_D2 = bool(n_D2 > 0)

        # Steps from start (index 0) to first D1/D2 when starting in C; 0 if already in D; NaN if never escalated
        if start_state != "C":
            steps_to_first_esc = 0.0
        elif ever_escalated:
            steps_to_first_esc = float(ever_d_idx[0])
        else:
            steps_to_first_esc = np.nan

        if ever_escalated:
            first_d = int(ever_d_idx[0])
            returned_to_C_after_D = bool((ranks[first_d + 1 :] == 0).any())
        else:
            returned_to_C_after_D = False

        ended_in_D = bool(ranks[-1] >= 1)

        if n_events > 1:
            ep_gaps = ts.diff().dt.total_seconds().dropna()
            mean_gap = round(float(ep_gaps.mean()), 2)
            median_gap = round(float(ep_gaps.median()), 2)
        else:
            mean_gap = np.nan
            median_gap = np.nan

        dur_sec = float((ts.iloc[-1] - ts.iloc[0]).total_seconds())
        records.append({
            "episode_id": str(ep_id),
            "data_source": str(g["data_source"].iloc[0]),
            "start_utc": ts.iloc[0].isoformat(),
            "end_utc": ts.iloc[-1].isoformat(),
            "duration_sec": round(dur_sec, 2),
            "n_events": n_events,
            "n_C": n_C,
            "n_D1": n_D1,
            "n_D2": n_D2,
            "n_significant": n_sig,
            "start_state": start_state,
            "end_state": end_state,
            "max_state": max_state,
            "ever_escalated": ever_escalated,
            "ever_D2": ever_D2,
            "steps_to_first_escalation": steps_to_first_esc,
            "returned_to_C_after_D": returned_to_C_after_D,
            "ended_in_D": ended_in_D,
            "mean_gap_sec": mean_gap,
            "median_gap_sec": median_gap,
        })
    return pd.DataFrame(records)


def main() -> None:
    ext_dir = paths.external_path("transluce_agent_activity")
    pkg_dir = ext_dir / "raw" / PKG_SUBDIR
    if not pkg_dir.exists():
        raise FileNotFoundError(f"Missing unpacked package at {pkg_dir}. Run fetch_and_inspect.py first.")

    derived_dir = ext_dir / "derived"
    derived_dir.mkdir(parents=True, exist_ok=True)
    res_dir = paths.RES_ART4
    res_dir.mkdir(parents=True, exist_ok=True)

    reports = pd.read_csv(pkg_dir / "all-reports.csv", low_memory=False)
    sources = pd.read_csv(pkg_dir / "report-sources.csv", low_memory=False)

    inc = reports[reports["disposition"] == "included"].copy()
    assert len(inc) == EXPECTED_INCLUDED, f"Expected {EXPECTED_INCLUDED} included rows, got {len(inc)}"

    df = inc.merge(
        sources[["report_id", "data_source", "source_basis", "matched_sources"]],
        on="report_id",
        how="inner",
    )
    assert len(df) == EXPECTED_INCLUDED, f"Inner join row mismatch: expected {EXPECTED_INCLUDED}, got {len(df)}"
    assert df["data_source"].notna().all(), "Found missing data_source after inner join"
    assert df["broad_class"].isin(STATE_MAP).all(), f"Unexpected broad_class values: {df['broad_class'].unique()}"

    df["state"] = df["broad_class"].map(STATE_MAP)
    df["state_rank"] = df["state"].map(STATE_RANK).astype(int)
    df["_ts"] = pd.to_datetime(df["report_date_utc"], errors="raise", utc=True)
    df = df.sort_values(["data_source", "_ts", "report_id"]).reset_index(drop=True)
    df["gap_sec"] = df.groupby("data_source")["_ts"].diff().dt.total_seconds()

    gap_df = compute_gap_distribution(df)
    gap_path = res_dir / "gap_distribution.csv"
    gap_df.to_csv(gap_path, index=False)
    print(f"wrote {gap_path} ({len(gap_df):,} rows)")

    for gap_min in (15, 30, 60):
        ep_col = f"episode_{gap_min}m"
        df[ep_col] = assign_episodes(df, gap_min)
        ep_df = summarize_episodes(df, ep_col)
        ep_path = res_dir / f"episodes_{gap_min}m.csv"
        ep_df.to_csv(ep_path, index=False)
        n_aihw = int((ep_df["data_source"] == "AIHW").sum())
        print(f"wrote {ep_path}: {len(ep_df):,} episodes total ({n_aihw} AIHW)")

    events_out = df[[
        "report_id",
        "report_date_utc",
        "data_source",
        "broad_class",
        "state",
        "state_rank",
        "confidence",
        "source_basis",
        "gap_sec",
        "episode_15m",
        "episode_30m",
        "episode_60m",
        "report_url",
    ]].copy()
    events_path = derived_dir / "events_with_episodes.csv"
    events_out.to_csv(events_path, index=False)
    size_mb = events_path.stat().st_size / (1024 * 1024)
    print(f"wrote {events_path} ({len(events_out):,} rows, {size_mb:.2f} MB)")

    # Compact committed figure input for AIHW 30m cover timeline (~150 KB, so make_all.sh needs no data/external/)
    fig_in_dir = paths.DATA_ART4 / "figure_inputs"
    fig_in_dir.mkdir(parents=True, exist_ok=True)
    aihw = df[df["data_source"] == "AIHW"].sort_values(["_ts", "report_id"]).copy()
    aihw["ep_num"] = aihw["episode_30m"].str.extract(r"ep(\d+)$").astype(int)
    aihw["step_idx"] = aihw.groupby("ep_num").cumcount()
    aihw_out = aihw[["ep_num", "step_idx", "report_date_utc", "state", "state_rank"]]
    aihw_path = fig_in_dir / "aihw_events_30m.csv"
    aihw_out.to_csv(aihw_path, index=False)
    print(f"wrote {aihw_path} ({len(aihw_out):,} rows, {aihw_path.stat().st_size / 1024:.1f} KB)")

    state_counts = df["state"].value_counts().to_dict()
    print(f"state counts: {state_counts}")


if __name__ == "__main__":
    main()

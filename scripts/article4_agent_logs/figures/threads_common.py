"""Shared loader for the activity-thread draft figures (new method, 28 Dec 2026).

Activity thread = scans on one site that asked for the same task (column `task` in
data/article4_agent_logs/scan_fingerprints.csv), split where that task's own stream is quiet for more
than `cut_min` minutes. Same rule as scripts/article4_agent_logs/activity_threads.py.assign_units.
"""
from __future__ import annotations

import pandas as pd


def load_threads(fingerprints_csv, site: str = "AIHW", cut_min: int = 30) -> pd.DataFrame:
    d = pd.read_csv(fingerprints_csv)
    d = d[d["data_source"] == site].copy()
    d["ts"] = pd.to_datetime(d["report_date_utc"], utc=True)
    d = d.sort_values(["ts", "report_id"]).reset_index(drop=True)
    x = d[d["task"].notna()].copy()
    x["t"] = (x["ts"] - pd.Timestamp("2026-01-01", tz="UTC")).dt.total_seconds()
    gap = x.groupby("task")["t"].diff()
    new = (gap.isna() | (gap > cut_min * 60)).astype(int)
    x["thread_num"] = new.groupby(x["task"]).cumsum()
    x["thread"] = x["task"] + "|" + x["thread_num"].astype(str)
    x["state_rank"] = x["state"].astype(int)
    # old 30-minute burst each scan belongs to (site-wide stream, numbered from 1 in time order, as on the old cover)
    td = (d["ts"] - pd.Timestamp("2026-01-01", tz="UTC")).dt.total_seconds()
    d["burst"] = (td.diff().isna() | (td.diff() > 30 * 60)).astype(int).cumsum()
    return x.merge(d[["report_id", "burst"]], on="report_id", how="left")

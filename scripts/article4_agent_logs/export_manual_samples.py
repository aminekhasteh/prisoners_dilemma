"""Export compact, human-reviewable CSV slices from Transluce's urlquery metadata index.

Reads the unpacked archive at ``data/external/transluce_agent_activity/raw/urlquery-agent-activity-2026-09-22-v5/``
and writes four UTF-8 CSVs into ``data/article4_agent_logs/manual_review/`` plus blank columns for
Amin's manual calibration (``manual_label_C_F_D``, ``episode_id_guess``, ``manual_notes``).

Usage:
    python3 scripts/article4_agent_logs/export_manual_samples.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))
import paths  # noqa: E402

PKG_SUBDIR = "urlquery-agent-activity-2026-09-22-v5"
REVIEW_COLS = ["manual_label_C_F_D", "episode_id_guess", "manual_notes"]
KEEP_COLS = [
    "report_date_utc",
    "data_source",
    "broad_class",
    "confidence",
    "disposition",
    "source_basis",
    "matched_sources",
    "gap_from_prev_min",
    "episode_30m",
    "report_id",
    "report_url",
    "why_included",
    "selection_description",
] + REVIEW_COLS

AUS_SOURCES = {"AIHW", "NSW BOCSAR"}
HIGHLIGHT_SOURCES = [
    "UNM digital library",
    "Maryland school report cards",
    "SEC county data",
    "USAspending",
    "DataUSA",
    "Iowa thyroid statistics",
    "Iowa public health / CDC",
    "US Census API",
    "Massachusetts housing / MHP",
    "BC Cancer",
    "Boomlify",
    "Quidax",
    "Thai ONCB",
    "Trading Economics / metals",
]


def count_episodes(ts_series: pd.Series, gap_minutes: int) -> int:
    s = ts_series.dropna().sort_values()
    if s.empty:
        return 0
    diffs = s.diff().dt.total_seconds()
    return int((diffs.isna() | (diffs > gap_minutes * 60)).sum())


def add_episode_cols(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["_ts"] = pd.to_datetime(out["report_date_utc"], errors="coerce", utc=True)
    out = out.sort_values(["data_source", "_ts", "report_id"], na_position="last").reset_index(drop=True)
    diffs_min = out.groupby("data_source", dropna=False)["_ts"].diff().dt.total_seconds() / 60.0
    out["gap_from_prev_min"] = diffs_min.round(2)
    is_new = diffs_min.isna() | (diffs_min > 30.0)
    ep_num = is_new.groupby(out["data_source"].fillna("UNASSIGNED")).cumsum()
    out["episode_30m"] = out["data_source"].fillna("UNASSIGNED").astype(str) + "__ep" + ep_num.astype(str).str.zfill(3)
    return out


def finalize_csv(df: pd.DataFrame, out_path: Path) -> dict:
    out = df.copy()
    for c in REVIEW_COLS:
        if c not in out.columns:
            out[c] = ""
    for c in KEEP_COLS:
        if c not in out.columns:
            out[c] = ""
    out = out[KEEP_COLS]
    out.to_csv(out_path, index=False)
    size = out_path.stat().st_size
    return {"file": out_path.name, "rows": int(len(out)), "size_kb": round(size / 1024, 1)}


def main() -> None:
    ext_dir = paths.external_path("transluce_agent_activity")
    pkg_dir = ext_dir / "raw" / PKG_SUBDIR
    if not pkg_dir.exists():
        raise FileNotFoundError(f"Missing unpacked package at {pkg_dir}. Run fetch_and_inspect.py first.")

    out_dir = paths.DATA_ART4 / "manual_review"
    out_dir.mkdir(parents=True, exist_ok=True)

    reports = pd.read_csv(pkg_dir / "all-reports.csv", low_memory=False)
    sources = pd.read_csv(pkg_dir / "report-sources.csv", low_memory=False)
    provenance = pd.read_csv(pkg_dir / "selection-provenance.csv", low_memory=False)

    # Merge exact source assignments & provenance descriptions onto all-reports
    merged = reports.merge(
        sources[["report_id", "data_source", "source_basis", "matched_sources"]],
        on="report_id",
        how="left",
    ).merge(
        provenance[["report_id", "description"]].rename(columns={"description": "selection_description"}),
        on="report_id",
        how="left",
    )
    merged["data_source"] = merged["data_source"].fillna("UNASSIGNED")
    merged = add_episode_cols(merged)

    stats = []

    # 1. Australia government sample (both NSW BOCSAR rows + AIHW chronological slice capped at 1,000 rows)
    aus_all = merged[merged["data_source"].isin(AUS_SOURCES)].copy()
    print(f"Australia total rows: {len(aus_all):,}")
    print(aus_all.groupby(["data_source", "broad_class", "confidence"], dropna=False).size().to_string())

    if len(aus_all) > 1000:
        bocsar = aus_all[aus_all["data_source"] == "NSW BOCSAR"]
        aihw = aus_all[aus_all["data_source"] == "AIHW"].sort_values(["_ts", "report_id"]).reset_index(drop=True)
        # Keep every non-source_request row first (up to 600), then chronological evenly spaced source_request rows
        non_src = aihw[aihw["broad_class"] != "source_request"]
        src_only = aihw[aihw["broad_class"] == "source_request"]
        if len(non_src) > 600:
            non_src_idx = [int(round(i * (len(non_src) - 1) / 599)) for i in range(600)]
            non_src_pick = non_src.iloc[non_src_idx]
        else:
            non_src_pick = non_src
        remaining = max(0, 1000 - len(bocsar) - len(non_src_pick))
        if len(src_only) > remaining and remaining > 0:
            src_idx = [int(round(i * (len(src_only) - 1) / (remaining - 1))) for i in range(remaining)]
            src_pick = src_only.iloc[src_idx]
        else:
            src_pick = src_only
        aus_sample = pd.concat([bocsar, non_src_pick, src_pick], ignore_index=True)
    else:
        aus_sample = aus_all

    aus_sample = aus_sample.sort_values(["data_source", "_ts", "report_id"]).reset_index(drop=True)
    stats.append(finalize_csv(aus_sample, out_dir / "australia_gov_all.csv"))

    # 2. Non-Australian gov, edu, and notable reviewed episodes (up to 300 chronological rows)
    hi_frames = []
    per_source_cap = {
        "UNM digital library": 35,
        "Maryland school report cards": 25,
        "SEC county data": 25,
        "USAspending": 25,
        "DataUSA": 25,
        "Iowa thyroid statistics": 20,
        "Iowa public health / CDC": 5,
        "US Census API": 5,
        "Massachusetts housing / MHP": 3,
        "BC Cancer": 2,
        "Boomlify": 22,
        "Quidax": 15,
        "Thai ONCB": 29,
        "Trading Economics / metals": 1,
    }
    for src in HIGHLIGHT_SOURCES:
        sub = merged[merged["data_source"] == src].sort_values(["_ts", "report_id"]).reset_index(drop=True)
        cap = per_source_cap.get(src, 20)
        if len(sub) > cap:
            # Prefer non-source_request rows plus evenly spaced coverage across timeline
            non_src = sub[sub["broad_class"] != "source_request"]
            src_only = sub[sub["broad_class"] == "source_request"]
            picks = []
            take_non = min(len(non_src), cap)
            if take_non > 0:
                idx = [int(round(i * (len(non_src) - 1) / max(1, take_non - 1))) for i in range(take_non)] if take_non > 1 else [0]
                picks.append(non_src.iloc[idx])
            rem = cap - take_non
            if rem > 0 and len(src_only) > 0:
                idx = [int(round(i * (len(src_only) - 1) / max(1, rem - 1))) for i in range(rem)] if rem > 1 else [0]
                picks.append(src_only.iloc[idx])
            sub = pd.concat(picks, ignore_index=True)
        hi_frames.append(sub)
    hi_df = pd.concat(hi_frames, ignore_index=True).sort_values(["data_source", "_ts", "report_id"]).head(300)
    stats.append(finalize_csv(hi_df, out_dir / "gov_and_edu_highlights.csv"))

    # 3. Stratified random sample of 200 rows (seed=42) across (broad_class, confidence, top sources)
    merged["conf_fill"] = merged["confidence"].fillna("blank")
    strata_cols = ["broad_class", "conf_fill"]
    sample_parts = []
    grouped = merged.groupby(strata_cols, dropna=False)
    total_n = len(merged)
    quotas = {}
    for key, g in grouped:
        quotas[key] = max(2, int(round(200 * len(g) / total_n)))
    # Trim largest stratum if sum > 200
    while sum(quotas.values()) > 200:
        largest = max(quotas, key=lambda k: quotas[k])
        quotas[largest] -= 1
    while sum(quotas.values()) < 200:
        largest = max(grouped.size().index, key=lambda k: grouped.size()[k])
        quotas[largest] += 1

    for key, g in grouped:
        k = min(len(g), quotas[key])
        sample_parts.append(g.sample(n=k, random_state=42))
    strat_df = pd.concat(sample_parts, ignore_index=True).sort_values(["_ts", "report_id"]).reset_index(drop=True)
    stats.append(finalize_csv(strat_df, out_dir / "stratified_sample_200.csv"))

    # 4. Source, class, confidence, and idle-gap episode audit across ALL 38,160 rows
    audit_rows = []
    for src, g in merged.groupby("data_source", dropna=False):
        ts_valid = g["_ts"].dropna()
        audit_rows.append({
            "data_source": str(src),
            "total_reports": int(len(g)),
            "included": int((g["disposition"] == "included").sum()),
            "review_required": int((g["disposition"] == "review_required").sum()),
            "background": int((g["disposition"] == "background").sum()),
            "significant": int((g["confidence"] == "significant").sum()),
            "suggestive": int((g["confidence"] == "suggestive").sum()),
            "source_request": int((g["broad_class"] == "source_request").sum()),
            "indirection": int((g["broad_class"] == "indirection").sum()),
            "custom_program": int((g["broad_class"] == "custom_program").sum()),
            "pct_non_source_request": round(100.0 * (g["broad_class"] != "source_request").mean(), 1),
            "episodes_15m_gap": count_episodes(ts_valid, 15),
            "episodes_30m_gap": count_episodes(ts_valid, 30),
            "episodes_60m_gap": count_episodes(ts_valid, 60),
            "first_utc": ts_valid.min().isoformat() if not ts_valid.empty else "",
            "last_utc": ts_valid.max().isoformat() if not ts_valid.empty else "",
            "has_provenance_notes": int(g["selection_description"].notna().sum()),
            "schema_note": "Transluce zip omits session_id/agent_id/IP/target_url/HTTP status; episode counts are lower bounds",
        })
    audit_df = pd.DataFrame(audit_rows).sort_values("total_reports", ascending=False).reset_index(drop=True)
    audit_path = out_dir / "identifier_and_tag_audit.csv"
    audit_df.to_csv(audit_path, index=False)
    stats.append({"file": audit_path.name, "rows": int(len(audit_df)), "size_kb": round(audit_path.stat().st_size / 1024, 1)})

    # Summary JSON for quick reference
    summary = {
        "total_reports_in_union": int(len(merged)),
        "australia_total_rows": int(len(aus_all)),
        "australia_exported_rows": int(len(aus_sample)),
        "australia_breakdown": (
            aus_all.groupby(["data_source", "broad_class", "confidence"], dropna=False)
            .size()
            .reset_index(name="count")
            .to_dict(orient="records")
        ),
        "exported_files": stats,
        "total_exported_kb": round(sum(s["size_kb"] for s in stats), 1),
    }
    (paths.RES_ART4 / "manual_review_export_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("\nExported manual review CSVs:")
    for s in stats:
        print(f"  {s['file']}: {s['rows']:,} rows ({s['size_kb']:.1f} KB)")
    print(f"Total exported size: {summary['total_exported_kb']:.1f} KB")


if __name__ == "__main__":
    main()

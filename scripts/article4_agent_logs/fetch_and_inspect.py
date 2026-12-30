"""Download and profile Transluce's urlquery.net agent-activity archive.

Stores raw downloads in gitignored ``data/external/transluce_agent_activity/``
and writes compact schema/summary reports to ``results/article4_agent_logs/``.

Usage:
    python3 scripts/article4_agent_logs/fetch_and_inspect.py [--force]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import sys
import urllib.request
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qsl, urlparse

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))
import paths  # noqa: E402

DATASET_URL = "https://transluce.org/data/urlquery-agent-activity-2026-09-23.zip"
ARCHIVE_NAME = "urlquery-agent-activity-2026-09-23.zip"

ID_KEYWORDS = [
    "session", "agent", "user", "account", "submit", "ip", "asn", "tag",
    "uqtag", "uqscan", "tok", "id", "uuid", "cluster", "group", "run",
    "source", "label", "tier", "evidence", "status", "http", "hash",
    "client", "header", "cookie", "referer", "referrer", "proxy", "url",
]

DOMAIN_WATCHLIST = {
    "australia_gov": (".gov.au", "aihw", "medicare", "servicesaustralia", "health.gov.au"),
    "us_gov": (".gov", "ed.gov", "ocrdata"),
    "canada_gov": (".gc.ca", "bac-lac"),
    "unm_edu": ("unm.edu",),
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def repo_rel_str(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(paths.REPO_ROOT.resolve()))
    except ValueError:
        return path.name


def download_archive(url: str, dest: Path, force: bool = False) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and not force:
        size = dest.stat().st_size
        return {
            "url": url,
            "path": repo_rel_str(dest),
            "downloaded_now": False,
            "size_bytes": size,
            "size_mb": round(size / (1024 * 1024), 3),
            "sha256": sha256_file(dest),
        }

    req = urllib.request.Request(
        url,
        headers={"User-Agent": "prisoners-dilemma-research/1.0 (+https://github.com/aminekhasteh/prisoners_dilemma)"},
    )
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(req, timeout=120) as resp, tmp.open("wb") as out:
        status = getattr(resp, "status", 200)
        if status != 200:
            raise RuntimeError(f"Unexpected HTTP status {status} from {url}")
        while True:
            chunk = resp.read(1024 * 1024)
            if not chunk:
                break
            out.write(chunk)
    tmp.replace(dest)
    size = dest.stat().st_size
    return {
        "url": url,
        "path": repo_rel_str(dest),
        "downloaded_now": True,
        "size_bytes": size,
        "size_mb": round(size / (1024 * 1024), 3),
        "sha256": sha256_file(dest),
    }


def safe_extract(zip_path: Path, raw_dir: Path, force: bool = False) -> list[str]:
    if raw_dir.exists() and any(raw_dir.rglob("*")) and not force:
        return [str(p.relative_to(raw_dir)) for p in sorted(raw_dir.rglob("*")) if p.is_file()]

    raw_dir.mkdir(parents=True, exist_ok=True)
    base = raw_dir.resolve()
    extracted: list[str] = []
    with zipfile.ZipFile(zip_path, "r") as zf:
        for member in zf.infolist():
            if member.is_dir():
                continue
            target = (raw_dir / member.filename).resolve()
            if not str(target).startswith(str(base) + "/"):
                raise RuntimeError(f"Unsafe zip entry detected: {member.filename}")
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(member, "r") as src, target.open("wb") as dst:
                while True:
                    chunk = src.read(1024 * 1024)
                    if not chunk:
                        break
                    dst.write(chunk)
            extracted.append(str(target.relative_to(raw_dir)))
    return sorted(extracted)


def trunc(val: object, limit: int = 160) -> str:
    s = "" if val is None else str(val)
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) > limit:
        return s[: limit - 3] + "..."
    return s


def load_dataframe(path: Path) -> tuple[pd.DataFrame | None, str]:
    ext = path.suffix.lower()
    if ext == ".csv":
        return pd.read_csv(path, low_memory=False), "csv"
    if ext == ".tsv":
        return pd.read_csv(path, sep="\t", low_memory=False), "tsv"
    if ext in (".jsonl", ".ndjson"):
        return pd.read_json(path, lines=True), "jsonl"
    if ext == ".parquet":
        return pd.read_parquet(path), "parquet"
    if ext == ".json":
        with path.open("r", encoding="utf-8", errors="replace") as f:
            data = json.load(f)
        if isinstance(data, list):
            if data and isinstance(data[0], dict):
                return pd.json_normalize(data), "json_list"
            return pd.DataFrame({"value": data}), "json_list_scalar"
        if isinstance(data, dict):
            # Look for a single dominant list of dicts
            list_keys = [k for k, v in data.items() if isinstance(v, list) and v and isinstance(v[0], dict)]
            if len(list_keys) == 1:
                return pd.json_normalize(data[list_keys[0]]), f"json_dict[{list_keys[0]}]"
            return pd.DataFrame([{"key": k, "type": type(v).__name__, "preview": trunc(v, 140)} for k, v in data.items()]), "json_dict_meta"
    return None, "unsupported"


def count_lines(path: Path) -> int:
    with path.open("rb") as f:
        return sum(1 for _ in f)


def extract_host(raw: object) -> str | None:
    if raw is None or (isinstance(raw, float) and pd.isna(raw)):
        return None
    s = str(raw).strip()
    if not s:
        return None
    if "://" not in s:
        if "." not in s or " " in s:
            return None
        s_parse = "http://" + s
    else:
        s_parse = s
    try:
        host = urlparse(s_parse).hostname
        return host.lower() if host else None
    except Exception:
        return None


def match_watchlist(host: str) -> list[str]:
    hits = []
    for group, tokens in DOMAIN_WATCHLIST.items():
        if group == "us_gov":
            if host.endswith(".gov") and not host.endswith(".gov.au"):
                hits.append(group)
            elif any(tok in host for tok in ("ed.gov", "ocrdata")):
                hits.append(group)
        elif group == "canada_gov":
            if host.endswith(".gc.ca") or "bac-lac" in host:
                hits.append(group)
        else:
            if any(tok in host for tok in tokens):
                hits.append(group)
    return hits


def profile_dataframe(df: pd.DataFrame, rel_path: str) -> dict:
    n_rows = int(len(df))
    cols_info = []
    for col in df.columns:
        ser = df[col]
        non_null = int(ser.notna().sum())
        miss_pct = round(100.0 * (1.0 - non_null / n_rows), 2) if n_rows else 0.0
        # Hashable check for nunique on nested JSON columns
        try:
            n_uniq = int(ser.nunique(dropna=True))
        except TypeError:
            n_uniq = int(ser.astype(str).nunique(dropna=True))
        samples = []
        seen = set()
        for v in ser.dropna().head(40):
            tv = trunc(v)
            if tv and tv not in seen:
                samples.append(tv)
                seen.add(tv)
            if len(samples) == 3:
                break
        cols_info.append({
            "column": str(col),
            "dtype": str(ser.dtype),
            "non_null": non_null,
            "missing_pct": miss_pct,
            "unique_count": n_uniq,
            "id_keyword_match": any(kw in str(col).lower() for kw in ID_KEYWORDS),
            "samples": samples,
        })

    # Detect timestamp columns
    ts_cols = [
        str(c) for c in df.columns
        if any(k in str(c).lower() for k in ("time", "date", "created", "submitted", "seen", "stamp"))
    ]
    ts_summary = {}
    parsed_primary_ts = None
    primary_ts_col = None
    for c in ts_cols:
        try:
            parsed = pd.to_datetime(df[c], errors="coerce", utc=True)
            valid = parsed.dropna()
            if len(valid) > 0:
                ts_summary[c] = {
                    "valid_count": int(len(valid)),
                    "min": valid.min().isoformat(),
                    "max": valid.max().isoformat(),
                }
                if parsed_primary_ts is None or len(valid) > len(parsed_primary_ts.dropna()):
                    parsed_primary_ts = parsed
                    primary_ts_col = c
        except Exception:
            continue

    # Detect URL/domain columns
    url_cols = [
        str(c) for c in df.columns
        if any(k in str(c).lower() for k in ("url", "domain", "host", "target", "addr", "link", "site"))
    ]
    # Also detect object columns whose sample looks like URLs
    if not url_cols:
        for c in df.columns:
            sample = df[c].dropna().astype(str).head(25)
            if len(sample) and sample.str.contains(r"https?://", regex=True).mean() > 0.3:
                url_cols.append(str(c))

    host_counter: Counter[str] = Counter()
    param_key_counter: Counter[str] = Counter()
    tag_val_counter: Counter[str] = Counter()
    primary_host_series = None
    primary_url_col = None
    best_host_hits = 0

    for c in url_cols:
        ser = df[c]
        hosts = ser.map(extract_host)
        valid_hosts = int(hosts.notna().sum())
        if valid_hosts > best_host_hits:
            best_host_hits = valid_hosts
            primary_host_series = hosts
            primary_url_col = c
        # Only parse query params on columns that actually hold URLs
        if valid_hosts > 0:
            for val in ser.dropna().head(50000):
                s = str(val)
                if "?" in s:
                    try:
                        q = urlparse(s).query
                        for k, v in parse_qsl(q, keep_blank_values=False):
                            kl = k.lower()
                            param_key_counter[k] += 1
                            if any(tk in kl for tk in ("tag", "tok", "uqtag", "uqscan", "session", "id", "agent", "flood", "expt", "run", "chatgpt")):
                                tag_val_counter[f"{k}={trunc(v, 60)}"] += 1
                    except Exception:
                        pass

    watchlist_counts = {g: 0 for g in DOMAIN_WATCHLIST}
    watchlist_domains: dict[str, Counter[str]] = {g: Counter() for g in DOMAIN_WATCHLIST}
    if primary_host_series is not None:
        for h in primary_host_series.dropna():
            host_counter[h] += 1
            for g in match_watchlist(h):
                watchlist_counts[g] += 1
                watchlist_domains[g][h] += 1

    # Candidate episode counts using host + idle gap thresholds
    episode_counts = {}
    if primary_host_series is not None and parsed_primary_ts is not None:
        tmp = pd.DataFrame({"host": primary_host_series, "ts": parsed_primary_ts}).dropna()
        if len(tmp) > 0:
            tmp = tmp.sort_values(["host", "ts"])
            diffs = tmp.groupby("host")["ts"].diff().dt.total_seconds()
            for gap_min in (15, 30, 60):
                starts = diffs.isna() | (diffs > gap_min * 60)
                n_ep = int(starts.sum())
                episode_counts[f"{gap_min}m"] = {
                    "episodes": n_ep,
                    "hosts_with_ts": int(tmp["host"].nunique()),
                    "rows_with_host_and_ts": int(len(tmp)),
                }

    # Audit keyword-matched low-cardinality columns
    id_col_value_counts = {}
    for info in cols_info:
        c = info["column"]
        if info["id_keyword_match"] and 1 <= info["unique_count"] <= 40:
            vc = df[c].astype(str).value_counts(dropna=False).head(15)
            id_col_value_counts[c] = {trunc(k, 80): int(v) for k, v in vc.items()}

    return {
        "file": rel_path,
        "rows": n_rows,
        "columns": int(len(df.columns)),
        "column_details": cols_info,
        "timestamp_columns": ts_summary,
        "primary_timestamp_column": primary_ts_col,
        "url_columns_detected": url_cols,
        "primary_url_column": primary_url_col,
        "unique_hosts": int(len(host_counter)),
        "top_30_hosts": [{"host": h, "count": int(cnt)} for h, cnt in host_counter.most_common(30)],
        "watchlist_counts": watchlist_counts,
        "watchlist_top_domains": {
            g: [{"host": h, "count": int(cnt)} for h, cnt in cntr.most_common(15)]
            for g, cntr in watchlist_domains.items()
        },
        "top_30_query_params": [{"param": k, "count": int(v)} for k, v in param_key_counter.most_common(30)],
        "top_30_tag_param_values": [{"pair": k, "count": int(v)} for k, v in tag_val_counter.most_common(30)],
        "id_keyword_low_cardinality_values": id_col_value_counts,
        "candidate_episodes_by_host_idle_gap": episode_counts,
    }


def inspect_sqlite(path: Path, rel_path: str) -> dict:
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    tables = []
    try:
        cur = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        for (name,) in cur.fetchall():
            cnt = conn.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
            cols = [row[1] for row in conn.execute(f'PRAGMA table_info("{name}")').fetchall()]
            tables.append({"table": name, "rows": int(cnt), "columns": cols})
    finally:
        conn.close()
    return {"file": rel_path, "format": "sqlite", "tables": tables}


def render_markdown(report: dict) -> str:
    lines: list[str] = []
    dl = report["archive"]
    lines.append("# Article 4 — Transluce `urlquery.net` Dataset Profile")
    lines.append("")
    lines.append(f"- **Generated (UTC):** `{report['generated_at_utc']}`")
    lines.append(f"- **Source URL:** {dl['url']}")
    lines.append(f"- **Archive path:** `{dl['path']}`")
    lines.append(f"- **Archive size:** `{dl['size_mb']:.3f} MB` (`{dl['size_bytes']:,}` bytes)")
    lines.append(f"- **Archive SHA-256:** `{dl['sha256']}`")
    lines.append(f"- **Extracted files:** `{len(report['files'])}` (`{report['total_extracted_mb']:.3f} MB` total)")
    lines.append("")

    lines.append("## Extracted File Inventory")
    lines.append("")
    lines.append("| Relative Path | Ext | Size (MB) | Format / Rows |")
    lines.append("|---|---|---:|---|")
    for f in report["files"]:
        fmt = f.get("format", "")
        rows = f.get("rows")
        extra = f"{fmt} ({rows:,} rows)" if rows is not None else fmt or f"{f.get('lines', '—')} lines"
        lines.append(f"| `{f['file']}` | `{f['ext']}` | {f['size_mb']:.3f} | {extra} |")
    lines.append("")

    for prof in report["tabular_profiles"]:
        lines.append(f"## Profile: `{prof['file']}`")
        lines.append("")
        lines.append(f"- **Rows:** `{prof['rows']:,}`")
        lines.append(f"- **Columns:** `{prof['columns']}`")
        lines.append(f"- **Primary URL column:** `{prof['primary_url_column']}` (all detected: `{prof['url_columns_detected']}`)")
        lines.append(f"- **Primary timestamp column:** `{prof['primary_timestamp_column']}`")
        lines.append(f"- **Unique hosts:** `{prof['unique_hosts']:,}`")
        lines.append("")

        if prof["timestamp_columns"]:
            lines.append("### Timestamp Ranges")
            lines.append("")
            for c, ts in prof["timestamp_columns"].items():
                lines.append(f"- `{c}`: `{ts['min']}` to `{ts['max']}` (`{ts['valid_count']:,}` valid)")
            lines.append("")

        lines.append("### Schema & Identifier Audit")
        lines.append("")
        lines.append("| Column | Dtype | Non-Null | Missing % | Unique | ID/Meta Keyword? | Sample Values |")
        lines.append("|---|---|---:|---:|---:|---|---|")
        for col in prof["column_details"]:
            s_str = " · ".join(f"`{x.replace('|', '\\|')}`" for x in col["samples"])
            kw_flag = "YES" if col["id_keyword_match"] else ""
            lines.append(
                f"| `{col['column']}` | `{col['dtype']}` | {col['non_null']:,} | {col['missing_pct']:.2f}% | "
                f"{col['unique_count']:,} | {kw_flag} | {s_str} |"
            )
        lines.append("")

        if prof["id_keyword_low_cardinality_values"]:
            lines.append("### Low-Cardinality Identifier / Metadata Columns")
            lines.append("")
            for c, vc in prof["id_keyword_low_cardinality_values"].items():
                pairs = ", ".join(f"`{k}` ({v:,})" for k, v in vc.items())
                lines.append(f"- **`{c}`:** {pairs}")
            lines.append("")

        if prof["watchlist_counts"] and any(prof["watchlist_counts"].values()):
            lines.append("### Target Watchlist Matches")
            lines.append("")
            for g, cnt in prof["watchlist_counts"].items():
                top_d = ", ".join(f"`{x['host']}` ({x['count']:,})" for x in prof["watchlist_top_domains"][g][:10])
                lines.append(f"- **{g}:** `{cnt:,}` rows — {top_d or 'none'}")
            lines.append("")

        if prof["candidate_episodes_by_host_idle_gap"]:
            lines.append("### Candidate Episodes by `(host)` + Idle-Gap Threshold")
            lines.append("")
            lines.append("| Gap Threshold | Candidate Episodes | Hosts w/ Timestamp | Rows w/ Host+TS |")
            lines.append("|---|---:|---:|---:|")
            for gap, info in prof["candidate_episodes_by_host_idle_gap"].items():
                lines.append(f"| `{gap}` | {info['episodes']:,} | {info['hosts_with_ts']:,} | {info['rows_with_host_and_ts']:,} |")
            lines.append("")

        if prof["top_30_hosts"]:
            lines.append("### Top 30 Target Hosts")
            lines.append("")
            lines.append("| Rank | Host | Count |")
            lines.append("|---:|---|---:|")
            for idx, item in enumerate(prof["top_30_hosts"], start=1):
                lines.append(f"| {idx} | `{item['host']}` | {item['count']:,} |")
            lines.append("")

        if prof["top_30_query_params"]:
            lines.append("### Top 30 URL Query Parameters")
            lines.append("")
            lines.append("| Param | Count |")
            lines.append("|---|---:|")
            for item in prof["top_30_query_params"]:
                lines.append(f"| `{item['param']}` | {item['count']:,} |")
            lines.append("")

        if prof["top_30_tag_param_values"]:
            lines.append("### Top 30 Tag/Token/ID Parameter Values")
            lines.append("")
            lines.append("| Key=Value | Count |")
            lines.append("|---|---:|")
            for item in prof["top_30_tag_param_values"]:
                val = item["pair"].replace("|", "\\|")
                lines.append(f"| `{val}` | {item['count']:,} |")
            lines.append("")

    for sq in report["sqlite_profiles"]:
        lines.append(f"## SQLite Database: `{sq['file']}`")
        lines.append("")
        for t in sq["tables"]:
            lines.append(f"- `{t['table']}`: `{t['rows']:,}` rows, columns `{t['columns']}`")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="Re-download and re-extract archive")
    args = parser.parse_args()

    ext_dir = paths.external_path("transluce_agent_activity")
    zip_path = ext_dir / ARCHIVE_NAME
    raw_dir = ext_dir / "raw"
    out_dir = paths.RES_ART4
    out_dir.mkdir(parents=True, exist_ok=True)

    dl = download_archive(DATASET_URL, zip_path, force=args.force)
    print(f"archive: {dl['size_mb']:.3f} MB ({dl['size_bytes']:,} bytes), downloaded_now={dl['downloaded_now']}")

    rel_files = safe_extract(zip_path, raw_dir, force=args.force)
    print(f"extracted {len(rel_files)} files into {raw_dir}")

    inventory = []
    tabular_profiles = []
    sqlite_profiles = []
    total_extracted_bytes = 0

    for rel in rel_files:
        fpath = raw_dir / rel
        size = fpath.stat().st_size
        total_extracted_bytes += size
        ext = fpath.suffix.lower()
        entry = {
            "file": rel,
            "ext": ext,
            "size_bytes": size,
            "size_mb": round(size / (1024 * 1024), 3),
        }

        if ext in (".csv", ".tsv", ".jsonl", ".ndjson", ".json", ".parquet"):
            try:
                df, fmt = load_dataframe(fpath)
                entry["format"] = fmt
                if df is not None:
                    entry["rows"] = int(len(df))
                    tabular_profiles.append(profile_dataframe(df, rel))
                    print(f"  profiled {rel}: {fmt}, {len(df):,} rows x {len(df.columns)} cols")
            except Exception as exc:
                entry["format"] = f"error: {exc}"
                print(f"  ERROR profiling {rel}: {exc}")
        elif ext in (".sqlite", ".sqlite3", ".db"):
            try:
                sq = inspect_sqlite(fpath, rel)
                entry["format"] = "sqlite"
                sqlite_profiles.append(sq)
                print(f"  inspected sqlite {rel}: {len(sq['tables'])} tables")
            except Exception as exc:
                entry["format"] = f"sqlite error: {exc}"
        elif ext in (".txt", ".md", ".log"):
            try:
                entry["lines"] = count_lines(fpath)
                entry["format"] = "text"
            except Exception:
                entry["format"] = "text"
        else:
            entry["format"] = "other"

        inventory.append(entry)

    report = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "archive": dl,
        "raw_dir": repo_rel_str(raw_dir),
        "total_extracted_bytes": total_extracted_bytes,
        "total_extracted_mb": round(total_extracted_bytes / (1024 * 1024), 3),
        "files": inventory,
        "tabular_profiles": tabular_profiles,
        "sqlite_profiles": sqlite_profiles,
    }

    json_path = out_dir / "dataset_profile.json"
    md_path = out_dir / "dataset_profile.md"
    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    md_path.write_text(render_markdown(report), encoding="utf-8")
    print(f"wrote {md_path} and {json_path}")
    print(f"total extracted size: {report['total_extracted_mb']:.3f} MB")


if __name__ == "__main__":
    main()

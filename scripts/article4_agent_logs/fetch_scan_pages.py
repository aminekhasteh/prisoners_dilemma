"""Download the public urlquery.net scan page behind each report of the three incident sites.

The Transluce release leaves out what was submitted. Each public report page shows it
("Submitted URL"), which is the only per-scan fingerprint available: the task target (Tableau view,
library item, data cube), the proxy or base64 service used, and any tunnel or webhook endpoint
the sender set up. Pages are cached under the gitignored
``data/external/transluce_agent_activity/report_pages/`` and parsed by fingerprint_checks.py.

About 5,360 pages at ~3.5 pages a second (3 threads, polite pause) take ~25 minutes.

Usage:
    python3 scripts/article4_agent_logs/fetch_scan_pages.py [--sites "AIHW" "DataUSA"]
"""
from __future__ import annotations

import argparse
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))
import paths  # noqa: E402

PKG_SUBDIR = "urlquery-agent-activity-2026-09-22-v5"
SITES = ("AIHW", "UNM digital library", "DataUSA")


def pages_dir() -> Path:
    return paths.external_path("transluce_agent_activity") / "report_pages"


def fetch_one(report_id: str, out: Path) -> str:
    path = out / f"{report_id}.html"
    if path.exists() and path.stat().st_size > 5000:
        return "cached"
    req = urllib.request.Request(f"https://urlquery.net/report/{report_id}",
                                 headers={"User-Agent": "Mozilla/5.0 (research script)"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                path.write_bytes(r.read())
            time.sleep(0.3)
            return "ok"
        except Exception:  # noqa: BLE001 - retry any network error
            time.sleep(2 * (attempt + 1))
    return "fail"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sites", nargs="+", default=list(SITES))
    args = ap.parse_args()
    pkg = paths.external_path("transluce_agent_activity") / "raw" / PKG_SUBDIR
    src = pd.read_csv(pkg / "report-sources.csv")
    ids = src.loc[src["data_source"].isin(args.sites), "report_id"].tolist()
    out = pages_dir()
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(lambda i: fetch_one(i, out), ids))
    print(pd.Series(res).value_counts().to_dict(), f"{time.time() - t0:.0f}s for {len(ids)} reports")


if __name__ == "__main__":
    main()

"""Did the pages that AIHW senders packed into httpbin-style links actually run?

For every AIHW D1/D2 scan whose submitted URL is on an httpbin-style service (httpbin.org and its
copies, httpbun.com, pie.dev, nghttp2.org/httpbin/), read its cached urlquery.net page and record:
the MIME type the scanner's browser got back (text/html means it opened the decoded page as a web
page, text/plain means it only showed the code), and whether the browser then contacted any
aihw.gov.au host or Mapbox (Tableau dashboards load Mapbox tiles once they render).

Contacting aihw.gov.au shows the page ran and reached the site, not that data came back.

Writes ``results/article4_agent_logs/validation/httpbin_reach.csv`` (per host) and
``httpbin_reach_scans.csv`` (per scan).

Usage:
    python3 scripts/article4_agent_logs/httpbin_reach.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_scan_pages import pages_dir  # noqa: E402
from fingerprint_checks import field, page_lines  # noqa: E402
from validate_segmentation import OUT  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))
import paths  # noqa: E402

HTTPBIN_LIKE = re.compile(r"httpbin|httpbun|pie\.dev|nghttp2\.org")
FOOTER = "Website behavior, infrastructure, and security evidence. Built for investigation."


def observed_hosts(lines: list[str]) -> list[str]:
    if "Host infrastructure" not in lines:
        return []
    i = lines.index("Host infrastructure")
    j = lines.index(FOOTER) if FOOTER in lines else len(lines)
    return [x for x in lines[i:j] if re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,}", x)]


def main() -> None:
    fp = pd.read_csv(paths.DATA_ART4 / "scan_fingerprints.csv")
    d = fp[(fp["data_source"] == "AIHW") & (fp["state"] > 0)]
    rows = []
    for rid, state in zip(d["report_id"], d["state"]):
        p = pages_dir() / f"{rid}.html"
        if not p.exists():
            continue
        L = page_lines(p)
        url = field(L, "Submitted URL") or ""
        host = urlsplit(url).netloc.lower()
        if not HTTPBIN_LIKE.search(host):
            continue
        hosts = observed_hosts(L)
        rows.append({"report_id": rid, "class": {1: "D1", 2: "D2"}[state], "host": host,
                     "path_start": urlsplit(url).path[:16], "final_mime": field(L, "Final DOM MIME"),
                     "contacted_aihw": any(h.endswith("aihw.gov.au") for h in hosts),
                     "contacted_mapbox": any(h.endswith("mapbox.com") for h in hosts)})
    s = pd.DataFrame(rows)
    s.to_csv(OUT / "httpbin_reach_scans.csv", index=False)
    s["html"] = s["final_mime"].fillna("").str.contains("html")
    g = s.groupby("host").agg(scans=("class", "size"), D1=("class", lambda c: (c == "D1").sum()),
                              D2=("class", lambda c: (c == "D2").sum()), opened_as_html=("html", "sum"),
                              contacted_aihw=("contacted_aihw", "sum"), contacted_mapbox=("contacted_mapbox", "sum"))
    g.loc["ALL"] = g.sum()
    g["pct_contacted_aihw"] = (100 * g["contacted_aihw"] / g["scans"]).round(1)
    g.sort_values("scans", ascending=False).to_csv(OUT / "httpbin_reach.csv")
    print(g.sort_values("scans", ascending=False).to_string())
    print("of", int((d["state"] > 0).sum()), "AIHW D1/D2 scans")


if __name__ == "__main__":
    main()

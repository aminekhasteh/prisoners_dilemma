"""Use what each scan submitted (from its public urlquery.net page) to check the idle-gap episodes.

Reads pages cached by fetch_scan_pages.py, writes a compact fingerprint table to
``data/article4_agent_logs/scan_fingerprints.csv`` and tests to
``results/article4_agent_logs/validation/``:

- ``fingerprint_task_switch_by_gap.csv``: how often the task target changes between back-to-back
  scans, by the wait between them. If a 30-minute silence marks a new agent, the task should change
  far more often across it than across a shorter pause.
- ``fingerprint_tests.csv``: Fisher test (break vs 5-30 min pause), switches within 60 s, and a
  mixing index with a within-episode shuffle test (0 = tasks done one after another,
  1 = tasks as mixed as a random order).
- ``fingerprint_endpoints.csv``: tunnel and webhook endpoints the senders set up, when each was used
  and which episode it fell in. serveo and sslip hostnames carry the sender's IP address,
  written here as client-A, client-B... so the file keeps which ones match without the address.
- ``fingerprint_labels.csv``: page titles the senders wrote into base64 pages (A0..., A2..., A3...).

Task target per site: AIHW = topic (PBS medicines data vs Mental health in aged care, from any
aihw.gov.au address in the URL or its decoded payload); UNM = library item; DataUSA = data cube.

Usage:
    python3 scripts/article4_agent_logs/fingerprint_checks.py
"""
from __future__ import annotations

import base64
import html
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_scan_pages import pages_dir  # noqa: E402
from validate_segmentation import OUT, SITES, load_events  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))
import paths  # noqa: E402

ENDPOINT_RE = re.compile(
    r"([a-z0-9-]+\.(?:lhr\.life|sslip\.io|serveousercontent\.com|trycloudflare\.com|ngrok-free\.app|"
    r"ngrok\.io|loca\.lt|requestcatcher\.com|pipedream\.net|appwrite\.network))")
GAP_BINS = [-1, 0, 5, 60, 300, 900, 1800, 1e12]
GAP_LABELS = ["0s", "1-5s", "5-60s", "1-5m", "5-15m", "15-30m", ">30m (episode break)"]


def page_lines(path: Path) -> list[str]:
    s = path.read_text(errors="replace")
    s = re.sub(r"<script.*?</script>|<style.*?</style>", "", s, flags=re.S)
    return [x.strip() for x in html.unescape(re.sub(r"<[^>]+>", "\n", s)).split("\n") if x.strip()]


def field(lines: list[str], key: str) -> str | None:
    return lines[lines.index(key) + 1] if key in lines else None


def decode_b64(s: str) -> str:
    s = unquote(s).replace("-", "+").replace("_", "/")
    try:
        return base64.b64decode(s + "=" * (-len(s) % 4)).decode("utf-8", "replace")
    except Exception:  # noqa: BLE001
        return ""


def blob_of(url: str) -> tuple[str, str]:
    m = re.search(r"/base64/([^?#]+)", url)
    payload = decode_b64(m.group(1)) if m else ""
    return unquote(unquote(url)) + " " + payload, payload


def task_key(site: str, text: str) -> str | None:
    low = text.lower()
    if site == "AIHW":
        if "aihw.gov.au" not in low:
            return None
        pbs = bool(re.search(r"pbs|medicine|atc1|atc2|hwe-098|prescription", low))
        mh = bool(re.search(r"age.?115|mental", low))
        return "PBS" if pbs and not mh else "MH" if mh and not pbs else "both" if pbs and mh else None
    if site == "UNM digital library":
        m = re.search(r"collection/(\w+)/id/(\d+)", text) or re.search(r"iiif/2/(\w+):(\d+)", text)
        return f"{m.group(1)}:{m.group(2)}" if m else None
    if site == "DataUSA":
        m = re.search(r"cubes?[=/]([a-z0-9_]+)", text)
        return m.group(1) if m else None
    return None


IP_IN_HOST = re.compile(r"(\d{1,3}-\d{1,3}-\d{1,3}-\d{1,3})(?=\.(?:serveousercontent\.com|sslip\.io))")


def mask_ips(endpoints: pd.Series) -> pd.Series:
    """serveo and sslip hostnames carry the sender's IP address. Keep which hostnames share an
    address (that is the evidence) but write a label like client-A instead of the address."""
    ips = sorted({m for e in endpoints.dropna() for m in IP_IN_HOST.findall(e)})
    label = {ip: f"client-{chr(65 + i)}" for i, ip in enumerate(ips)}
    return endpoints.map(lambda e: IP_IN_HOST.sub(lambda m: label[m.group(1)], e) if isinstance(e, str) else e)


def build_fingerprints(d: pd.DataFrame) -> pd.DataFrame:
    pdir = pages_dir()
    rows = []
    for _, r in d[d["data_source"].isin(SITES)].iterrows():
        p = pdir / f"{r.report_id}.html"
        url = None
        if p.exists():
            url = field(page_lines(p), "Submitted URL")
        text, payload = blob_of(url or "")
        title = re.search(r"<title>(.*?)</title>", payload, re.S)
        ends = sorted(set(ENDPOINT_RE.findall(text.lower()))
                      | {"webhook.site/" + x for x in re.findall(r"webhook\.site/([0-9a-f]{8})", text.lower())})
        rows.append({"report_id": r.report_id, "data_source": r.data_source, "report_date_utc": r.report_date_utc,
                     "state": r.state, "page_found": url is not None,
                     "submitted_host": urlsplit(url).netloc.lower() if url else None,
                     "task": task_key(r.data_source, text),
                     "endpoints": ";".join(ends) or None,
                     "payload_title": title.group(1).strip()[:60] if title else None})
    fp = pd.DataFrame(rows)
    both = mask_ips(pd.concat([fp["endpoints"], fp["submitted_host"]], keys=["e", "h"]))
    fp["endpoints"], fp["submitted_host"] = both["e"].to_numpy(), both["h"].to_numpy()
    return fp


def task_tests(fp: pd.DataFrame, n_perm: int = 1000) -> tuple[pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(5)
    by_gap, tests = [], []
    for site in SITES:
        a = fp[fp["data_source"] == site].copy()
        a["ts"] = pd.to_datetime(a["report_date_utc"], utc=True)
        a = a.sort_values(["ts", "report_id"]).reset_index(drop=True)
        a["gap"] = a["ts"].diff().dt.total_seconds()
        a["ep"] = (a["gap"].isna() | (a["gap"] > 1800)).cumsum()
        a["prev_task"] = a["task"].shift()
        p = a[a["task"].notna() & a["prev_task"].notna()].copy()
        p["switch"] = p["task"] != p["prev_task"]
        p["gap_bin"] = pd.cut(p["gap"], GAP_BINS, labels=GAP_LABELS)
        t = p.groupby("gap_bin", observed=True)["switch"].agg(pairs="size", share_task_changes="mean")
        by_gap.append(t.reset_index().assign(site=site))
        brk, pause = p[p["gap"] > 1800], p[(p["gap"] > 300) & (p["gap"] <= 1800)]
        tab = [[int(brk["switch"].sum()), int((~brk["switch"]).sum())],
               [int(pause["switch"].sum()), int((~pause["switch"]).sum())]]
        short = p[p["gap"] <= 60]
        seqs = [list(g) for _, g in a[a["task"].notna()].groupby("ep")["task"]]
        nsw = lambda s: sum(s[i] != s[i - 1] for i in range(1, len(s)))  # noqa: E731
        obs = sum(nsw(s) for s in seqs)
        floor = sum(len(set(s)) - 1 for s in seqs)
        null = np.array([sum(nsw(list(rng.permutation(s))) for s in seqs) for _ in range(n_perm)])
        tests.append({
            "site": site, "scans": len(a), "pages_found": int(a["page_found"].sum()),
            "scans_with_task": int(a["task"].notna().sum()), "distinct_tasks": int(a["task"].nunique()),
            "task_change_across_break": f"{tab[0][0]} of {sum(tab[0])}",
            "task_change_across_5_30min_pause": f"{tab[1][0]} of {sum(tab[1])}",
            "p_fisher_break_vs_pause": fisher_exact(tab)[1] if min(sum(tab[0]), sum(tab[1])) > 0 else np.nan,
            "task_changes_within_60s": f"{int(short['switch'].sum())} of {len(short)}",
            "switches_observed": obs, "switches_if_one_task_after_another": floor,
            "switches_if_random_order_mean": float(null.mean()),
            "mixing_index": (obs - floor) / (null.mean() - floor) if null.mean() > floor else np.nan,
            "p_shuffle_fewer_switches_than_random": float(np.mean(null <= obs)) if null.mean() > floor else np.nan,
        })
    return pd.concat(by_gap, ignore_index=True), pd.DataFrame(tests)


def endpoint_table(fp: pd.DataFrame) -> pd.DataFrame:
    a = fp.copy()
    a["ts"] = pd.to_datetime(a["report_date_utc"], utc=True)
    a = a.sort_values(["data_source", "ts"])
    a["ep"] = a.groupby("data_source")["ts"].transform(
        lambda t: (t.diff().dt.total_seconds().fillna(1e9) > 1800).cumsum())
    e = a[a["endpoints"].notna()].assign(endpoint=a["endpoints"].str.split(";")).explode("endpoint")
    if e.empty:
        return pd.DataFrame()
    out = e.groupby(["data_source", "endpoint"]).agg(
        scans=("ts", "size"), first_utc=("ts", "min"), last_utc=("ts", "max"),
        episodes_30m=("ep", lambda x: ",".join(map(str, sorted(set(x))))))
    out = out.reset_index()
    out["sender_address_label"] = out["endpoint"].str.extract(r"(client-[A-Z])")[0]
    return out.sort_values("first_utc")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fp = build_fingerprints(load_events())
    fp_path = paths.DATA_ART4 / "scan_fingerprints.csv"
    fp.to_csv(fp_path, index=False)
    print(f"wrote {fp_path} ({len(fp):,} rows, {int(fp['page_found'].sum()):,} pages found)")
    by_gap, tests = task_tests(fp)
    by_gap.to_csv(OUT / "fingerprint_task_switch_by_gap.csv", index=False)
    tests.to_csv(OUT / "fingerprint_tests.csv", index=False)
    endpoint_table(fp).to_csv(OUT / "fingerprint_endpoints.csv", index=False)
    lab = fp[fp["payload_title"].notna()].copy()
    lab["family"] = lab["payload_title"].str.extract(r"^([A-Z]\d)")[0]
    lab.groupby(["data_source", "family"]).agg(
        scans=("report_id", "size"), first_utc=("report_date_utc", "min"),
        last_utc=("report_date_utc", "max")).reset_index().to_csv(OUT / "fingerprint_labels.csv", index=False)
    print(tests.to_string())


if __name__ == "__main__":
    main()

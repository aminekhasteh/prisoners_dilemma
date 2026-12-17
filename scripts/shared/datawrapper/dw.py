"""Datawrapper tables for the articles, kept in the repo and published through Datawrapper's API (v3).

Substack turns a Datawrapper link pasted on its own line into a live embed, so every article table is a Datawrapper
table. A table is two committed files, data/<article>/tables/<name>.csv (the cells) and <name>.json (the spec):
    {"title": "...", "type": "tables", "data": "<name>.csv",
     "metadata": {"describe": {...}, "annotate": {...}, "visualize": {...}}}
metadata goes to Datawrapper as it is, so anything its editor can set can be kept here. Datawrapper documents describe
and annotate but not the table options under visualize. Its advice is to set an option in the editor and read the
chart back, which is what `pull` does.

    python dw.py check   SPEC    validate the spec against its CSV and show what publish would do (no network)
    python dw.py steps   SPEC    the same table as steps to click through in the Datawrapper editor (no network)
    python dw.py publish SPEC    create the table once, then send data and settings, publish, read back and report
    python dw.py pull    SPEC    print what Datawrapper stores for the table (title, type, metadata)

publish writes the chart id and link to datawrapper_charts.json next to the spec, so later runs update the same table
and a link already pasted into a post keeps working. --png FILE also saves Datawrapper's own PNG of the table.

The token (Datawrapper account, Settings, API tokens, scopes chart read + write) is read from the environment variable
DATAWRAPPER_API_TOKEN, or from the keys file the elicitation scripts use (~/.config/pd-llm/keys.env). It is never
printed. With neither set, requests go out without a token, which only works where a proxy adds it.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

API = os.environ.get("DATAWRAPPER_API_URL", "https://api.datawrapper.de/v3").rstrip("/")
REGISTRY = "datawrapper_charts.json"
SHARE = "https://www.datawrapper.de/_/{id}/"  # the link Substack embeds
SPEC_KEYS = {"title", "type", "data", "metadata", "theme", "language"}
HINTS = {
    401: "Datawrapper did not accept the token. Set DATAWRAPPER_API_TOKEN (or add it to the keys file).",
    403: "Refused. The token needs the scopes chart read + write, and in a cloud session api.datawrapper.de must be an allowed host.",
    404: "Not found in this Datawrapper account. If the table was deleted there, run publish with --new.",
    429: "Rate limit or monthly API quota reached. Try again later.",
}


def token() -> str | None:
    tok = os.environ.get("DATAWRAPPER_API_TOKEN", "").strip()
    if tok:
        return tok
    paths.add_to_path(paths.SCRIPTS_SHARED / "elicitation")
    from providers import KEYS_FILE, load_key
    if KEYS_FILE.exists() and "DATAWRAPPER_API_TOKEN" in {ln.partition("=")[0].strip() for ln in KEYS_FILE.read_text().splitlines()}:
        return load_key("DATAWRAPPER_API_TOKEN")  # also refuses a keys file that others can read
    return None


def call(method: str, path: str, tok: str | None, body=None, ctype: str = "application/json", query: dict | None = None,
         raw: bool = False):
    """One API request. JSON in and out unless body is bytes (sent as ctype) or raw is set (bytes returned)."""
    url = API + path + ("?" + urllib.parse.urlencode(query) if query else "")
    headers = {"Accept": "*/*"}
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    data = None
    if body is not None:
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        headers["Content-Type"] = ctype
    for wait in (2, 6, None):  # two retries when Datawrapper is busy
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                payload = resp.read()
            return payload if raw else (json.loads(payload) if payload.strip() else None)
        except urllib.error.HTTPError as err:
            if err.code in (429, 502, 503, 504) and wait:
                time.sleep(wait)
                continue
            detail = err.read().decode("utf-8", "replace").strip().replace("\n", " ")[:300]
            raise SystemExit(f"{method} {path}: HTTP {err.code} {detail}\n{HINTS.get(err.code, '')}".rstrip())
        except urllib.error.URLError as err:
            raise SystemExit(f"{method} {path}: could not reach {API} ({err.reason})")


def load(spec_file: str):
    """Read a spec and its CSV. Returns (spec path, spec, csv path, csv text, header, rows); stops on any problem."""
    spec_path = Path(spec_file).resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    problems = [f"unknown key {k!r}" for k in spec if k not in SPEC_KEYS]
    if not str(spec.get("title", "")).strip():
        problems.append("title is empty")
    spec.setdefault("type", "tables")
    meta = spec.setdefault("metadata", {})
    if not isinstance(meta, dict) or not all(isinstance(v, dict) for v in meta.values()):
        problems.append("metadata must be an object of objects (describe, annotate, visualize)")
        meta = {}
    csv_path = spec_path.parent / spec.get("data", spec_path.stem + ".csv")
    if not csv_path.exists():
        raise SystemExit(f"{spec_path.name}: data file {csv_path} not found")
    text = csv_path.read_text(encoding="utf-8")
    table = [r for r in csv.reader(io.StringIO(text)) if r]
    header, rows = (table[0], table[1:]) if table else ([], [])
    if not rows:
        problems.append(f"{csv_path.name} has no data rows")
    if len(set(header)) != len(header) or not all(h.strip() for h in header):
        problems.append(f"{csv_path.name}: column names must be unique and not empty")
    problems += [f"{csv_path.name} row {i}: {len(r)} cells, header has {len(header)}"
                 for i, r in enumerate(rows, 2) if len(r) != len(header)]
    vis = meta.get("visualize", {})
    problems += [f"visualize.columns names {c!r}, which is not a column of {csv_path.name}"
                 for c in vis.get("columns", {}) if c not in header]
    if vis.get("sortBy") and vis["sortBy"] not in header:
        problems.append(f"visualize.sortBy names {vis['sortBy']!r}, which is not a column of {csv_path.name}")
    if problems:
        raise SystemExit(f"{spec_path.name}:\n  " + "\n  ".join(problems))
    return spec_path, spec, csv_path, text, header, rows


def registry(spec_path: Path, entry: dict | None = None) -> dict:
    """The published tables of a folder, {spec name: {id, share_url, ...}}. With entry, save it for this spec first."""
    path = spec_path.parent / REGISTRY
    reg = json.loads(path.read_text()) if path.exists() else {}
    if entry is not None:
        reg[spec_path.stem] = entry
        path.write_text(json.dumps(reg, indent=2, sort_keys=True) + "\n")
    return reg


def rel(path: Path) -> str:
    try:
        return str(path.relative_to(paths.REPO_ROOT))
    except ValueError:
        return str(path)


def not_stored(sent: dict, stored, where: str = "metadata") -> list[str]:
    """Every value of sent that the chart read back from Datawrapper does not hold."""
    out = []
    for key, value in sent.items():
        here = f"{where}.{key}"
        if not isinstance(stored, dict) or key not in stored:
            out.append(f"{here}: not stored")
        elif isinstance(value, dict):
            out += not_stored(value, stored[key], here)
        elif stored[key] != value:
            out.append(f"{here}: sent {value!r}, Datawrapper has {stored[key]!r}")
    return out


def cmd_check(args) -> None:
    spec_path, spec, csv_path, _, header, rows = load(args.spec)
    entry = registry(spec_path).get(spec_path.stem)
    print(f"{rel(spec_path)}: ok")
    print(f"  title  {spec['title']}")
    print(f"  type   {spec['type']}")
    print(f"  data   {rel(csv_path)} ({len(rows)} rows x {len(header)} columns: {', '.join(header)})")
    if entry:
        print(f"  table  {entry['id']}, {entry['share_url']} (publish updates it, the link stays the same)")
        first = f"GET /charts/{entry['id']}"
    else:
        print("  table  not published yet (publish creates it and saves its id)")
        first = "POST /charts"
    print(f"  calls  {first}, PUT /charts/<id>/data, PATCH /charts/<id>, POST /charts/<id>/publish, GET /charts/<id>")
    print(f"  token  {'found' if token() else 'not set here'}")


def cmd_steps(args) -> None:
    spec_path, spec, csv_path, _, header, rows = load(args.spec)
    meta = spec["metadata"]
    vis = dict(meta.get("visualize", {}))
    refine = []
    if vis.pop("sortTable", False):
        direction = {"desc": "descending", "asc": "ascending"}.get(vis.pop("sortDirection", ""), "ascending")
        refine.append(f'Sort table: on, by "{vis.pop("sortBy", header[0])}", {direction}')
    for col, opts in vis.pop("columns", {}).items():
        opts = json.loads(json.dumps(opts))  # a copy that can be emptied
        if opts.get("style", {}).pop("bold", False):
            refine.append(f'Column "{col}": bold')
        if "format" in opts:
            refine.append(f'Column "{col}": number format custom, {opts.pop("format")}')
        if opts.pop("showAsBar", False):
            refine.append(f'Column "{col}": Show as bar chart, on')
        if not opts.get("style", True):
            del opts["style"]
        refine += [f'Column "{col}": {k} = {json.dumps(v)}' for k, v in opts.items()]
    refine += [f"{k} = {json.dumps(v)}" for k, v in vis.items()]
    describe, annotate = meta.get("describe", {}), meta.get("annotate", {})
    words = [("Title", spec["title"]), ("Description", describe.get("intro")), ("Notes", annotate.get("notes")),
             ("Data source", describe.get("source-name")), ("Link to data source", describe.get("source-url")),
             ("Byline", describe.get("byline")), ("Alternative description for screen readers", describe.get("aria-description"))]
    print(f"{spec['title']}\nBy hand in the Datawrapper editor (app.datawrapper.de, signed in). Labels as of December 2026.\n")
    print(f'1. Create new, Table. In "Upload Data" choose XLS/CSV upload and pick\n   {rel(csv_path)}  ({len(rows)} rows: {", ".join(header)})')
    print('2. "Check & Describe": nothing to change. Go on to "Visualize".')
    print("3. Refine tab" + "".join(f"\n   - {line}" for line in refine))
    print("4. Annotate tab" + "".join(f"\n   - {label}: {value}" for label, value in words if value))
    print('5. "Publish & Embed": press Publish, copy the share link (https://www.datawrapper.de/_/<id>/) and paste it\n'
          "   on its own line in the Substack draft.")


def cmd_publish(args) -> None:
    spec_path, spec, _, text, _, _ = load(args.spec)
    tok = token()
    if not tok:
        print("no DATAWRAPPER_API_TOKEN here, sending without one (works only where a proxy adds it)")
    props = {k: spec[k] for k in ("title", "type", "theme", "language") if k in spec}
    entry = registry(spec_path).get(spec_path.stem)
    if entry and not args.new:
        chart_id = entry["id"]
        call("GET", f"/charts/{chart_id}", tok)  # stops here if this account has no such table
        print(f"updating table {chart_id}")
    else:
        chart_id = call("POST", "/charts", tok, props)["id"]
        entry = {"id": chart_id, "share_url": SHARE.format(id=chart_id)}
        registry(spec_path, entry)  # saved before anything else, so a failed run never leads to a second table
        print(f"created table {chart_id}")
    call("PUT", f"/charts/{chart_id}/data", tok, text.encode("utf-8"), "text/csv")
    call("PATCH", f"/charts/{chart_id}", tok, {**props, "metadata": spec["metadata"]})
    call("POST", f"/charts/{chart_id}/publish", tok)
    stored = call("GET", f"/charts/{chart_id}", tok)
    entry.update(public_url=stored.get("publicUrl"), version=stored.get("publicVersion"), published_at=stored.get("publishedAt"))
    registry(spec_path, entry)
    print(f"published version {entry['version']}: {entry['public_url']}")
    missing = not_stored(spec["metadata"], stored.get("metadata"))
    if stored.get("title") != spec["title"]:
        missing.insert(0, f"title: sent {spec['title']!r}, Datawrapper has {stored.get('title')!r}")
    if args.png:
        png = call("GET", f"/charts/{chart_id}/export/png", tok, raw=True,
                   query={"unit": "px", "mode": "rgb", "width": args.width, "height": "auto", "plain": "false", "zoom": 2,
                          "borderWidth": 20})  # height auto, or the PNG is cut at the stored embed height
        Path(args.png).write_bytes(png)
        print(f"saved {args.png} ({len(png):,} bytes), look at it to check the settings took")
    print(f"\nPaste this link on its own line in the Substack draft:\n{entry['share_url']}")
    if missing:
        raise SystemExit("\nDatawrapper did not keep these settings as sent, check the table:\n  " + "\n  ".join(missing))


def cmd_pull(args) -> None:
    if Path(args.spec).exists():
        spec_path = Path(args.spec).resolve()
        entry = registry(spec_path).get(spec_path.stem)
        if not entry:
            raise SystemExit(f"{spec_path.name} has no published table in {REGISTRY}; pass a chart id instead")
        chart_id = entry["id"]
    else:
        chart_id = args.spec
    chart = call("GET", f"/charts/{chart_id}", token())
    print(json.dumps({k: chart.get(k) for k in ("title", "type", "theme", "language", "metadata")}, indent=2, ensure_ascii=False))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn, text in (("check", cmd_check, "validate a spec against its CSV (no network)"),
                           ("steps", cmd_steps, "print the table as steps for the Datawrapper editor (no network)"),
                           ("publish", cmd_publish, "create or update the table in Datawrapper and publish it"),
                           ("pull", cmd_pull, "print what Datawrapper stores for a published table")):
        p = sub.add_parser(name, help=text)
        p.add_argument("spec", help="path to <name>.json" + (" or a chart id" if name == "pull" else ""))
        p.set_defaults(fn=fn)
        if name == "publish":
            p.add_argument("--png", metavar="FILE", help="also save Datawrapper's PNG of the published table")
            p.add_argument("--width", type=int, default=600, help="PNG width in px before the 2x zoom (default 600)")
            p.add_argument("--new", action="store_true", help="make a new table even if one is recorded (its link changes)")
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()

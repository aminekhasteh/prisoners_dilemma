# Article 4 — Real-World AI Agent Logs (`Cooperate`, `Friction`, and `Defect`)

Foundation and exploratory data setup for translating real-world autonomous agent web-scanner logs from Transluce's `urlquery.net` release (`urlquery-agent-activity-2026-09-23.zip`, package `urlquery-agent-activity-2026-09-22-v5`) into episode-level **Cooperate (`C`) / Friction (`F`) / Defect (`D`)** behavioral sequences.

## Verified Dataset Facts (`results/article4_agent_logs/dataset_profile.md`)

- **Source URL:** `https://transluce.org/data/urlquery-agent-activity-2026-09-23.zip` (`4.359 MB` zip, `39.610 MB` extracted, 16 files, stored in gitignored `data/external/transluce_agent_activity/`).
- **What is inside:** A curated metadata index (**38,160** distinct `urlquery.net` report UUIDs across `reports.csv` + `additional-cited-reports.csv` = `all-reports.csv`, with **37,649** included rows mapped to 40 `data_source` labels in `report-sources.csv`, plus `79` background and `432` review-required rows).
- **What is NOT inside:** No `session_id`, `agent_id`, `model + effort`, submitter IP/ASN, raw target URLs, query parameters, HTTP status codes, response bodies, screenshots, or submitted code. Raw payloads live out at each `https://urlquery.net/report/<uuid>` link.
- **Key behavioral metadata already present:**
  - `broad_class`: `source_request` (`26,661` included), `indirection` (`4,521` suggestive + `3` significant), `custom_program` (`6,464` significant).
  - `AIHW` (Australia): **4,844** reports (`2,988` `source_request`, `1,483` `indirection`, `373` `custom_program` — `59` / `24` / `12` candidate episodes at `15m` / `30m` / `60m` idle gaps).
  - `NSW BOCSAR` (Australia): **2** reports (`2` `custom_program`, `significant`).

## Scripts

- `fetch_and_inspect.py` — Downloads the Transluce `.zip` into gitignored `data/external/transluce_agent_activity/`, safely unpacks it, profiles every tabular/JSON file, audits ID/metadata columns and idle-gap episode counts, and writes `results/article4_agent_logs/dataset_profile.{md,json}`.
- `export_manual_samples.py` — Joins `all-reports.csv`, `report-sources.csv`, and `selection-provenance.csv` and writes four compact manual-review CSVs (`587.6 KB` total) into `data/article4_agent_logs/manual_review/` with blank `manual_label_C_F_D`, `episode_id_guess`, and `manual_notes` columns:
  - `australia_gov_all.csv` (`1,000` rows — both `NSW BOCSAR` rows plus a chronological evenly spaced slice of `AIHW`: `477` `indirection`, `398` `source_request`, and `123` `custom_program` rows).
  - `gov_and_edu_highlights.csv` (`237` rows across `UNM digital library`, `Maryland school report cards`, `SEC county data`, `USAspending`, `DataUSA`, `Iowa thyroid statistics`, `Iowa public health / CDC`, `US Census API`, `Massachusetts housing / MHP`, `BC Cancer`, `Boomlify`, `Quidax`, `Thai ONCB`, `Trading Economics / metals`).
  - `stratified_sample_200.csv` (`200` stratified random rows, seed `42`).
  - `identifier_and_tag_audit.csv` (`41` rows summarizing every `data_source` bucket + `UNASSIGNED` and `15m` / `30m` / `60m` idle-gap episode counts).

```bash
# Run remotely on boo-smol (do not run heavy analysis locally without Amin's go-ahead)
.venv/bin/python scripts/article4_agent_logs/fetch_and_inspect.py
.venv/bin/python scripts/article4_agent_logs/export_manual_samples.py
```

## Planned Phases

1. **Phase 1 (Current — Foundation):** Branch scaffold, raw archive profile, v0.1 [`coding_rubric.md`](../../data/article4_agent_logs/coding_rubric.md), and manual-review CSV pack.
2. **Phase 2 (Calibration & Coder):** Incorporate Amin's manual labels from `manual_review/`, finalize v1.0 rubric (including optional targeted spot-inspection of `urlquery.net/report/<uuid>` pages for `F` / HTTP-block verification), and write episode + action sequence coder.
3. **Phase 3 (Analysis):** Compute episode-level escalation metrics (`start_class`, `transition matrix` across `source_request -> indirection -> custom_program` and `C -> F -> D`, lock-in vs. de-escalation rates, idle-gap sensitivity across `15m`/`30m`/`60m`).
4. **Phase 4 (Figures & Draft):** Paired `theme_bw` plots in `scripts/article4_agent_logs/figures/` -> `plots/article4_agent_logs/` and an outline-only Substack draft matching Amin's voice rules.

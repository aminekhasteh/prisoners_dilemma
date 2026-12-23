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
  - `stratified_sample_200.csv` (`200` rows, stratified random sample, seed `42`).
  - `identifier_and_tag_audit.csv` (`41` rows summarizing every `data_source` bucket + `UNASSIGNED` and `15m` / `30m` / `60m` idle-gap episode counts).
- `segment_episodes.py` — Filters to the `37,649` included reports (`source_request -> C`, `indirection -> D1`, `custom_program -> D2`), computes gap distributions (`results/article4_agent_logs/gap_distribution.csv`), saves row-level assignments to gitignored `data/external/transluce_agent_activity/derived/events_with_episodes.csv`, and exports episode tables `results/article4_agent_logs/episodes_{15,30,60}m.csv` (`1,280` / `884` / `666` episodes total; `59` / `24` / `12` `AIHW`).
- `analyze_escalation.py` — Computes 3×3 within-episode Markov transition matrices with episode-level cluster bootstrap 95% CIs (`transition_matrices.csv`), per-source escalation metrics (`source_escalation_metrics.csv`), `F_burst` timing proxy tests (`friction_burst_proxy.csv`), `15m`/`30m`/`60m` + `significant` sensitivity tables (`sensitivity_by_gap.csv`), and `results/article4_agent_logs/phase2_escalation_summary.md`.

```bash
# Run remotely on boo-smol (do not run heavy analysis locally without Amin's go-ahead)
.venv/bin/python scripts/article4_agent_logs/fetch_and_inspect.py
.venv/bin/python scripts/article4_agent_logs/export_manual_samples.py
.venv/bin/python scripts/article4_agent_logs/segment_episodes.py
.venv/bin/python scripts/article4_agent_logs/analyze_escalation.py
```

## Status & Phases

1. **Phase 1 (Done — Foundation, PR #56):** Branch scaffold, raw archive profile, [`coding_rubric.md`](../../data/article4_agent_logs/coding_rubric.md) (locked v1.0), and manual-review CSV pack.
2. **Phase 2 (Done — Segmentation & Analysis, PR #56):** Ran `segment_episodes.py` and `analyze_escalation.py` on `boo-smol`; verified outputs in [`results/article4_agent_logs/phase2_escalation_summary.md`](../../results/article4_agent_logs/phase2_escalation_summary.md) (`528K` total). Notable finding: `C -> D` steps follow **longer** pauses (`AIHW` median `47.0s` vs `4.0s` for `C -> C`, `ALL` `25.0s` vs `7.0s`, `p < 0.001`), reflecting pause-to-engineer-a-workaround rather than spam bursts.
3. **Phase 3 (Next — Figures):** Paired `theme_bw` plots in `scripts/article4_agent_logs/figures/` -> `plots/article4_agent_logs/` (5 planned figures rendered on `boo-smol`).
4. **Phase 4 (Planned — Outline Draft):** Editable outline-only Substack draft matching Amin's voice rules (no mid-sentence colons, ascending references, lead with findings).

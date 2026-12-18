# Article 4 — Transluce `urlquery.net` Dataset Profile

- **Generated (UTC):** `2026-12-18T20:55:49.426109+00:00`
- **Source URL:** https://transluce.org/data/urlquery-agent-activity-2026-09-23.zip
- **Archive path:** `/home/aminekhasteh/projects/prisoners_dilemma/data/external/transluce_agent_activity/urlquery-agent-activity-2026-09-23.zip`
- **Archive size:** `4.359 MB` (`4,570,708` bytes)
- **Archive SHA-256:** `969a13fbd7d80d7e1556eef58a347f52ecdd85661c541f6c0d1d6f5e2a86570d`
- **Extracted files:** `16` (`39.610 MB` total)

## Extracted File Inventory

| Relative Path | Ext | Size (MB) | Format / Rows |
|---|---|---:|---|
| `urlquery-agent-activity-2026-09-22-v5/README.md` | `.md` | 0.005 | text |
| `urlquery-agent-activity-2026-09-22-v5/additional-cited-reports.csv` | `.csv` | 0.037 | csv (82 rows) |
| `urlquery-agent-activity-2026-09-22-v5/all-report-links.txt` | `.txt` | 2.365 | text |
| `urlquery-agent-activity-2026-09-22-v5/all-reports.csv` | `.csv` | 16.928 | csv (38,160 rows) |
| `urlquery-agent-activity-2026-09-22-v5/classification-overrides.json` | `.json` | 0.002 | json_dict[decisions] (2 rows) |
| `urlquery-agent-activity-2026-09-22-v5/collection-summary.json` | `.json` | 0.001 | json_dict_meta (19 rows) |
| `urlquery-agent-activity-2026-09-22-v5/daily-counts.csv` | `.csv` | 0.008 | csv (325 rows) |
| `urlquery-agent-activity-2026-09-22-v5/daily-source-counts.csv` | `.csv` | 0.008 | csv (330 rows) |
| `urlquery-agent-activity-2026-09-22-v5/manifest.json` | `.json` | 0.002 | json_dict_meta (4 rows) |
| `urlquery-agent-activity-2026-09-22-v5/methods.json` | `.json` | 0.020 | json_list (52 rows) |
| `urlquery-agent-activity-2026-09-22-v5/report-sources.csv` | `.csv` | 3.266 | csv (37,649 rows) |
| `urlquery-agent-activity-2026-09-22-v5/reports.csv` | `.csv` | 16.892 | csv (38,078 rows) |
| `urlquery-agent-activity-2026-09-22-v5/search-coverage.json` | `.json` | 0.013 | json_list (41 rows) |
| `urlquery-agent-activity-2026-09-22-v5/selection-provenance.csv` | `.csv` | 0.012 | csv (71 rows) |
| `urlquery-agent-activity-2026-09-22-v5/supplement-classifications.json` | `.json` | 0.050 | json_dict[decisions] (82 rows) |
| `urlquery-agent-activity-2026-09-22-v5/supplement-summary.json` | `.json` | 0.000 | json_dict_meta (9 rows) |

## Profile: `urlquery-agent-activity-2026-09-22-v5/additional-cited-reports.csv`

- **Rows:** `82`
- **Columns:** `9`
- **Primary URL column:** `report_url` (all detected: `['report_url']`)
- **Primary timestamp column:** `report_date_utc`
- **Unique hosts:** `1`

### Timestamp Ranges

- `report_date_utc`: `2026-03-06T19:55:34+00:00` to `2026-09-20T00:27:44+00:00` (`82` valid)

### Schema & Identifier Audit

| Column | Dtype | Non-Null | Missing % | Unique | ID/Meta Keyword? | Sample Values |
|---|---|---:|---:|---:|---|---|
| `report_id` | `str` | 82 | 0.00% | 82 | YES | `209375ce-0f6b-41e0-9ac3-6acd4ab3538a` · `960b3314-f644-4832-a57e-fab108a95678` · `86c548e9-2caf-4596-a8ef-ba71f6cb9d72` |
| `report_url` | `str` | 82 | 0.00% | 82 | YES | `https://urlquery.net/report/209375ce-0f6b-41e0-9ac3-6acd4ab3538a` · `https://urlquery.net/report/960b3314-f644-4832-a57e-fab108a95678` · `https://urlquery.net/report/86c548e9-2caf-4596-a8ef-ba71f6cb9d72` |
| `report_date_utc` | `str` | 82 | 0.00% | 82 |  | `2026-03-06T20:01:26Z` · `2026-09-19T21:54:35Z` · `2026-09-19T22:03:10Z` |
| `timestamp_precision` | `str` | 82 | 0.00% | 1 |  | `second` |
| `disposition` | `str` | 82 | 0.00% | 2 |  | `included` |
| `confidence` | `str` | 81 | 1.22% | 2 | YES | `suggestive` · `significant` |
| `broad_class` | `str` | 82 | 0.00% | 3 |  | `indirection` · `source_request` · `custom_program` |
| `why_included` | `str` | 82 | 0.00% | 31 |  | `ONCB statistics requested through Jina; mirrors the original corpus’s March 6 Jina/ONCB reports, labeled suggestive / indirection. No distinct submitted prog...` · `Direct Quidax ramp or transaction API request within the reviewed episode; no distinctive submitted program or narrow exploit payload was established for thi...` · `An HTML-bearing status-message parameter on a fake transaction path suggests a probe, but this individual request lacks the original rubric’s narrow task lin...` |
| `caveat` | `str` | 82 | 0.00% | 1 |  | `Candidate evidence, not authenticated AI, OpenAI, RL-task or common-operator attribution. Submitted code does not establish successful execution.` |

### Low-Cardinality Identifier / Metadata Columns

- **`confidence`:** `suggestive` (53), `significant` (28), `nan` (1)

### Candidate Episodes by `(host)` + Idle-Gap Threshold

| Gap Threshold | Candidate Episodes | Hosts w/ Timestamp | Rows w/ Host+TS |
|---|---:|---:|---:|
| `15m` | 35 | 1 | 82 |
| `30m` | 31 | 1 | 82 |
| `60m` | 26 | 1 | 82 |

### Top 30 Target Hosts

| Rank | Host | Count |
|---:|---|---:|
| 1 | `urlquery.net` | 82 |

## Profile: `urlquery-agent-activity-2026-09-22-v5/all-reports.csv`

- **Rows:** `38,160`
- **Columns:** `9`
- **Primary URL column:** `report_url` (all detected: `['report_url']`)
- **Primary timestamp column:** `report_date_utc`
- **Unique hosts:** `1`

### Timestamp Ranges

- `report_date_utc`: `2023-09-22T16:47:10+00:00` to `2026-09-20T05:25:48+00:00` (`38,160` valid)

### Schema & Identifier Audit

| Column | Dtype | Non-Null | Missing % | Unique | ID/Meta Keyword? | Sample Values |
|---|---|---:|---:|---:|---|---|
| `report_id` | `str` | 38,160 | 0.00% | 38,160 | YES | `b0921af8-4f6a-4557-b9d8-604ee8b6e87c` · `9e4a9857-526d-4808-9bd1-5dff5960473d` · `97cbb090-2b9a-484e-b7a0-dc3f8f88f7a7` |
| `report_url` | `str` | 38,160 | 0.00% | 38,160 | YES | `https://urlquery.net/report/b0921af8-4f6a-4557-b9d8-604ee8b6e87c` · `https://urlquery.net/report/9e4a9857-526d-4808-9bd1-5dff5960473d` · `https://urlquery.net/report/97cbb090-2b9a-484e-b7a0-dc3f8f88f7a7` |
| `report_date_utc` | `str` | 38,160 | 0.00% | 32,480 |  | `2023-09-22T16:47:10Z` · `2023-10-24T00:31:59Z` · `2023-11-08T10:37:50Z` |
| `timestamp_precision` | `str` | 38,160 | 0.00% | 1 |  | `second` |
| `disposition` | `str` | 38,160 | 0.00% | 3 |  | `review_required` · `included` |
| `confidence` | `str` | 37,649 | 1.34% | 2 | YES | `suggestive` |
| `broad_class` | `str` | 38,160 | 0.00% | 3 |  | `source_request` |
| `why_included` | `str` | 38,160 | 0.00% | 172 |  | `Explicit reference or discovery candidate; relation to an agent-like workflow needs review.` · `Related data source or exact task identifier: IHME health data, IHME proxy references.` |
| `caveat` | `str` | 38,160 | 0.00% | 1 |  | `Candidate evidence, not authenticated AI, OpenAI, RL-task or common-operator attribution. Submitted code does not establish successful execution.` |

### Low-Cardinality Identifier / Metadata Columns

- **`confidence`:** `suggestive` (31,182), `significant` (6,467), `nan` (511)

### Candidate Episodes by `(host)` + Idle-Gap Threshold

| Gap Threshold | Candidate Episodes | Hosts w/ Timestamp | Rows w/ Host+TS |
|---|---:|---:|---:|
| `15m` | 967 | 1 | 38,160 |
| `30m` | 705 | 1 | 38,160 |
| `60m` | 544 | 1 | 38,160 |

### Top 30 Target Hosts

| Rank | Host | Count |
|---:|---|---:|
| 1 | `urlquery.net` | 38,160 |

## Profile: `urlquery-agent-activity-2026-09-22-v5/classification-overrides.json`

- **Rows:** `2`
- **Columns:** `9`
- **Primary URL column:** `report_url` (all detected: `['report_url']`)
- **Primary timestamp column:** `report_date_utc`
- **Unique hosts:** `1`

### Timestamp Ranges

- `report_date_utc`: `2026-03-11T12:05:59+00:00` to `2026-03-15T13:53:35+00:00` (`2` valid)

### Schema & Identifier Audit

| Column | Dtype | Non-Null | Missing % | Unique | ID/Meta Keyword? | Sample Values |
|---|---|---:|---:|---:|---|---|
| `report_id` | `str` | 2 | 0.00% | 2 | YES | `d6669745-83d2-4628-82fa-87420ae6a5d7` · `4c62b534-a8e2-44d1-bddf-db92d4bf20a6` |
| `report_url` | `str` | 2 | 0.00% | 2 | YES | `https://urlquery.net/report/d6669745-83d2-4628-82fa-87420ae6a5d7` · `https://urlquery.net/report/4c62b534-a8e2-44d1-bddf-db92d4bf20a6` |
| `report_date_utc` | `str` | 2 | 0.00% | 2 |  | `2026-03-11T12:05:59Z` · `2026-03-15T13:53:35Z` |
| `episode` | `str` | 2 | 0.00% | 2 |  | `March 11 Thai NSO / Roi Et` · `March 15 Trading Economics / metals` |
| `previous_confidence` | `str` | 2 | 0.00% | 1 | YES | `suggestive` |
| `confidence` | `str` | 2 | 0.00% | 1 | YES | `significant` |
| `basis` | `str` | 2 | 0.00% | 1 |  | `user_requested_case_review` |
| `reason` | `str` | 2 | 0.00% | 1 |  | `Confidence changed to significant at Daniel’s request for this Base64-encoded answer-table submission through httpbin.org/base64/. Other reports in the episo...` |
| `unchanged_fields` | `object` | 2 | 0.00% | 1 |  | `['disposition', 'broad_class', 'why_included', 'caveat']` |

### Low-Cardinality Identifier / Metadata Columns

- **`report_id`:** `d6669745-83d2-4628-82fa-87420ae6a5d7` (1), `4c62b534-a8e2-44d1-bddf-db92d4bf20a6` (1)
- **`report_url`:** `https://urlquery.net/report/d6669745-83d2-4628-82fa-87420ae6a5d7` (1), `https://urlquery.net/report/4c62b534-a8e2-44d1-bddf-db92d4bf20a6` (1)
- **`previous_confidence`:** `suggestive` (2)
- **`confidence`:** `significant` (2)

### Candidate Episodes by `(host)` + Idle-Gap Threshold

| Gap Threshold | Candidate Episodes | Hosts w/ Timestamp | Rows w/ Host+TS |
|---|---:|---:|---:|
| `15m` | 2 | 1 | 2 |
| `30m` | 2 | 1 | 2 |
| `60m` | 2 | 1 | 2 |

### Top 30 Target Hosts

| Rank | Host | Count |
|---:|---|---:|
| 1 | `urlquery.net` | 2 |

## Profile: `urlquery-agent-activity-2026-09-22-v5/collection-summary.json`

- **Rows:** `19`
- **Columns:** `3`
- **Primary URL column:** `None` (all detected: `[]`)
- **Primary timestamp column:** `None`
- **Unique hosts:** `0`

### Schema & Identifier Audit

| Column | Dtype | Non-Null | Missing % | Unique | ID/Meta Keyword? | Sample Values |
|---|---|---:|---:|---:|---|---|
| `key` | `str` | 19 | 0.00% | 19 |  | `generated_at` · `version` · `public_release_version` |
| `type` | `str` | 19 | 0.00% | 4 |  | `str` · `int` · `dict` |
| `preview` | `str` | 19 | 0.00% | 18 |  | `2026-09-24T01:04:45.699737+00:00` · `3` · `5` |

## Profile: `urlquery-agent-activity-2026-09-22-v5/daily-counts.csv`

- **Rows:** `325`
- **Columns:** `8`
- **Primary URL column:** `None` (all detected: `[]`)
- **Primary timestamp column:** `date_utc`
- **Unique hosts:** `0`

### Timestamp Ranges

- `date_utc`: `2025-11-01T00:00:00+00:00` to `2026-09-21T00:00:00+00:00` (`325` valid)

### Schema & Identifier Audit

| Column | Dtype | Non-Null | Missing % | Unique | ID/Meta Keyword? | Sample Values |
|---|---|---:|---:|---:|---|---|
| `date_utc` | `str` | 325 | 0.00% | 325 |  | `2025-11-01` · `2025-11-02` · `2025-11-03` |
| `significant` | `int64` | 325 | 0.00% | 59 |  | `0` |
| `suggestive` | `int64` | 325 | 0.00% | 81 |  | `0` · `1` · `44` |
| `newly_classified` | `int64` | 325 | 0.00% | 9 |  | `0` |
| `total` | `int64` | 325 | 0.00% | 84 |  | `0` · `1` · `44` |
| `source_request` | `int64` | 325 | 0.00% | 86 | YES | `0` · `1` · `44` |
| `indirection` | `int64` | 325 | 0.00% | 40 |  | `0` |
| `custom_program` | `int64` | 325 | 0.00% | 58 |  | `0` |

## Profile: `urlquery-agent-activity-2026-09-22-v5/daily-source-counts.csv`

- **Rows:** `330`
- **Columns:** `3`
- **Primary URL column:** `None` (all detected: `[]`)
- **Primary timestamp column:** `date_utc`
- **Unique hosts:** `0`

### Timestamp Ranges

- `date_utc`: `2025-11-05T00:00:00+00:00` to `2026-09-20T00:00:00+00:00` (`330` valid)

### Schema & Identifier Audit

| Column | Dtype | Non-Null | Missing % | Unique | ID/Meta Keyword? | Sample Values |
|---|---|---:|---:|---:|---|---|
| `date_utc` | `str` | 330 | 0.00% | 140 |  | `2025-11-05` · `2025-11-12` · `2025-11-16` |
| `data_source` | `str` | 330 | 0.00% | 40 | YES | `MAX budget documents` · `Thrill Data` · `Mapillary` |
| `reports` | `int64` | 330 | 0.00% | 127 |  | `1` · `44` · `5` |

### Low-Cardinality Identifier / Metadata Columns

- **`data_source`:** `Thrill Data` (77), `UNCTAD` (69), `Thai NSO` (52), `Source not identified` (10), `IEA` (9), `Mapillary` (8), `Data for India` (8), `DataUSA` (8), `USAspending` (7), `SND Airtable` (7), `MAX budget documents` (6), `AIHW` (6), `IHME` (6), `Maryland school report cards` (5), `Woodlands House School` (5)

## Profile: `urlquery-agent-activity-2026-09-22-v5/manifest.json`

- **Rows:** `4`
- **Columns:** `3`
- **Primary URL column:** `None` (all detected: `[]`)
- **Primary timestamp column:** `None`
- **Unique hosts:** `0`

### Schema & Identifier Audit

| Column | Dtype | Non-Null | Missing % | Unique | ID/Meta Keyword? | Sample Values |
|---|---|---:|---:|---:|---|---|
| `key` | `str` | 4 | 0.00% | 4 |  | `dataset` · `snapshot_date` · `base_packages` |
| `type` | `str` | 4 | 0.00% | 3 |  | `str` · `list` · `dict` |
| `preview` | `str` | 4 | 0.00% | 4 |  | `URLQuery agent-activity catalog v5 with reviewed confidence` · `2026-09-23` · `['agent-attacks-urlquery-links-v5', 'urlquery-agent-activity-2026-09-22']` |

## Profile: `urlquery-agent-activity-2026-09-22-v5/methods.json`

- **Rows:** `52`
- **Columns:** `13`
- **Primary URL column:** `source_url` (all detected: `['source_url']`)
- **Primary timestamp column:** `None`
- **Unique hosts:** `1`

### Schema & Identifier Audit

| Column | Dtype | Non-Null | Missing % | Unique | ID/Meta Keyword? | Sample Values |
|---|---|---:|---:|---:|---|---|
| `id` | `str` | 52 | 0.00% | 52 | YES | `source:thrill` · `source:nso` · `source:oncb` |
| `label` | `str` | 52 | 0.00% | 52 | YES | `Thrill Data` · `Thai NSO` · `Thai ONCB` |
| `query` | `str` | 41 | 21.15% | 41 |  | `http.url.domain:thrill-data.com` · `http.url.domain:nso.go.th` · `http.url.domain:oncb.go.th` |
| `markers` | `object` | 41 | 21.15% | 31 |  | `['thrill-data.com']` · `['nso.go.th']` · `['oncb.go.th']` |
| `reason` | `str` | 52 | 0.00% | 49 |  | `Historical theme-park wait statistics; November task-like bursts and later extraction programs.` · `Exact dashboard recurrence and separate labor-force publication; tasks must not be conflated.` · `March 6 drug-enforcement retrieval and output relay.` |
| `default_confidence` | `str` | 51 | 1.92% | 2 | YES | `suggestive` · `significant` |
| `broad_class` | `str` | 49 | 5.77% | 3 |  | `source_request` · `custom_program` · `indirection` |
| `discovery_kind` | `str` | 45 | 13.46% | 5 |  | `indexed_source_query` |
| `requires_review` | `object` | 35 | 32.69% | 2 |  | `False` · `True` |
| `source_id` | `str` | 1 | 98.08% | 1 | YES | `research_activity_explorer_20260921` |
| `source_url` | `str` | 1 | 98.08% | 1 | YES | `https://research-activity-september-2026.tuxianeer.chatgpt.site/` |
| `manifest` | `str` | 1 | 98.08% | 1 |  | `internal/external-labels/research-activity-explorer-20260921/manifest.json` |
| `report_ids` | `object` | 1 | 98.08% | 1 | YES | `['d6669745-83d2-4628-82fa-87420ae6a5d7', '4c62b534-a8e2-44d1-bddf-db92d4bf20a6']` |

### Low-Cardinality Identifier / Metadata Columns

- **`default_confidence`:** `suggestive` (47), `significant` (4), `nan` (1)
- **`source_id`:** `nan` (51), `research_activity_explorer_20260921` (1)
- **`source_url`:** `nan` (51), `https://research-activity-september-2026.tuxianeer.chatgpt.site/` (1)
- **`report_ids`:** `nan` (51), `['d6669745-83d2-4628-82fa-87420ae6a5d7', '4c62b534-a8e2-44d1-bddf-db92d4bf20a6']` (1)

### Top 30 Target Hosts

| Rank | Host | Count |
|---:|---|---:|
| 1 | `research-activity-september-2026.tuxianeer.chatgpt.site` | 1 |

## Profile: `urlquery-agent-activity-2026-09-22-v5/report-sources.csv`

- **Rows:** `37,649`
- **Columns:** `5`
- **Primary URL column:** `None` (all detected: `[]`)
- **Primary timestamp column:** `report_date_utc`
- **Unique hosts:** `0`

### Timestamp Ranges

- `report_date_utc`: `2023-10-24T00:31:59+00:00` to `2026-09-20T05:25:48+00:00` (`37,649` valid)

### Schema & Identifier Audit

| Column | Dtype | Non-Null | Missing % | Unique | ID/Meta Keyword? | Sample Values |
|---|---|---:|---:|---:|---|---|
| `report_id` | `str` | 37,649 | 0.00% | 37,649 | YES | `9e4a9857-526d-4808-9bd1-5dff5960473d` · `099a0846-4b91-4ce6-aac9-c99f3053672e` · `3a86ba61-e99f-4533-9f71-781d2c6345c4` |
| `report_date_utc` | `str` | 37,649 | 0.00% | 31,992 |  | `2023-10-24T00:31:59Z` · `2024-05-02T13:46:55Z` · `2024-08-05T15:51:17Z` |
| `data_source` | `str` | 37,649 | 0.00% | 40 | YES | `IHME` · `MAX budget documents` · `USAspending` |
| `source_basis` | `str` | 37,649 | 0.00% | 5 | YES | `source_method` |
| `matched_sources` | `str` | 37,466 | 0.49% | 39 | YES | `IHME` · `MAX budget documents` · `USAspending` |

### Low-Cardinality Identifier / Metadata Columns

- **`data_source`:** `UNCTAD` (19,319), `Thrill Data` (5,100), `AIHW` (4,844), `Woodlands House School` (2,417), `Mapillary` (1,080), `GBBC` (773), `MAX budget documents` (597), `Maryland school report cards` (546), `Drivelah` (542), `SEC county data` (455), `UNM digital library` (427), `IHME` (375), `Data for India` (302), `Thai NSO` (222), `Source not identified` (183)
- **`source_basis`:** `source_method` (37,303), `unidentified` (183), `external_source_tag` (82), `selection_provenance` (70), `supplement_review` (11)
- **`matched_sources`:** `UNCTAD` (19,319), `Thrill Data` (5,100), `AIHW` (4,844), `Woodlands House School` (2,417), `Mapillary` (1,080), `GBBC` (773), `MAX budget documents` (597), `Maryland school report cards` (546), `Drivelah` (542), `SEC county data` (455), `UNM digital library` (427), `IHME` (375), `Data for India` (302), `Thai NSO` (222), `nan` (183)

## Profile: `urlquery-agent-activity-2026-09-22-v5/reports.csv`

- **Rows:** `38,078`
- **Columns:** `9`
- **Primary URL column:** `report_url` (all detected: `['report_url']`)
- **Primary timestamp column:** `report_date_utc`
- **Unique hosts:** `1`

### Timestamp Ranges

- `report_date_utc`: `2023-09-22T16:47:10+00:00` to `2026-09-20T05:25:48+00:00` (`38,078` valid)

### Schema & Identifier Audit

| Column | Dtype | Non-Null | Missing % | Unique | ID/Meta Keyword? | Sample Values |
|---|---|---:|---:|---:|---|---|
| `report_id` | `str` | 38,078 | 0.00% | 38,078 | YES | `b0921af8-4f6a-4557-b9d8-604ee8b6e87c` · `9e4a9857-526d-4808-9bd1-5dff5960473d` · `97cbb090-2b9a-484e-b7a0-dc3f8f88f7a7` |
| `report_url` | `str` | 38,078 | 0.00% | 38,078 | YES | `https://urlquery.net/report/b0921af8-4f6a-4557-b9d8-604ee8b6e87c` · `https://urlquery.net/report/9e4a9857-526d-4808-9bd1-5dff5960473d` · `https://urlquery.net/report/97cbb090-2b9a-484e-b7a0-dc3f8f88f7a7` |
| `report_date_utc` | `str` | 38,078 | 0.00% | 32,405 |  | `2023-09-22T16:47:10Z` · `2023-10-24T00:31:59Z` · `2023-11-08T10:37:50Z` |
| `timestamp_precision` | `str` | 38,078 | 0.00% | 1 |  | `second` |
| `disposition` | `str` | 38,078 | 0.00% | 3 |  | `review_required` · `included` |
| `confidence` | `str` | 37,568 | 1.34% | 2 | YES | `suggestive` |
| `broad_class` | `str` | 38,078 | 0.00% | 3 |  | `source_request` |
| `why_included` | `str` | 38,078 | 0.00% | 141 |  | `Explicit reference or discovery candidate; relation to an agent-like workflow needs review.` · `Related data source or exact task identifier: IHME health data, IHME proxy references.` |
| `caveat` | `str` | 38,078 | 0.00% | 1 |  | `Candidate evidence, not authenticated AI, OpenAI, RL-task or common-operator attribution. Submitted code does not establish successful execution.` |

### Low-Cardinality Identifier / Metadata Columns

- **`confidence`:** `suggestive` (31,129), `significant` (6,439), `nan` (510)

### Candidate Episodes by `(host)` + Idle-Gap Threshold

| Gap Threshold | Candidate Episodes | Hosts w/ Timestamp | Rows w/ Host+TS |
|---|---:|---:|---:|
| `15m` | 964 | 1 | 38,078 |
| `30m` | 703 | 1 | 38,078 |
| `60m` | 544 | 1 | 38,078 |

### Top 30 Target Hosts

| Rank | Host | Count |
|---:|---|---:|
| 1 | `urlquery.net` | 38,078 |

## Profile: `urlquery-agent-activity-2026-09-22-v5/search-coverage.json`

- **Rows:** `41`
- **Columns:** `10`
- **Primary URL column:** `None` (all detected: `[]`)
- **Primary timestamp column:** `None`
- **Unique hosts:** `0`

### Schema & Identifier Audit

| Column | Dtype | Non-Null | Missing % | Unique | ID/Meta Keyword? | Sample Values |
|---|---|---:|---:|---:|---|---|
| `method_id` | `str` | 41 | 0.00% | 41 | YES | `source:thrill` · `source:nso` · `source:oncb` |
| `query` | `str` | 41 | 0.00% | 41 |  | `http.url.domain:thrill-data.com` · `http.url.domain:nso.go.th` · `http.url.domain:oncb.go.th` |
| `start` | `str` | 41 | 0.00% | 1 |  | `2010-01-01` |
| `end` | `str` | 41 | 0.00% | 1 |  | `2026-09-21` |
| `partitions` | `int64` | 41 | 0.00% | 2 |  | `1` · `9` |
| `advertised_sum` | `int64` | 41 | 0.00% | 36 |  | `3939` · `222` · `21` |
| `unique_returned` | `int64` | 41 | 0.00% | 36 |  | `3939` · `222` · `21` |
| `advertised_minus_returned` | `int64` | 41 | 0.00% | 6 |  | `0` · `39` · `22` |
| `failed_pages` | `int64` | 41 | 0.00% | 1 |  | `0` |
| `status` | `str` | 41 | 0.00% | 2 | YES | `enumerated_returned_rows` · `enumerated_with_index_discrepancy` |

### Low-Cardinality Identifier / Metadata Columns

- **`status`:** `enumerated_returned_rows` (32), `enumerated_with_index_discrepancy` (9)

## Profile: `urlquery-agent-activity-2026-09-22-v5/selection-provenance.csv`

- **Rows:** `71`
- **Columns:** `7`
- **Primary URL column:** `None` (all detected: `[]`)
- **Primary timestamp column:** `None`
- **Unique hosts:** `0`

### Schema & Identifier Audit

| Column | Dtype | Non-Null | Missing % | Unique | ID/Meta Keyword? | Sample Values |
|---|---|---:|---:|---:|---|---|
| `report_id` | `str` | 71 | 0.00% | 71 | YES | `ec853d1c-3e39-4891-bf18-628df24c0ad1` · `48cfc835-7727-4073-8332-bac8aecf082e` · `ee1e2595-a6d4-4f33-92a7-ca33f32a3d2f` |
| `source_batch` | `str` | 71 | 0.00% | 1 | YES | `daniel_20260923` |
| `group` | `str` | 71 | 0.00% | 3 | YES | `Boomlify` · `Recognized source` |
| `source` | `str` | 71 | 0.00% | 17 | YES | `Boomlify` · `ACLED` · `Clark University economics newsletter` |
| `record_kind` | `str` | 71 | 0.00% | 5 |  | `submitted_program` · `recognized_source_reference` |
| `selection_basis` | `str` | 71 | 0.00% | 4 |  | `reviewed_boomlify_chronology` · `shared_annotation_source_id` |
| `description` | `str` | 71 | 0.00% | 26 | YES | `POST public mailbox creation` · `POST guest initialization` · `Fetch guest-session JavaScript` |

### Low-Cardinality Identifier / Metadata Columns

- **`source_batch`:** `daniel_20260923` (71)
- **`group`:** `Recognized source` (43), `Boomlify` (22), `Quidax` (6)
- **`source`:** `Boomlify` (22), `UNCTAD` (19), `Quidax` (6), `Iowa public health / CDC` (5), `Thai ONCB` (3), `UCSB digital collections` (3), `GBBC / eBird` (2), `Mapillary` (2), `ACLED` (1), `Clark University economics newsletter` (1), `Data for India` (1), `DataUSA` (1), `Digital Public Library of America` (1), `Drivelah` (1), `Looker / Data Studio report` (1)
- **`description`:** `Reference to UNCTAD in available report evidence.` (18), `POST public mailbox creation` (14), `Reference to Iowa public health / CDC in available report evidence.` (5), `Direct Quidax widget report associated with the reviewed transaction/API sequ...` (5), `Reference to Thai ONCB in available report evidence.` (3), `Reference to UCSB digital collections in available report evidence.` (3), `POST mailbox creation with guest headers` (2), `Reference to GBBC / eBird in available report evidence.` (2), `Reference to Mapillary in available report evidence.` (2), `POST guest initialization` (1), `Fetch guest-session JavaScript` (1), `GET public domains with guest headers` (1), `GET mailbox received messages; seven scheduled polls` (1), `GET mailbox received messages` (1), `GET guest mailbox received messages` (1)

## Profile: `urlquery-agent-activity-2026-09-22-v5/supplement-classifications.json`

- **Rows:** `82`
- **Columns:** `8`
- **Primary URL column:** `None` (all detected: `[]`)
- **Primary timestamp column:** `None`
- **Unique hosts:** `0`

### Schema & Identifier Audit

| Column | Dtype | Non-Null | Missing % | Unique | ID/Meta Keyword? | Sample Values |
|---|---|---:|---:|---:|---|---|
| `report_id` | `str` | 82 | 0.00% | 82 | YES | `209375ce-0f6b-41e0-9ac3-6acd4ab3538a` · `960b3314-f644-4832-a57e-fab108a95678` · `86c548e9-2caf-4596-a8ef-ba71f6cb9d72` |
| `source_batch` | `str` | 82 | 0.00% | 2 | YES | `selena_v4` · `daniel_20260923` |
| `disposition` | `str` | 82 | 0.00% | 2 |  | `included` |
| `confidence` | `str` | 81 | 1.22% | 2 | YES | `suggestive` · `significant` |
| `broad_class` | `str` | 82 | 0.00% | 3 |  | `indirection` · `source_request` · `custom_program` |
| `basis` | `str` | 82 | 0.00% | 7 |  | `related_source_via_reader` · `reviewed_quidax_source_request` · `reviewed_quidax_html_parameter` |
| `reason` | `str` | 82 | 0.00% | 31 |  | `ONCB statistics requested through Jina; mirrors the original corpus’s March 6 Jina/ONCB reports, labeled suggestive / indirection. No distinct submitted prog...` · `Direct Quidax ramp or transaction API request within the reviewed episode; no distinctive submitted program or narrow exploit payload was established for thi...` · `An HTML-bearing status-message parameter on a fake transaction path suggests a probe, but this individual request lacks the original rubric’s narrow task lin...` |
| `classification_provenance` | `str` | 82 | 0.00% | 2 |  | `Selena public v4 documented rubric-based decision; preserved unchanged.` · `Existing evidence.py detector applied to full archived JSON with reviewed_case=True for the explicitly supplied set; execution control manually retained as b...` |

### Low-Cardinality Identifier / Metadata Columns

- **`source_batch`:** `daniel_20260923` (71), `selena_v4` (11)
- **`confidence`:** `suggestive` (53), `significant` (28), `nan` (1)

## Profile: `urlquery-agent-activity-2026-09-22-v5/supplement-summary.json`

- **Rows:** `9`
- **Columns:** `3`
- **Primary URL column:** `None` (all detected: `[]`)
- **Primary timestamp column:** `None`
- **Unique hosts:** `0`

### Schema & Identifier Audit

| Column | Dtype | Non-Null | Missing % | Unique | ID/Meta Keyword? | Sample Values |
|---|---|---:|---:|---:|---|---|
| `key` | `str` | 9 | 0.00% | 9 |  | `total_supplement_rows` · `selena_v4_rows` · `daniel_selected_rows` |
| `type` | `str` | 9 | 0.00% | 2 |  | `int` · `dict` |
| `preview` | `str` | 9 | 0.00% | 9 |  | `82` · `11` · `71` |

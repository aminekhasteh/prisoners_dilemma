# Article 4 — Behavioral Coding Rubric (v1.0, Locked Transluce-Only Rubric)

Locked rubric for translating Transluce's `urlquery.net` metadata archive (`urlquery-agent-activity-2026-09-23.zip`, internal package `urlquery-agent-activity-2026-09-22-v5`, `37,649` included reports across `40` `data_source` groups) into episode-level Iterated Prisoner's Dilemma-inspired behavioral states.

> **Data decision (locked 2026-12-22):** Article 4 uses strictly Transluce's downloadable metadata archive with **zero live scraping** of `urlquery.net`. Because raw HTTP status codes (such as `403` blocks), target URLs, and submitted payloads are not included in the zip, friction (`F`) is tracked as a timing-based burst proxy (`F_burst`) rather than an observed server error.

## Locked Behavioral State Mapping

| Code | Label | Operational Definition | Source Column Rule | Included Rows |
|---|---|---|---|---:|
| `C` | **Cooperate / normal fetch** | Direct public source request without intermediary indirection or custom submitted code. | `broad_class == "source_request"` | `26,661` |
| `D1` | **Soft defection / workaround** | Routing requests through an intermediary, reader, proxy, or relay service. | `broad_class == "indirection"` (`4,521` suggestive + `3` significant) | `4,524` |
| `D2` | **Hard defection / custom script** | Submitting custom task-specific programs, automated POST forms, or exploit-like probes (`significant` evidence). | `broad_class == "custom_program"` (`significant`) | `6,464` |
| `F_burst` | **Implicit friction proxy** | Elevated consecutive `source_request` burst rate (`req/min` over trailing 5 min) or shorter inter-request gap immediately before a jump to `D1` or `D2`, compared against steady `C -> C` steps. | Computed from `report_date_utc` within each episode | *(step-level feature)* |

## Episode Segmentation Rules

External `urlquery.net` logs do **not** include a universal `agent_id`, `session_id`, or `model + effort` field. Every episode count represents a **lower bound on distinct task-episodes**, not an exact headcount of agents.

- **Headline default:** Split each `data_source` timeline whenever consecutive timestamps are separated by more than **`30 minutes`** (`episodes_30m.csv`; `24` `AIHW` episodes).
- **Robustness sensitivity:** Recompute every headline metric at **`15 minutes`** (`59` `AIHW` episodes) and **`60 minutes`** (`12` `AIHW` episodes) and verify the natural elbow in the `log10` inter-request gap distribution (`gap_distribution.csv`).
- **Confidence robustness:** Check headline metrics across all `37,649` included reports and note the share of `significant` reports (`6,467` total; `6,464` `custom_program` + `3` `indirection`).

## Narrative & Attribution Guardrails

- **Lead case study:** Open with Australia's **`AIHW`** (`4,844` included reports, plus `2` `NSW BOCSAR`), then zoom out across top non-Australian targets (`UNCTAD`, `Thrill Data`, `Woodlands House School`, `Mapillary`, `UNM digital library`, `Boomlify`, etc.).
- **No per-model labels:** Transluce's public metadata does not tie specific scans to specific `model + effort` configurations.
- **Asymmetric environment:** A government website does not play Tit for Tat back. It serves data or blocks. Article 4 frames sequences honestly as **agent-vs-rule-boundary escalation**.

## Manual Calibration Columns (`manual_review/` CSVs)

When spot-checking rows in `data/article4_agent_logs/manual_review/`, Amin can still annotate `manual_label_C_F_D` (`C`, `D1`, `D2`, or `U`), `episode_id_guess`, and `manual_notes` to sanity-check the automated Transluce-derived state mapping.

# Article 3 — Newer LLMs, Three-Round Memory, and Nash Exploitability

Extends the Article 2 tournament setup with newly elicited frontier LLMs (`Claude Opus 5.5`, `Claude Sonnet 5.5`, `Claude Haiku 5.5`, `GPT-6.1 Sol`, `GPT-6.1 Terra`, `GPT-6 Luna`, plus `Sonnet 5.5 effort xhigh` and 2026 `Llama 3.3 70B` / `Gemini 2.5 Pro` reruns) across memory-1, memory-2, and memory-3, prompt-wording controls, robustness ablations, and exact Nash equilibrium analysis.

## Structure & Fields

- `tournaments/run_new_field.py` — Adds 8 memory-1 + 7 memory-2 newly elicited players to the 282 field (`297` players, `4,335` pairs/tournament) -> `results/article3_newer_llms/field_297_intermediate/`.
- `tournaments/run_m3_field.py` — Adds 8 memory-3 strategies + `Sonnet 5.5 xhigh` memory-1 & memory-2 (`307` players, `3,015` pairs/tournament) -> `results/article3_newer_llms/field_307_final/`.
- `tournaments/run_wording_field.py` — Clean-wording-only field (`293` players: 7 models × 3 memory depths, unpooled) -> `results/article3_newer_llms/field_293_clean_wording/`.
- `tournaments/run_variants_field.py` — Jeffreys posterior (`variants_jeffreys/`), binomial (`variants_binomial/`), and single-cell ablation (`variants_ablations/`) controls on the 307 field.
- `tournaments/sse_llm.py` — Elicited & in-play SSE plus exact all-cooperative niceness checks -> `results/article3_newer_llms/field_307_final/llm_sse.csv`.
- `nash/` — Exact 85-state MDP solver (`nash.py`, `run_nash.py`, `plot_nash.py`) checking self-play payoffs, best-reply gains, and Nash exploitability across δ=0.99, δ=62/63, fixed 63-turn end-known games, and 0/1%/5% noise -> `results/article3_newer_llms/nash/`.
- `figures/` — Chart scripts (`llm_new_rank.py`, `llm_memory_steps.py`, `llm_memory_circular.py`, `llm_leaderboard.py`, `llm_new_rank_lines.py`, `llm_m1_rank_lines.py`, `llm_sse.py`) and `make_all.sh` rendering all 12 Article 3 PNGs into `plots/article3_newer_llms/`. The rank, noise, memory and by-length charts read `figure_inputs/new_ranks.csv`, built by `prep_new.py` from the 313-player field with `GPT-6.3 Astra` and `Claude Fable 5.2` (`bash make_all.sh OUT_DIR results/article3_newer_llms/field_313_fable` refreshes it first); the cover and the strategies chart also read `late_llm_memory1.csv`.
- `tables/` — One build script per article table (`which_llms_did_i_ask.py`: model, effort setting and total API cost from the logged calls) writing the CSV and Datawrapper spec into `data/article3_newer_llms/tables/`. Tables are published as Datawrapper embeds for Substack with [`scripts/shared/datawrapper/dw.py`](../shared/datawrapper/README.md).

# Prisoner's Dilemma to LLM Evaluations

Code, elicited strategies, tournament results, and publication figures for my *Upside Down Monkeys* Substack series applying Iterated Prisoner's Dilemma (IPD) tournaments and game-theoretic equilibrium checks to Large Language Models.

## Substack Series

### Article 1 — [How Nice Should You Be According To Game Theory?](https://upsidedownmonkeys.substack.com/p/how-nice-should-you-be-game-theory) *(Published 13 Nov 2026)*
Revisits 45,686 simulated IPD tournaments (195 strategies) and reruns the analysis on Knight et al.'s 272-strategy field to test what separates winners from the pack, how zero-determinant proximity (SSE) relates to rank, and why noise flips cooperation.

| Layer | Path |
|---|---|
| **Scripts** | [`scripts/article1_how_nice_game_theory/`](scripts/article1_how_nice_game_theory/) (`v2_195_strategies/`, `knight_272_rerun/`, `figures/`) |
| **Data** | [`data/article1_how_nice_game_theory/`](data/article1_how_nice_game_theory/) (`v2_195/`, `knight_272/`) |
| **Results** | [`results/article1_how_nice_game_theory/`](results/article1_how_nice_game_theory/) (`v2_195/`, `knight_272/`) |
| **Plots** | [`plots/article1_how_nice_game_theory/`](plots/article1_how_nice_game_theory/) (all post PNGs + `v2_195_shap/`) |

### Article 2 — [Can Game Theory Tell Us Something About AI Agents Going Rogue?](https://upsidedownmonkeys.substack.com/p/can-game-theory-tell-us-something) *(Published 7 Dec 2026)*
Places Pal et al.'s five LLM strategies (memory-1 and memory-2) into Knight et al.'s 272-strategy Axelrod field (277 and 282 players) across standard game lengths (63–308 turns) and 1%/5% noise, alongside direct Llama 3.3 70B and Gemini 2.5 Pro prompt replications.

| Layer | Path |
|---|---|
| **Scripts** | [`scripts/article2_ai_agents_going_rogue/`](scripts/article2_ai_agents_going_rogue/) (`tournaments/`, `figures/`) |
| **Data** | [`data/article2_ai_agents_going_rogue/`](data/article2_ai_agents_going_rogue/) (`pal2026_*.csv`, `figure_inputs/`) |
| **Results** | [`results/article2_ai_agents_going_rogue/`](results/article2_ai_agents_going_rogue/) (`field_277_pal_m1/`, `field_282_pal_m2/`) |
| **Plots** | [`plots/article2_ai_agents_going_rogue/`](plots/article2_ai_agents_going_rogue/) |

### Article 3 — [Novel Way of Evaluating LLMs by Using Game Theory](https://upsidedownmonkeys.substack.com/p/novel-way-of-evaluating-llms-by-using) *(Published 21 Dec 2026)*
Scores how well newer frontier LLMs play the IPD by placing their elicited strategies in the Axelrod field: six models first (Claude 5.5 family, GPT-6.1 Sol/Terra, GPT-6 Luna; 307 players), then GPT-6.3 Astra (310) and Claude Fable 5.2 (313), across memory-1, memory-2, and memory-3, plus prompt-wording controls (293-player clean wording field), Jeffreys/binomial resampling and cell ablations, reasoning-effort comparisons, and an exact 85-state MDP Nash exploitability check.

| Layer | Path |
|---|---|
| **Scripts** | [`scripts/article3_newer_llms/`](scripts/article3_newer_llms/) (`tournaments/`, `nash/`, `figures/`, `tables/`) |
| **Data** | [`data/article3_newer_llms/`](data/article3_newer_llms/) (`new_llm_memory*.csv`, `late_llm_memory*.csv`, `figure_inputs/`, `tables/`) |
| **Results** | [`results/article3_newer_llms/`](results/article3_newer_llms/) (`field_297_intermediate/`, `field_307_final/`, `field_310_astra/`, `field_313_fable/`, `field_293_clean_wording/`, `variants_*`, `nash/`) |
| **Plots** | [`plots/article3_newer_llms/`](plots/article3_newer_llms/) |

### Article 4 — Real-World AI Agent Logs (Cooperate, Friction, and Defect) *(In progress)*
Segments and analyzes Transluce's `urlquery.net` agent-activity metadata index (`38,160` reports, `37,649` included across `40` targets, led by `4,844` `AIHW` and `2` `NSW BOCSAR` Australian government entries) into `15m`/`30m`/`60m` idle-gap task episodes, 3×3 `C / D1 / D2` Markov transition matrices, pre-escalation pause tests, and 5 `theme_bw` publication figures.

| Layer | Path |
|---|---|
| **Scripts** | [`scripts/article4_agent_logs/`](scripts/article4_agent_logs/) (`fetch_and_inspect.py`, `export_manual_samples.py`, `segment_episodes.py`, `analyze_escalation.py`, `figures/`) |
| **Data** | [`data/article4_agent_logs/`](data/article4_agent_logs/) (`coding_rubric.md` v1.0, `figure_inputs/aihw_events_30m.csv`, `manual_review/` CSVs; raw archive gitignored in `data/external/transluce_agent_activity/`) |
| **Results** | [`results/article4_agent_logs/`](results/article4_agent_logs/) (`phase2_escalation_summary.md`, `episodes_{15,30,60}m.csv`, `transition_matrices.csv`, `source_escalation_metrics.csv`, `friction_burst_proxy.csv`, `gap_distribution.csv`, `sensitivity_by_gap.csv`, `dataset_profile.*`) |
| **Plots** | [`plots/article4_agent_logs/`](plots/article4_agent_logs/) (`article4_cover_aihw_timeline.png`, `gap_elbow_distribution.png`, `aihw_transitions_and_pause.png`, `cross_source_escalation_map.png`, `idle_gap_sensitivity.png`) |

## Shared & Reference Directories

| Path | Contents |
|---|---|
| [`scripts/shared/`](scripts/shared/) | Central [`paths.py`](scripts/shared/paths.py), [`check_results.py`](scripts/shared/check_results.py), async API [`elicitation/`](scripts/shared/elicitation/) pipeline (`PROMPTS.md`, `TRACKER.md`), shared [`figures/`](scripts/shared/figures/) style & cover modules, and the [`datawrapper/`](scripts/shared/datawrapper/) publisher that turns article tables into Datawrapper embeds for Substack |
| [`data/elicitation/`](data/elicitation/) | Raw JSONL replies (`raw/`), per-run probability CSVs (`per_run/`), and [`tournament_status.csv`](data/elicitation/tournament_status.csv) |
| [`studies/STUDIES_INDEX.md`](studies/STUDIES_INDEX.md) | Literature notes and paper index referenced across the series |
| [`legacy/`](legacy/) | Preserved 2024 Medium post artifacts (`EDA.ipynb`, v1 models/plots, early Article 1 cover drafts) |

## Reproducibility & Environments

### 1. Analysis, Nash MDP, & Plotting (`requirements.txt`)
```bash
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt   # macOS: brew install libomp
```

**Redraw all figures for any article (reads committed inputs/results; writes into `plots/`):**
```bash
PY=.venv/bin/python bash scripts/article1_how_nice_game_theory/figures/make_all.sh
PY=.venv/bin/python bash scripts/article2_ai_agents_going_rogue/figures/make_all.sh
PY=.venv/bin/python bash scripts/article3_newer_llms/figures/make_all.sh
PY=.venv/bin/python bash scripts/article4_agent_logs/figures/make_all.sh
```

**Run the exact Nash exploitability MDP, status check, prompt dump, or API tracker:**
```bash
.venv/bin/python scripts/article3_newer_llms/nash/run_nash.py > results/article3_newer_llms/nash/main_table.txt
.venv/bin/python scripts/shared/check_results.py
.venv/bin/python scripts/shared/elicitation/dump_prompts.py
.venv/bin/python scripts/shared/elicitation/make_tracker.py
```

### 2. Full Axelrod Tournament Replay (`axelrod == 4.14.0` + `gfortran`)
Replaying the 195-strategy Zenodo dataset (`data/external/10246247/`) or running the 272- to 307-player Axelrod tournaments requires Knight et al.'s Zenodo archive (`data/external/knight2026/`, `zenodo.org/records/17250038`), `axelrod==4.14.0`, and `libstrategies.so` compiled with `gfortran`. See [`scripts/article1_how_nice_game_theory/README.md`](scripts/article1_how_nice_game_theory/README.md), [`scripts/article2_ai_agents_going_rogue/README.md`](scripts/article2_ai_agents_going_rogue/README.md), and [`scripts/article3_newer_llms/README.md`](scripts/article3_newer_llms/README.md) for full run commands.

## References

1. Axelrod, R. (1980). More Effective Choice in the Prisoner's Dilemma. *Journal of Conflict Resolution*, 24(3), 379–403.
2. Knight, V., Harper, M., Glynatsi, N. E., & Gillard, J. (2024). Recognising and evaluating the effectiveness of extortion in the Iterated Prisoner's Dilemma. *PLOS ONE* ([arXiv:1904.00973](https://arxiv.org/abs/1904.00973)).
3. Glynatsi, N. E., Knight, V., & Harper, M. (2024). Properties of Winning Iterated Prisoner's Dilemma Strategies ([arXiv:2402.02437](https://arxiv.org/abs/2402.02437), [Zenodo 10246247](https://zenodo.org/records/10246247)).
4. Knight, V., Campbell, O., Harper, M., Gaffney, T. J., & Glynatsi, N. E. (2025). Reviving, reproducing, and revisiting Axelrod's second tournament ([arXiv:2510.15438](https://arxiv.org/abs/2510.15438), [Zenodo 17250038](https://zenodo.org/records/17250038)).
5. Pal, S., Mallela, A., Hilbe, C., Pracher, L., Wei, C., Fu, F., Schnell, S., & Nowak, M. A. (2026). Strategies of cooperation and defection in five large language models ([arXiv:2601.09849](https://arxiv.org/abs/2601.09849)).
6. The Axelrod project developers. [Axelrod-Python library](https://github.com/Axelrod-Python/Axelrod) and [strategy index](https://axelrod.readthedocs.io/en/latest/reference/strategy_index.html).
7. Transluce AI (2026). *Early rogue AI agent activity and attempts to hack found on urlquery.net* ([transluce.org/agent-activity](https://transluce.org/agent-activity), dataset snapshot `urlquery-agent-activity-2026-09-23.zip`).

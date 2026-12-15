# Prisoner's Dilemma to LLM Evaluations

Code, elicited strategies, tournament results, and figure scripts for my *Upside Down Monkeys* Substack series on the Iterated Prisoner's Dilemma (IPD) and Large Language Models.

## Substack Series

1. **[How Nice Should You Be According To Game Theory?](https://upsidedownmonkeys.substack.com/p/how-nice-should-you-be-game-theory)** *(13 Nov 2026)*
   Revisits 45,686 simulated IPD tournaments (195 strategies) and reruns the analysis on Knight et al.'s 272-strategy field to test what separates winners from the pack and why noise flips cooperation.
   - Analysis & rerun: [`scripts/`](scripts/), [`scripts/knight272/`](scripts/knight272/), [`Results/`](Results/), [`Plots/v2/`](Plots/v2/)
   - Figures: [`scripts/article1_figures/`](scripts/article1_figures/)
2. **[Can Game Theory Tell Us Something About AI Agents Going Rogue?](https://upsidedownmonkeys.substack.com/p/can-game-theory-tell-us-something)** *(7 Dec 2026)*
   Places Pal et al.'s five LLM strategies (memory-1 and memory-2) into the 272-strategy Axelrod tournament across 277-player and 282-player fields with and without noise.
   - Elicitation & replication checks: [`scripts/llm_strategy_elicitation/`](scripts/llm_strategy_elicitation/) (`PROMPTS.md`, `TRACKER.md`, `results/`)
   - Tournaments & variants: [`scripts/article2_llm_field/`](scripts/article2_llm_field/) (`run_llm_field.py`, `run_m2_field.py`, `results/`, `results_m2/`, `results/outcomes/`, `results_variants/`, `results_variants_binom/`)
   - Figures: [`scripts/article2_figures/`](scripts/article2_figures/)
3. **Newer LLMs, Deeper Memory, and Reasoning Effort** *(upcoming)*
   Extends the field to 307 players with six newer LLMs, three rounds of memory (`memory-3`), reasoning-effort sweeps, prompt-wording controls, ablations, and exact Nash exploitability checks.
   - Elicitation & prompts: [`scripts/llm_strategy_elicitation/`](scripts/llm_strategy_elicitation/)
   - Tournaments & ablations: [`scripts/article2_llm_field/`](scripts/article2_llm_field/) (`run_new_field.py`, `run_m3_field.py`, `run_wording_field.py`, `run_variants_field.py`, `results_m3/`, `results_clean/`, `results_variants_c3/`)
   - Nash exploitability MDP: [`scripts/article2_nash/`](scripts/article2_nash/)
   - Figures: [`scripts/article2_figures/`](scripts/article2_figures/)

## Repository Map

| Path | Contents |
|---|---|
| `scripts/` | Core Article 1 v2 pipeline (`download_data.py`, `prepare_data.py`, `train_and_explain.py`, `noise_flip.py`, `audit_*.py`) |
| `scripts/knight272/` | 272-strategy Knight et al. (2025) tournament rerun, SSE, and SHAP analysis |
| `scripts/article1_figures/` | Figures and explainer diagrams for Article 1 |
| `scripts/llm_strategy_elicitation/` | Async API elicitation pipeline, prompts (`PROMPTS.md`), run tracker (`TRACKER.md`), and raw JSONL replies |
| `scripts/article2_llm_field/` | Axelrod tournament runners and result CSVs across `results/` (277p), `results_m2/` (282p), `results_new/` (297p), `results_m3/` (307p), `results_clean/` (293p), and `results_variants*` |
| `scripts/article2_figures/` | Shared styling (`style.py`) and figure scripts for Article 2 and Article 3 |
| `scripts/article2_nash/` | Exact 85-state discounted MDP solver for best-reply / Nash equilibrium analysis |
| `Results/`, `Plots/v2/` | Canonical Article 1 v2 evaluation tables, bootstrap SHAP intervals, and plots |
| `Studies/STUDIES_INDEX.md` | Literature notes and index for IPD / LLM papers referenced across the series |
| `legacy/` | Preserved 2024 Medium post artifacts (`EDA.ipynb`, v1 models, and v1 SHAP plots superseded by `Results/` and `Plots/v2/`) |

## Reproducibility & Environments

### 1. Analysis, Plotting & Strategy Elicitation (`requirements.txt`)
```bash
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt   # macOS: brew install libomp
```

**Reproducing Article 1 v2 (195-strategy dataset):**
```bash
.venv/bin/python scripts/download_data.py      # ~1.75 GB from Zenodo record 10246247
.venv/bin/python scripts/prepare_data.py       # -> Data/combined_dataset.parquet
.venv/bin/python scripts/train_and_explain.py  # -> Results/, Plots/v2/
```

**Redrawing Article 2 & 3 figures from saved CSVs:**
```bash
PY=.venv/bin/python bash scripts/article2_figures/make_all.sh figures_out
```

### 2. Full Axelrod Tournament Replay (`axelrod == 4.14.0` + `gfortran`)
Running the tournament scripts in `scripts/knight272/` and `scripts/article2_llm_field/` requires a separate Python environment with `axelrod==4.14.0` (which pins older dependencies than `requirements.txt`), `gfortran` (to compile Knight et al.'s `libstrategies.so` from Zenodo record `17250038` under `Data/knight2026/`), and `numpy`/`pandas`. See [`scripts/knight272/README.md`](scripts/knight272/README.md) and [`scripts/article2_llm_field/README.md`](scripts/article2_llm_field/README.md) for setup and runner commands.

## References

1. Axelrod, R. (1980). More Effective Choice in the Prisoner's Dilemma. *Journal of Conflict Resolution*, 24(3), 379–403.
2. Knight, V., Harper, M., Glynatsi, N. E., & Gillard, J. (2024). Recognising and evaluating the effectiveness of extortion in the Iterated Prisoner's Dilemma. *PLOS ONE* ([arXiv:1904.00973](https://arxiv.org/abs/1904.00973)).
3. Glynatsi, N. E., Knight, V., & Harper, M. (2024). Properties of Winning Iterated Prisoner's Dilemma Strategies ([arXiv:2402.02437](https://arxiv.org/abs/2402.02437), [Zenodo 10246247](https://zenodo.org/records/10246247)).
4. Knight, V., Campbell, O., Harper, M., Gaffney, T. J., & Glynatsi, N. E. (2025). Reviving, reproducing, and revisiting Axelrod's second tournament ([arXiv:2510.15438](https://arxiv.org/abs/2510.15438), [Zenodo 17250038](https://zenodo.org/records/17250038)).
5. Pal, S., Mallela, A., Hilbe, C., Pracher, L., Wei, C., Fu, F., Schnell, S., & Nowak, M. A. (2026). Strategies of cooperation and defection in five large language models ([arXiv:2601.09849](https://arxiv.org/abs/2601.09849)).
6. The Axelrod project developers. [Axelrod-Python library](https://github.com/Axelrod-Python/Axelrod) and [strategy index](https://axelrod.readthedocs.io/en/latest/reference/strategy_index.html).

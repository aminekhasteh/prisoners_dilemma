# Prisoner's Dilemma Analysis

## Posts
This repo holds the code behind my Substack series on the Iterated Prisoner's Dilemma and LLMs:

1. [How Nice Should You Be According To Game Theory?](https://upsidedownmonkeys.substack.com/p/how-nice-should-you-be-game-theory) (13 Nov 2026). Code: `scripts/` (v2 analysis below) and `scripts/article1_figures/`.
2. [Can Game Theory Tell Us Something About AI Agents Going Rogue?](https://upsidedownmonkeys.substack.com/p/can-game-theory-tell-us-something) (7 Dec 2026). Code: `scripts/llm_strategy_elicitation/` (asking the LLMs for their strategies), `scripts/article2_llm_field/` (the tournaments) and `scripts/article2_figures/` (the charts).

## Overview
This project explores the Prisoner's Dilemma in game theory, focusing on the Iterated Prisoner's Dilemma (IPD) and recent tournament results. It aims to:

1. Explain the Prisoner's Dilemma and its iterated version
2. Analyze results from the most recent IPD tournament
3. Provide original analysis of available data from the latest IPD tournament

## Background
- The Prisoner's Dilemma is a classic game theory problem formulated in 1950
- It involves two players deciding to cooperate or defect, with various outcomes
- The Iterated Prisoner's Dilemma (IPD) involves repeated plays of the game

## Key Findings
- Recent tournaments have shown that Tit for Tat is no longer the top strategy
- More complex strategies using reinforcement learning, finite state automata, and hidden Markov models have proven successful
- The project uses the Axelrod-Python library for simulations and strategy comparisons

## Tools Used
- Axelrod-Python: An open-source library for simulating IPD tournaments

## Further Information
For a detailed explanation of the Prisoner's Dilemma and its implications, check out [Veritasium's YouTube video](https://www.youtube.com/watch?v=mScpHTIi-kM).

## References
1. Flood, M., & Dresher, M. (1950). Prisoner's Dilemma formulation
2. Tucker, A. W. (Year). Prisoner's Dilemma naming and formalization
3. Axelrod, R. (1980). More Effective Choice in the Prisoner's Dilemma
4. Glynatsi, N., Knight, V., & Harper, M. (2024). Properties of Winning Iterated Prisoner's Dilemma Strategies
5. Knight, V. et al. (Year). Axelrod-Python library
6. Axelrod-Python strategy list: [Link to be added]
## Reproducing the revisited analysis (v2)
```bash
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt   # macOS: brew install libomp
.venv/bin/python scripts/download_data.py      # ~1.75 GB from Zenodo record 10246247
.venv/bin/python scripts/prepare_data.py       # -> Data/combined_dataset.parquet
.venv/bin/python scripts/train_and_explain.py  # -> Results/, Plots/v2/
```
v2 predicts the paper's normalized rank (Rank / (N - 1)), splits train/test by tournament seed,
fits XGBoost on unscaled features, and reports 95% bootstrap intervals for mean |SHAP|.
`Results/ablation.csv` shows the effect of each change against the original setup.

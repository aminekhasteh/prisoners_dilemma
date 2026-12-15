# Article 1 — How Nice Should You Be According to Game Theory?

Substack post: [How Nice Should You Be According To Game Theory?](https://upsidedownmonkeys.substack.com/p/how-nice-should-you-be-game-theory) *(Published 13 Nov 2026)*.

## Structure

- `v2_195_strategies/` — Revisited XGBoost + SHAP pipeline on Glynatsi, Knight & Harper (2024)'s 45,686 tournaments (`195` strategies, Zenodo record `10246247`), predicting `Normalized_Rank` with grouped tournament splits and bootstrap SHAP intervals.
- `knight_272_rerun/` — Full rerun on Knight et al. (2025)'s 272-player dataset (209 Axelrod-Python strategies + 63 original Fortran entries, Zenodo record `17250038`), reproducing niceness labels, SSE rankings, noise-flip results, and move-by-move replays via `libstrategies.so`. See [`knight_272_rerun/RESULTS.md`](knight_272_rerun/RESULTS.md) for old-vs-new comparisons.
- `figures/` — Chart, math-explainer, payoff matrix, and SSE ring scripts; [`figures/make_all.sh`](figures/make_all.sh) renders the Article 1 PNGs into `plots/article1_how_nice_game_theory/`.

## Data & Results Locations

- Inputs: `data/article1_how_nice_game_theory/v2_195/` and `data/article1_how_nice_game_theory/knight_272/`
- Large external Zenodo archives (gitignored): `data/external/10246247/`, `data/external/combined_dataset.parquet`, `data/external/models_v2/`, and `data/external/knight2026/`
- Outputs: `results/article1_how_nice_game_theory/v2_195/` and `results/article1_how_nice_game_theory/knight_272/`
- Rendered plots: `plots/article1_how_nice_game_theory/` (with intermediate 195-strategy SHAP plots in `v2_195_shap/`)

## Knight et al. 272-Strategy Rerun Order

1. `python strategy_traits.py <knight_src_data> ../../../data/article1_how_nice_game_theory/knight_272/strategy_traits.csv`
2. `python build_dataset.py <knight_src_data> ../../../data/article1_how_nice_game_theory/knight_272/strategy_traits.csv ../../../data/external/knight272.parquet`
3. `python niceness_from_matrix.py <knight_src_data> ../../../data/article1_how_nice_game_theory/knight_272/niceness_matrix.csv`
4. `python results_niceness_sse.py ../../../data/external/knight272.parquet ../../../data/article1_how_nice_game_theory/knight_272/niceness_matrix.csv ../../../results/article1_how_nice_game_theory/knight_272/`
5. `python replay_moves.py ../../../data/article1_how_nice_game_theory/knight_272/strategy_traits.csv ../../../data/article1_how_nice_game_theory/knight_272/niceness.csv ../../../data/article1_how_nice_game_theory/knight_272/cover_opponent_140.txt ../../../data/article1_how_nice_game_theory/knight_272/cover_moves_140.csv`
   *(Requires `libstrategies.so` compiled from `github.com/Axelrod-Python/TourExec` via `gfortran`.)*
6. Redraw all figures: `bash figures/make_all.sh`

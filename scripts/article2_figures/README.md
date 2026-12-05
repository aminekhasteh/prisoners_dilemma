# Article 2 figures

Scripts that draw the figures and cover for "How Nice Are Chatbots, According to Game Theory?". They only draw: the
tournament numbers come from `scripts/article2_llm_field/` (branch `article2-llm-field`), and the LLM strategies from
Pal et al. 2026 (arXiv 2601.09849), Table S12. Part 1 of the post (Pal et al.'s five, memory-1 and memory-2) is ranked in its own fields, 277 and 282 players; its
data is frozen in `data/part1/`. Part 2 (the newer models, memory-3, SSE) uses the final 307-player field
(`scripts/article2_llm_field/results_m3`). Small inputs are kept in `data/` so every figure redraws in seconds.

```
bash make_all.sh OUT_DIR                 # redraw everything from data/
bash make_all.sh OUT_DIR RESULTS_DIR     # refresh Part 2's data/ from the final results (results_m3, 307 players), then redraw
```

| Script | Output | Inputs |
|---|---|---|
| `cover.py ... --new=data/new_llm_memory1.csv` | `article2_cover.png` (wide cover, same format as Article 1's: key on the left, the eleven chatbots' strategies as chance bars on the right, grouped by maker) | `data/llm_strategies.csv`, `data/new_llm_memory1.csv` |
| `cover.py` | `article2_cover_five.png` (the earlier layout: Pal et al.'s five chatbots, each with its closest classic) | `data/llm_strategies.csv` |
| `llm_strategies.py` | `llm_strategies.png` (the five strategies as numbers with chance bars, laid out like Article 1's `sse_math_p.png`) | `data/llm_strategies.csv` |
| `llm_strategies.py ... --new=data/new_llm_memory1.csv` | `new_llm_strategies.png` (the six newer models, grouped by maker under their Pal et al. predecessors) | `data/llm_strategies.csv`, `data/new_llm_memory1.csv` (copied from branch `claude/project-thread-xnwceg`, `scripts/article2_llm_field/new_llm_memory1.csv`) |
| `llm_strategies.py ... --winners=data/winners.csv` | adds a "Tournament winners" group to either strategy figure: the winner of each setting (no noise, 1% and 5% noise), with its chances measured from play and a line saying what it won | `data/winners.csv` |
| `llm_sse.py` | `llm_sse.png` (every chatbot strategy in the 307-player field, best first, with its SSE and nice / nasty label; classic strategies slotted in at their rank) | `data/sse_llm.csv`, `data/sse_field.csv` |
| `prep_sse.py LLM_SSE_CSV KNIGHT_DATA_DIR KNIGHT_SSE_CSV RANKS_CSV data` | `data/sse_llm.csv` (from `results_m3/llm_sse.csv`, PR #22: SSE from play, nice rule), `data/sse_field.csv` (Knight's 272 at 63 turns: median SSE, Article 1's nice / nasty group, rank in the 307 field) | see the script's docstring |
| `prep_winners.py KNIGHT_DATA_DIR data [RESULTS_DIR ...]` | `data/winners.csv` (Initial_C_rate and CC/CD/DC/DD_to_C_rate of each winner, averaged over Knight et al.'s 63-turn summaries, plus the label drawn under its name). With results folders it recounts each winner's first places and stops if a label is no longer true | `Data/knight2026/src/data/full_tournament*/full_63_turns_*_summary.csv`, `results*/*_per_tournament.csv` |
| `llm_replication.py PAL_CSV OURS_CSV` | `llm_replication.png` (Part 1: the paper's Llama 3.3 70B and Gemini 2.5 Pro strategies next to ours with the paper's wording; cells that differ by Fisher's exact test, p < 0.05, highlighted) | `../article2_llm_field/pal2026_memory1_treatments.csv`, `../article2_llm_field/new_llm_memory1_by_wording.csv` |
| `llm_rank_63.py` | `llm_rank_63.png` (all 277 players, mean rank vs mean score per turn, 63 turns, no noise; each chatbot a diamond with one label: its rank and the known strategy it plays like, which is ringed in the same colour; GPT-5 and Gemini, one place apart, share a two-colour diamond) | `data/part1/field_63.csv` |
| `llm_rank_lines.py ... noise` | `llm_rank_noise.png` (mean rank at 0, 1 and 5% noise, 63 turns, 277 players, one panel: each chatbot a solid line, the known strategy it plays like dotted in the same colour, Tit for Tat dashed grey) | `data/part1/ranks_by_setting.csv` |
| `llm_rank_lines.py ... length` | `llm_rank_by_length.png` (the same at 63, 77, 151, 156 and 308 turns, no noise) | `data/part1/ranks_by_setting.csv` |
| `llm_m1_vs_m2.py` | `llm_m1_vs_m2.png` (one row per model, in the order of the memory-2 ranks at 63 turns: rank out of 282 as memory-1 and as memory-2, each number above its diamond, and a small filled diamond inside the hollow one where the two ranks are within five places; no known strategies on this chart; one panel per setting in the data: 63 turns, mean over the five lengths, 1% and 5% noise) | `data/part1/m2_ranks.csv` |
| `llm_rank_lines.py data/part1/ranks_by_setting_m2.csv noise\|length --m2` | `llm_rank_noise_m2.png`, `llm_rank_by_length_m2.png` (282 players: the memory-2 strategies only, as lines with hollow diamonds; Grudger dotted for GPT-4o, the only one of the five whose memory-2 strategy still ranks with its known strategy) | `data/part1/ranks_by_setting_m2.csv` |
| `llm_m2_circular.py` | `llm_m2_circular.png` (the two memory-2 charts in one figure, a circular bar chart in the layout of Article 1's `sse_circular.py`: one group of bars per setting, clockwise from the top, 63, 77, 151, 156 and 308 turns without noise, then 1% and 5% noise at 63 turns; in every group the five chatbots in the same order, Grudger as a dotted outline after GPT-4o, Tit for Tat as a dashed arc at its rank; a longer bar is a better rank, and each bar's mean rank is written outside the ring; its title and subtitle are checked against the data) | `data/part1/ranks_by_setting_m2.csv` |
| `llm_new_rank.py` | `llm_new_rank.png` (one row per model grouped by maker, a bar through its memory-1, memory-2 and memory-3 ranks, its best and worst rank written above their diamonds, a dotted ring for the known strategy it plays like; one panel per setting in the data, two by two: 63 turns, mean over the five lengths, 1% and 5% noise) | `data/new_ranks.csv` |
| `llm_memory_steps.py` | `llm_memory_steps.png` (every model with memory-1, -2 and -3 strategies, one small panel each: its rank with one, two and three rounds of memory, with no noise over all lengths, at 1% and at 5% noise; the no-noise ranks are written under each panel, and the dotted and dashed lines are the known strategy it plays like and Tit for Tat without noise) | `data/new_ranks.csv` |
| `llm_new_rank_lines.py ... noise\|length` | `new_llm_rank_noise.png`, `new_llm_rank_by_length.png` (one panel: Claude Opus 5.5's memory-2 and memory-3 strategies in bold ink; the memory-2 strategies of GPT-6.1 Sol, GPT-6.1 Terra, GPT-5 and Claude Sonnet 4; Haiku 5.5's memory-1 GRIM with Grudger dotted in its colour; Tit for Tat dashed; a note, checked against the data, names every model without a line) | `data/new_ranks.csv` |
| `prep_new.py RESULTS_DIR data` | `data/new_ranks.csv` (one setting per game length, the mean over the lengths, and the two noise levels) | `results_m3/*_per_tournament.csv` |
| `prep_m2.py RESULTS_DIR data` | `m2_ranks.csv` (frozen for Part 1 in `data/part1/`) | `results_m2/*_per_tournament.csv` (282 players) |
| `prep_data.py RESULTS_DIR data [_m2]` | `field_63.csv`, `ranks_by_setting.csv` (frozen for Part 1 in `data/part1/`; `_m2` from `results_m2`) | `results/{standard,noise1,noise5}_per_tournament.csv` |

`data/llm_strategies.csv` is Table S12 of Pal et al. (also `pal2026_memory1_treatments.csv` on the run branch).
If a setting has fewer tournaments than planned (for example 308 turns while the run is still going), the length chart
says so under its x label.

Claims are checked before they are drawn: `prep_winners.py` recounts the winners' first places,
`llm_new_rank_lines.py` checks what its two titles say against `data/new_ranks.csv`, and `llm_m2_circular.py` checks
its title and the tournament counts in its subtitle. Each stops with a message if the data no longer supports the
wording.

Visual code (`style.py`), shared with Article 1: DejaVu Sans, blue = cooperate, orange = defect, circle = cooperate,
square = defect, filled = the player, outline = the other player, a bar's blue share = chance of cooperating.
Strategies are diamonds. Each chatbot keeps one colour in every figure (never blue or orange); the set passes the
dataviz skill's `validate_palette.js --pairs all` with direct labels, so every chatbot mark is also labelled by name.

The rank charts share one grammar (`style.py`, "the calmer look"): ggplot2's theme_bw with major gridlines only; a
chatbot is a solid line or a diamond (filled = memory-1, hollow = memory-2, hollow with a dot = memory-3); the known
strategy it plays like (`PLAYS_LIKE`) is dotted in the same colour, a row of dots on line charts and a ring elsewhere;
Tit for Tat is a dashed grey line; nothing else is drawn (`llm_m1_vs_m2` leaves the known strategies out too). On the line charts a known strategy is drawn only where it is
very similar to the chatbot strategy on that chart: their mean ranks stay within ten places at all five game lengths
without noise (`very_similar`). Each chart has one title, one subtitle line or two, and a key drawn with the marks
themselves (`header`, `key_row`); lines are labelled at their right end (`end_labels`). The circular bar chart
(`llm_m2_circular`) keeps the same grammar with bars: a chatbot is a filled bar, the known strategy a dotted outline in
the same colour, Tit for Tat a dashed grey arc, and the key sits in the middle of the ring.

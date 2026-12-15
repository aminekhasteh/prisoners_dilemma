# Article 2 (exploratory): are the LLM strategies Nash equilibria?

For every elicited LLM strategy (memory-1, -2 and -3; Pal et al.'s five models and our runs) and seven textbook
strategies, `run_nash.py` computes the **best reply**: the most any opponent can earn against it. A strategy is a
(symmetric) **Nash equilibrium** when nobody can earn more against it than a copy of itself earns. The gap is its
**exploitability**. Exploratory; nothing here changes the article.

## Method

- Each strategy looks back at most three rounds (with its own rules for rounds 1 to 3), so the best reply is an exact
  Markov decision problem over the last three outcomes (85 states), solved by policy iteration (`nash.py`). No
  simulation, no sampling error beyond the elicited probabilities themselves.
- Payoffs 3 / 0 / 5 / 1. The game continues after each round with probability delta: 0.99 (Pal et al.'s w = 0.01,
  main setting) and 62/63 (expected length 63, the tournament's shortest game). Also a fixed 63-round game whose end
  the deviator knows (backward induction).
- Noise 0, 1%, 5%: each player's move is flipped with that chance, as in the tournaments; the deviator suffers it too.
- "How" column: **exploit** = the best reply earns more at the strategy's expense; **be kinder** = it earns more by
  forgiving where a copy of the strategy would feud with itself (the strategy is no worse off).

## Checks

- Textbook thresholds reproduced: Grim is Nash iff delta >= 1/2, Tit for Tat iff delta >= 2/3, Win-Stay Lose-Shift
  never for delta < 1 with these payoffs (its gain shrinks to 0 as delta -> 1), Always Defect always.
- Pal et al. (2026), main text p. 5-6: at w = 0 all five of their memory-1 strategies are Nash; at w = 0.01 only
  GPT-4o and Llama are. Same result here (gain 0 for GPT-4o and Llama at delta 0.99; under 1e-4 for all five at
  delta 0.99999).

## Files

- `results/article3_newer_llms/nash/nash_all.csv`: every strategy x horizon x noise (self payoff, best-reply payoff, gain per round and per
  game, Nash flag, Always Defect's payoff against it, how the best reply gains).
- `results/article3_newer_llms/nash/main_table.txt`: delta 0.99, gain per 100-round game at 0 / 1% / 5% noise.
- `plots/article3_newer_llms/nash_exploitability.png`: the dot plot (`plot_nash.py`).

```
~/projects/prisoners_dilemma/.venv/bin/python run_nash.py > ../../../results/article3_newer_llms/nash/main_table.txt
~/projects/prisoners_dilemma/.venv/bin/python plot_nash.py
```
Runs in about a second (numpy only).

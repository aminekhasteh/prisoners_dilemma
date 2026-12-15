# Article 2 — Can Game Theory Tell Us Something About AI Agents Going Rogue?

Substack post: [Can Game Theory Tell Us Something About AI Agents Going Rogue?](https://upsidedownmonkeys.substack.com/p/can-game-theory-tell-us-something) *(Published 7 Dec 2026)*.

Evaluates Pal et al. (2026)'s five LLM strategies (`Claude Sonnet 4`, `Gemini 2.5 Pro`, `GPT-4o`, `GPT-5`, `Llama 3.3 70B`) inside Knight et al.'s 272-strategy Axelrod field across standard lengths (`63`, `77`, `151`, `156`, `308` turns, 20 seeds each) and `1%` / `5%` noise (`63` turns, 13 and 7 seeds).

## Fields & Scripts

- `tournaments/extract_pal2026.py` — Extracts Pal et al. Table S11/S12/S25 strategy probabilities into `data/article2_ai_agents_going_rogue/`.
- `tournaments/run_llm_field.py` — Drops the 5 memory-1 LLMs into Knight's 272 (`277` players, `1,370` new pairs/tournament) -> `results/article2_ai_agents_going_rogue/field_277_pal_m1/`.
- `tournaments/run_m2_field.py` — Adds the 5 memory-2 LLMs alongside memory-1 (`282` players, `1,395` new pairs/tournament) -> `results/article2_ai_agents_going_rogue/field_282_pal_m2/`.
- `tournaments/replay_outcomes.py` — Move-for-move `CC`/`CD`/`DC`/`DD` outcome share replay against nasty strategies (`field_277_pal_m1/outcomes/`).
- `figures/prep_data.py`, `figures/prep_m2.py` — Build frozen CSV inputs in `data/article2_ai_agents_going_rogue/figure_inputs/`.
- `figures/make_all.sh` — Renders all 10 Article 2 PNGs into `plots/article2_ai_agents_going_rogue/`.

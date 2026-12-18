# Prisoner's Dilemma Research Team (`ipd-research-team`)

Workspace plugin packaging the dedicated project subagents and domain skills for the `aminekhasteh/prisoners_dilemma` repository (*Upside Down Monkeys* Substack series).

## Dedicated Subagents (`agents/`)

| Agent | Role & Scope |
|---|---|
| `article-writer` | Substack outline drafting, section/figure placement, Drive `.md` sync, and Google Docs editing (`gdocs`/`gdrive`) |
| `chart-maker` | Paired `theme_bw` matplotlib scripts (`scripts/*/figures/`), remote rendering on `boo-smol`, and visual QA |
| `tournament-analyst` | Axelrod tournament runners (`boo-big`/`boo-smol`), bootstrap/ablation checks, dataset QA, and Datawrapper tables |
| `game-theory-mathematician` | Formal Markov stationary payoff, noisy-channel, Press–Dyson ZD, Nash exploitability, SSE/Moran theory, and literature/citation checks |
| `elicitation-engineer` | Stateless LLM strategy elicitation (`scripts/shared/elicitation/`), prompt wordings, cost estimation, and `TRACKER.md` |
| `repo-curator` | Repo structure, `README.md` / `studies/STUDIES_INDEX.md` / `CONTEXT.md` upkeep, link validation, and branch + PR workflows |

## Bundled Domain Skills (`skills/`)

- `ipd-plot-craft` — Visual grammar (`style.py`), `theme_bw` pairing rules, validated colors, and `boo-smol` remote render workflow.
- `ipd-game-theory-math` — Formal IPD mathematical tools (Markov chains, noise channels, Press–Dyson ZD, exact best-reply Nash gaps, SSE, Axelrod properties).

## Imported Repository Skills (`.agents/skills.json` -> `.claude/skills/`)

- `statistical-analyst`, `agent-regression-evals`, `data-quality-auditor`, `research-summarizer`, `content-humanizer`, `self-eval`.

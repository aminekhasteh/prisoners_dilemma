---
name: ipd-game-theory-math
description: >-
  Formal mathematical framework for Iterated Prisoner's Dilemma tournaments, Markov stationary distributions, noisy channels, Press-Dyson zero-determinant strategies, exact Nash best-reply exploitability, and Self-Scoring Equilibrium (SSE). Use whenever verifying game-theoretic proofs, analytical claims, or literature citations in studies/STUDIES_INDEX.md.
---

# IPD Mathematical & Game-Theoretic Reference

Use this methodology whenever auditing mathematical claims, designing equilibrium checks, or connecting tournament findings to game-theory literature.

## 1. Stage Game & Payoff Matrix

Standard Axelrod / Knight et al. payoffs with \(R = 3\), \(T = 5\), \(P = 1\), \(S = 0\) satisfying \(T > R > P > S\) and \(2R > T + S\).

## 2. Memory-\(k\) Stochastic Strategies & Exact Markov Evaluation

- A memory-\(k\) reactive/history strategy defines conditional cooperation probabilities \(p(h_{t-k}, \dots, h_{t-1}) \in [0, 1]\) over joint action pairs \(h_s \in \{CC, CD, DC, DD\}\) plus initial distributions for rounds \(1 \dots k\).
- Against any memory-\(k'\) opponent with execution noise \(\epsilon \in \{0, 0.01, 0.05\}\), each joint action flips independently with probability \(\epsilon\), defining a finite Markov chain on \(4^{\max(k, k')}\) states.
- **Expected match score (indefinite length / geometric discounting):** For horizon length \(T\) (e.g. \(T \in \{63, 77, 151, 156, 308\}\)) or stationary limit \(\pi M = \pi\), exact expected score is finite matrix power / linear system evaluation without Monte Carlo variance.
- **Axelrod niceness probability:** Probability a strategy never defects first over \(T\) mutual-cooperation rounds:
  \[
  P_{\text{nice}}(T) = p_1 \cdot p_2(CC) \cdots p_{k}(CC^{k-1}) \cdot p_{\text{later}}(CC^k)^{T-k}
  \]
  Observe carefully when extra memory depth turns a strategy from nice to nasty (e.g., `Llama 3.3 70B`: `1.0` at `m1` -> `0.033` at `m2` -> `0.0` at `m3`).

## 3. Equilibrium & Evolutionary Concepts Used in This Series

- **Press–Dyson Zero-Determinant (ZD) Relations:** Determinant formula forcing linear payoff relationships \(s_X - s_Y\) or extortion/generous frontiers via memory-1 4-vector parameterization.
- **Best-Reply & Nash Exploitability Gap (`scripts/article3_newer_llms/nash/`):** Against a focal strategy embedded in a tournament field, measure the payoff gain \(\Delta_{\text{Nash}} \ge 0\) achievable by an optimal best-reply automaton over its own tournament score. Note how over-retaliatory rules (`GRIM`, high-grudge memory-2 rules) lose points both to noise and to exploitative probes.
- **Self-Scoring Equilibrium (SSE, arXiv `1904.00973`):** Evolutionary stability / fixation under Moran or Fermi selection across finite/infinite population replicator dynamics. Verify exact SSE assumptions (pairwise invasion fitness vs tournament average rank) before claiming equivalence.

## 4. Verification Discipline

- Always check `studies/STUDIES_INDEX.md` before citing Knight et al. (`2510.15438`), Pal et al. (`2601.09849`), Glynatsi et al. (`2402.02437`), SSE (`1904.00973`), `2001.05911`, `2610.17444`, or Axelrod (1980).
- Run heavy matrix/Nash computations on `boo-big` (`~/.local/share/axelrod-probe-venv/bin/python`) or `boo-smol`, never locally on the MacBook Pro unless explicitly approved.
- Never extrapolate uncomputed equilibrium gaps; distinguish empirical tournament mean rank, cooperation rate, and exact Markov best-reply results clearly.

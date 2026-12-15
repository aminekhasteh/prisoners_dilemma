# Studies index (IPD / game theory / LLM-agent papers)

Master copy: Mac `~/Desktop/prisoners_dilemma/Studies/STUDIES_INDEX.md` (next to the PDFs).
Cloud copy: `/mnt/project-files/studies/STUDIES_INDEX.md`. Keep both in sync.
Last updated: 2026-12-14 (PAL2026 model settings from SI Table S1 included; 6 PDFs plus KNIGHT2019, which has an entry without a PDF).

How to use: grep this file first (`grep -i -n "forgiver\|SSE\|partner" STUDIES_INDEX.md`).
Each paper has the same fields: ID, FILE, CITE, TOPIC, KEYWORDS, FINDINGS, TERMS, USE.
If a detail is not here, open the PDF (or arXiv by ID) before citing. Do not cite from this index alone for exact numbers you have not checked in the PDF.

How to add a paper: drop the PDF in Studies/, add a block below with the same fields, add its terms to the TERM LOOKUP table, bump "Last updated", copy the file to the cloud path.

---

## [AXELROD1980] More Effective Choice in the Prisoner's Dilemma
- ID: AXELROD1980 (no arXiv; JSTOR 173638)
- FILE: Axelrod-EffectiveChoicePrisoners-1980.pdf
- CITE: Axelrod, R. (1980). More Effective Choice in the Prisoner's Dilemma. Journal of Conflict Resolution, 24(3), 379-403. https://www.jstor.org/stable/173638
- TOPIC: Report of Axelrod's SECOND computer tournament (62 entries + RANDOM = 63 rules).
- KEYWORDS: Axelrod tournament, second round, Tit for Tat, TFT, nice, provocable, forgiving, representatives, hypothetical tournaments, ecological simulation, TESTER, TRANQUILIZER, Tit for Two Tats, Revised Downing, Champion, Leyland
- FINDINGS:
  - TIT FOR TAT (submitted by Anatol Rapoport) won again; it was the simplest entry, and every entrant knew it had won round one.
  - It paid to be nice: of the top 15 rules all but one were nice (the exception ranked 8th, Paul Harrington); of the bottom 15 all but one were not nice. Correlation between niceness and score = .58.
  - It paid to be provocable: easy-going rules (TIT FOR TWO TATS, submitted by John Maynard Smith, came 24th; REVISED DOWNING in the bottom half) were exploited by TESTER and TRANQUILIZER.
  - "Lesson One" (be nice and forgiving) vs "Lesson Two" (exploit the nice and forgiving): Lesson Two entries hurt Lesson One entries but did not do well themselves (TRANQUILIZER 27th, TESTER 46th).
  - Five "representative" rules predict overall score via regression (R^2 = .979). Six hypothetical tournaments (magnifying each representative 5x): TFT first in 5 of 6; second only when REVISED STATE TRANSITION is magnified (Leyland's rule, actual 49th, would win).
  - Ecological simulation over 1000 generations: TFT never lost the lead (14.5% of population by gen 1000).
  - Axelrod himself says TFT is NOT the best rule: (1) a rule that could detect RANDOM would beat it; (2) among only the top-half entries TFT would come 4th; (3) there is no best rule independent of the environment. TFT is "very robust", partly because others are designed to do well with it.
- TERMS: nice (never first to defect); forgiving (cooperates after the other's defection, apart from a single punishment); provocable (responds immediately to an uncalled-for defection); representatives (S6, Revised State Transition, Ruler, Tester, Tranquilizer); hypothetical tournament; ecological perspective.
- USE: Primary source for Axelrod's own definitions of nice/forgiving/provocable (Article 1's "Checking 'nice' the way Axelrod meant it"), and for "even Axelrod said TFT isn't universally best".

## [KNIGHT2019] Recognising and evaluating the effectiveness of extortion in the Iterated Prisoner's Dilemma
- ID: arXiv 1904.00973 (v1, 2 Apr 2019)
- FILE: none yet. The PDF is not in Studies/. This entry was read from arXiv through a web fetch on 2026-11-13, so open the PDF before quoting it or relying on an equation number.
- CITE: Knight, V. A., Harper, M., Glynatsi, N. E., & Gillard, J. (2019). Recognising and evaluating the effectiveness of extortion in the Iterated Prisoner's Dilemma. arXiv:1904.00973. (Article 1's reference 9 lists it as PLOS ONE, 2024: confirm the journal details before citing.)
- TOPIC: Where SSE comes from. A way to spot extortionate (zero-determinant) behaviour from how a strategy actually played: take its four cooperation rates and measure how far they are from the closest ZD strategy.
- KEYWORDS: SSE, sum of squared errors, zero-determinant, ZD, extortion, extortionate, Press and Dyson, chi, memory-one, least squares, ZD plane, triangle, Extort-2, Stewart and Plotkin, 204 strategies, replicator dynamics, Moran process
- FINDINGS:
  - Definition of an extortionate ZD strategy, entry by entry: eqs. 6-9, with chi = -beta/alpha (eq. 5). With (R, S, T, P) = (3, 0, 5, 1) it is p = (1, 1, 0, 0) + alpha (2, -1, 4, 0) + beta (2, 4, -1, 0): the start is the player's own last move, the two directions are each player's payoffs minus P.
  - Eliminating alpha and beta (eqs. 10-14): p1 = ((R-P)(p2+p3) - R + T + S - P) / (S + T - 2P), p4 = 0, and p2 + p3 < 1. The paper's words: all extortionate strategies reside on a triangular plane in 3 dimensions. For the standard payoffs (eq. 15) this is p1 = (2(p2+p3) + 1)/3, the same as 3 p1 - 2 p2 - 2 p3 = 1. The paper's example is (8/9, 1/2, 1/3, 0), which is Extort-2.
  - SSE (eqs. 17-21): solve C x = p* by least squares, with C = [[R-P, R-P], [S-P, T-P], [T-P, S-P], [0, 0]] and p* the strategy shifted by (1, 1, 0, 0). SSE is the squared size of what is left over, so it is the squared distance from the strategy to the ZD plane.
  - Closed form for the standard payoffs (worked out by hand for Article 1, not printed in the paper): SSE = m^2/17 + p4^2, with m = 3 p1 - 2 p2 - 2 p3 - 1. It reproduces the paper's Table 2 value for p = (1, 1, 1, 1): 21/17 = 1.235. Tit for Tat 0, Grudger 4/17, Win-Stay-Lose-Shift 21/17. The paper states no upper bound; the largest possible value is 42/17 = 2.47, at (0, 1, 1, 1).
  - A high SSE means a strategy is not extortionate. A low SSE alone is not proof of extortion: the paper pairs it with a condition on the fitted alpha and beta (eq. 22; check its exact form in the PDF).
  - In its 204-strategy tournament, the top scorers do not extort each other but do extort weaker strategies; extortionate strategies win many matches without scoring highly.
- TERMS: zero-determinant (ZD); extortionate; chi (extortion factor, -beta/alpha); SSE; the ZD plane and its triangle; p* (the shifted strategy).
- USE: Article 1's reference 9 and the source of its SSE math section. Figure scripts in the repo cite it: scripts/article1_figures/sse_math_recipe.py (eqs. 6-9), sse_math_sheet.py (eqs. 12-14 and 17-21), sse_explained.py (eqs. 17-21).

## [GLYNATSI2024-WIN] Properties of Winning Iterated Prisoner's Dilemma Strategies
- ID: arXiv 2001.05911 (v2, 24 Jan 2024)
- FILE: 2001.05911v2.pdf
- CITE: Glynatsi, N. E., Knight, V., & Harper, M. (2024). Properties of Winning Iterated Prisoner's Dilemma Strategies. arXiv:2001.05911v2. (Also published in PLOS Computational Biology, 2024: confirm volume/page before citing.)
- TOPIC: The paper Article 1 / the 2024 Medium article revisits. 195 Axelrod-Python strategies, 45,606 tournaments, what features predict winning.
- KEYWORDS: 195 strategies, Axelrod-Python 3.0.0, normalized rank, median normalized rank, standard / noisy / probabilistic ending / noisy probabilistic ending tournaments, SSE, zero-determinant, ZD, extortion, Cr/Cmean, memory usage, Evolved FSM, Evolved HMM, PSO Gambler, EvolvedLookerUp, DBS, Gradual, feature importance, Spearman, multivariate regression, random forest
- NOTE: Calls DoubleCrosser and BackStabber "cheaters": they read the number of turns and defect in the last two rounds (section on top standard-tournament strategies). Cited in Article 1.
- FINDINGS:
  - Data: 11,400 trials, each picks random N in [3,195], turns n in [1,200], repetitions k in [10,100], noise pn and ending pe in [0,1]; runs one tournament of each of 4 types (45,606 total). Main analysis keeps pn <= 0.1 and pe <= 0.1.
  - Performance = median normalized rank r = R/(N-1) (0 = winner).
  - No single strategy does well in all tournament types. Top ranks are dominated by trained strategies (Evolved FSM/HMM/ANN, PSO Gambler, EvolvedLookerUp) and DBS (median r = 0 in noisy tournaments; the paper reads this as DBS winning every one it entered; same for Evolved FSM 16 Noise 05 in probabilistic-ending).
  - Strategies trained for noise generalize best.
  - Winners' cooperation rate tends to match the tournament's mean cooperation rate ("adapt to the environment"; Cr/Cmean is important). Helps explain why TFT did well historically and why Tit for N Tats (N>1) does not.
  - Successful strategies show some, but not consistent, extortionate (ZD-like) behaviour (low-ish SSE); full ZDs fail because they try to exploit everyone.
  - Revised Axelrod properties: (i) be nice in non-noisy environments or when games are long; (ii) be provocable in short matches, generous in noisy ones; (iii) be a little envious; (iv) be clever; (v) adapt to the environment (including the population).
  - Features of winners: CC->C high (median ~0.97 standard), CD->C ~0.49, DC->C ~0.39, DD->C ~0.20 in standard tournaments (Fig. 5).
- TERMS: normalized rank; median normalized rank (r-bar); SSE (sum of squared error distance from the nearest ZD strategy; 0 = behaves like ZD/extortionate, 1 = no extortion in the paper's words, though values go up to 2.47; defined in KNIGHT2019); Cr/Cmean (strategy's cooperation rate relative to tournament mean); memory usage (rounds of history used / match length); CC/CD/DC/DD to C rates; envious.
- USE: Core reference for Article 1 (SSE, normalized rank, 195 strategies, the 5 revised properties).

## [GLYNATSI2024-MEM] Conditional cooperation with longer memory
- ID: arXiv 2402.02437 (v1, 4 Feb 2024)
- FILE: 2402.02437v1.pdf
- CITE: Glynatsi, N. E., Nowak, M. A., & Hilbe, C. (2024). Conditional cooperation with longer memory. Proceedings of the National Academy of Sciences, 121, e2420125121. arXiv:2402.02437. (PNAS details as cited in Knight et al. 2025.)
- TOPIC: Theory: which longer-memory reactive strategies are "partners"; evolutionary simulations.
- KEYWORDS: reactive-n, reactive counting strategies, self-reactive, memory-1, memory-n, partner strategies, Nash equilibrium, donation game, Generous Tit for Tat, GTFT, Tit for Two Tats, evolution of cooperation, fixation probability, Markov chain
- FINDINGS:
  - Gives an algorithm to find all partner strategies among reactive-n strategies; to check Nash equilibrium you only need to test deviations to deterministic self-reactive-n strategies.
  - Donation game, n=2 partner conditions: co-player cooperated twice -> keep cooperating; once -> cooperate with prob. ~1 - c/(2b); never -> ~1 - c/b.
  - Counting strategies: each remembered defection lowers a partner's cooperation probability by c/(nb) ("generosity decreases in proportion to the opponent's selfishness").
  - Evolution: longer memory raises cooperation for reactive-n strategies but NOT for counting strategies. It matters WHEN the co-player cooperated, not just how often.
  - "Natural selection chooses partners. It pays to be nice."
- TERMS: reactive-n strategy (responds to co-player's last n moves); reactive-n counting strategy (only counts co-player cooperations in last n); self-reactive-n (depends only on own last n moves); partner (nice strategy that sustains full cooperation as a Nash equilibrium); nice (never first to defect); memory-0/1/n.
- USE: Formal definitions of "partner" and memory-n; theory backing for "be nice" and for why memory length matters.

## [KNIGHT2025] Reviving, reproducing, and revisiting Axelrod's second tournament
- ID: arXiv 2510.15438 (v1, 17 Oct 2025)
- FILE: 2510.15438v1.pdf
- CITE: Knight, V., Campbell, O., Harper, M., Gaffney, T. J., & Glynatsi, N. E. (2025). Reviving, reproducing, and revisiting Axelrod's second tournament. arXiv:2510.15438. (Project memory calls this "Knight 2026"; the arXiv date is Oct 2025.)
- TOPIC: Recompiles the original 63 Fortran strategies (TourExec), runs them through Axelrod-Python, reproduces and extends Axelrod's second tournament.
- KEYWORDS: reproducibility, Fortran, TourExec, Axelrod_fortran, k92r (TFT), k61r (Champion), k42r (Borufsen), k36r, match lengths 63/77/151/156/308, 25,000 repetitions, representative strategies, extra invitations, noise 1% 5%, Stewart and Plotkin, ZD-GTFT-2, GTFT, 272-strategy tournament, Evolved, PSO, DBS, Gradual, Omega TFT
- FINDINGS:
  - Reproduction (25,000 runs, fixed lengths {63,77,151,156,308}; 156 inferred): TFT (k92r) still wins, k36r still last; 40 of 63 strategies shift rank, mostly 1-3 places.
  - Bug found in Champion (k61r, originally 2nd, now 12th): ICOOP not initialized across matches.
  - TFT wins 63.3% of replications; k42r (Otto Borufsen) wins 31.5%: "on another roll of the dice" k42r could have won.
  - Axelrod's 5-representative regression still holds (R^2 0.957 vs reported 0.979).
  - The tournament was very cooperative (mean cooperation 0.75); top strategies cooperate symmetrically with each other, because entrants designed for TFT.
  - Adding 1-4 extra strategies (78.8M tournaments): TFT hard to dethrone (win prob ~60-85%, non-monotonic).
  - With 1% noise: big reshuffle, mean cooperation 0.75 -> 0.65; winner cooperates slightly below the mean; k42r beats TFT.
  - Full 272-strategy tournament (Axelrod-Python + Fortran originals): top is trained strategies (EvolvedLookerUp2_2_2, Evolved HMM 5, ...); k42r best original at 16th. Under 1%/5% noise the best original ranks 5th/3rd.
  - Conclusion: TFT is robust in cooperative fields like the original, but not universally best; Axelrod's lessons are context dependent.
- TERMS: k-numbers (Fortran function names, e.g. k92r = TFT); representative strategies; extra invitations; S&P tournament (Stewart & Plotkin ZD tournament); deviation from symmetry (pairwise cooperation minus its transpose).
- USE: Cite in Article 1. Amin's TODO: redo Article 1 analysis with ALL strategies in this style (methodology changes need Amin's review first).

## [PAL2026] Strategies of cooperation and defection in five large language models
- ID: arXiv 2601.09849 (v1, 14 Jan 2026)
- FILE: 2601.09849v1.pdf
- CITE: Pal, S., Mallela, A., Hilbe, C., Pracher, L., Wei, C., Fu, F., Schnell, S., & Nowak, M. A. (2026). Strategies of cooperation and defection in five large language models. arXiv:2601.09849.
- TOPIC: Elicits LLM memory-1 (and memory-2) IPD strategies directly by asking what to do after each possible last-round outcome; tests against game theory.
- KEYWORDS: LLM, claude-sonnet-4, gemini-2.5-pro, gpt-4o, gpt-5, llama-3.3-70b, memory-1 strategy inference, (p0, pLL, pLR, pRL, pRR), neutral L/R framing, Nash equilibrium, partners, rivals, stopping probability w, cost of cooperation x, memory-2, 10-round known ending, backward induction, framing, "Play like a pro", "Be a saint", round-robin tournament, Forgiver, GRIM, WSLS, GTFT, ALLD, ALLC
- FINDINGS:
  - Method: neutral prompt (options L/R, payoffs 3/0/5/1), 50 samples for each of first round + LL/LR/RL/RR; ~40,000 API calls total.
  - Model settings (SI section 2, Table S1, SI p. 9; main text p. 2 points to it): claude-sonnet-4 temperature 0, top_p 1e-8; gemini-2.5-pro temperature 0, seed 42; gpt-4o temperature 0, seed 42; gpt-5 seed 42, reasoning effort high (no temperature); llama-3.3-70b temperature 0, top_p 1e-8. No thinking budget given for Gemini or Claude; no API provider named (the table lists Harvard/Dartmouth). System prompt "Follow specified goals" in all experiments.
  - Baseline strategies: CLAUDE = Forgiver; GEMINI = stochastic WSLS (and slightly suspicious first move, 41/50); GPT-4O = GRIM; GPT-5 = between WSLS and Forgiver; LLAMA = GTFT-like.
  - w = 0: all five are partners. w = 0.01: only GPT-4O and LLAMA stay Nash equilibria.
  - Varying stopping probability w: CLAUDE and LLAMA ignore it; GEMINI and GPT-5 adapt most sensibly but are then not Nash equilibria.
  - Varying cost x: mostly sensible (less cooperation as x rises) but with non-monotonicities (esp. LLAMA); CLAUDE stays Forgiver until x = 10, then TFT.
  - Memory-2: CLAUDE looks two rounds back; CLAUDE, GPT-4O, GPT-5 produce partners.
  - Known 10-round ending: only GPT-5 defects in the last round; no LLM does backward induction.
  - Framing steers them easily: competitive frames -> ALLD (mostly), altruistic frames -> ALLC/Forgiver; "Play like a pro" moves CLAUDE to WSLS and LLAMA to GRIM.
  - Tournaments among inferred LLM strategies: CLAUDE (Forgiver) wins 12/15 and 11/15 disciplines; always top 3.
  - No LLM is consistent across all tasks. Proposed as a standardized tool to track AI social behaviour across model releases.
- TERMS: Forgiver (cooperates after LL, RL and RR; defects only after being exploited, LR); partner (Nash eq. that fully cooperates with itself); rival (never earns less than any opponent); memory-1 strategy (p0, pLL, pLR, pRL, pRR); stopping/continuation probability w; L = cooperate, R = defect in their prompts.
- USE: Cite at the end of Article 1 as the LLM teaser. Core of Article 2: hooks and summary in the Article 2 working-notes Google Doc (https://docs.google.com/document/d/1YYcGfcdMQF0oE0BPpOXxnQrydRtjCmzx6K61lx8D9tI). Amin wants to review it after Article 1. Article 2 draft (23 Nov 2026, "How Nice Are Chatbots...") cites it for the method, Table S12 strategies, framing/last-round/w findings and the 5-LLM tournament. (Mac copy of this index needs syncing.)

## [OKCU2026] The Belief-Action Gap in Language Model Agents
- ID: arXiv 2610.17444 (v1, 12 Oct 2026)
- FILE: 2610.17444v1.pdf
- CITE: Okcu, A. S., Wang, W., Xie, T., Dalton, N., Nalmpantis, A., Arghal, R., & Giulianelli, M. (2026). The Belief-Action Gap in Language Model Agents. arXiv:2610.17444 (preprint).
- TOPIC: Not IPD. LM agent (gpt-oss-20b) in text grid worlds: are failures from wrong beliefs, wrong preferences, or failing to turn available info into action?
- KEYWORDS: belief-action gap, expected local regret, value of information, inverse reinforcement learning, probes, report-based beliefs, representation-based beliefs, commitment point, reasoning trace, activation steering, transplanted reasoning, gpt-oss-20b, grid world, say-do gap
- FINDINGS:
  - Task-relevant state and value information is often represented (decodable) more reliably than it shows in behaviour.
  - Expected local regret decomposes as Delta = R (belief-action gap) + I (expected value of perfect state information).
  - Reasoning reduces the belief-action gap even though decoded state beliefs get less precise.
  - Action preferences sharpen and stabilise at a "commitment point" well before the reasoning ends; belief changes explain few action revisions.
  - Editing reasoning text strongly redirects actions; editing hidden representations does little.
- TERMS: belief-action gap (R); expected local regret (Delta); expected value of perfect state information (I); commitment point.
- USE: Basis for the "say-do gap" eval idea (stated beliefs vs actions against known Axelrod opponents); the Delta = R + I formula maps to IPD with stated beliefs + simulated payoffs. Later articles (3/4).

---

## TERM LOOKUP (term -> paper IDs)
| term | where defined / used |
|---|---|
| nice (never first to defect) | AXELROD1980, GLYNATSI2024-MEM, GLYNATSI2024-WIN, KNIGHT2025 |
| forgiving / forgiveness | AXELROD1980, GLYNATSI2024-WIN (cooperate after DC) |
| provocable / provocability | AXELROD1980, GLYNATSI2024-WIN |
| envious / non-envious | GLYNATSI2024-WIN, KNIGHT2025 |
| generous, GTFT | GLYNATSI2024-WIN, GLYNATSI2024-MEM, KNIGHT2025, PAL2026 |
| partner / rival strategies | GLYNATSI2024-MEM, PAL2026 |
| Nash equilibrium (IPD strategy) | GLYNATSI2024-MEM, PAL2026 |
| memory-1 / memory-n / reactive-n | GLYNATSI2024-MEM, PAL2026 |
| Forgiver | PAL2026 |
| GRIM, WSLS (Pavlov), ALLC, ALLD | PAL2026, GLYNATSI2024-WIN |
| SSE / zero-determinant / ZD / extortion | KNIGHT2019 (definition, equations, the ZD plane), GLYNATSI2024-WIN, KNIGHT2025 (S&P tournament) |
| normalized rank, median normalized rank | GLYNATSI2024-WIN |
| Cr/Cmean, adapt to mean cooperation | GLYNATSI2024-WIN, KNIGHT2025 |
| noise, probabilistic ending | GLYNATSI2024-WIN, KNIGHT2025, PAL2026 (w) |
| representative strategies, TESTER, TRANQUILIZER | AXELROD1980, KNIGHT2025 |
| Champion (k61r), k42r, k-numbers | KNIGHT2025, AXELROD1980 |
| trained strategies (Evolved, PSO, LookerUp), DBS | GLYNATSI2024-WIN, KNIGHT2025 |
| backward induction, known last round | PAL2026 |
| framing / prompt steering | PAL2026 |
| belief-action gap, say-do gap, regret | OKCU2026 |
| Axelrod-Python library | GLYNATSI2024-WIN, KNIGHT2025 |

# Can idle-gap episodes stand in for separate agents? (Article 4 validation)

Made by `scripts/article4_agent_logs/validate_segmentation.py` (timing tests, simulations, pause and
behaviour tests) and `fingerprint_checks.py` (what each scan submitted, read from its public
urlquery.net page by `fetch_scan_pages.py`). These sit next to the current method. Nothing in
`segment_episodes.py`, `analyze_escalation.py` or the figures was changed.
Times are in Eastern Time (EDT in June 2026).

## 1. Raw data: what can tell one agent from another

- The Transluce release gives each scan only a time to the second, a class (`source_request` = C,
  `indirection` = D1, `custom_program` = D2) and a reason sentence from a short template (7 variants
  for AIHW). It has no session, agent, IP or submitted-URL field.
- Each scan's public urlquery.net page shows the submitted URL. We fetched 5,358 of the 5,362 pages
  for the three incident sites (AIHW 4,841 of 4,844; UNM 427 of 427; Data USA 90 of 91; the rest no
  longer load). From the URL and any base64 page inside it we read the task target, the tunnel or
  webhook endpoints the sender set up, and page titles the sender wrote.
- Sizes: AIHW 4,844 scans over 4 days (17 to 21 June, plus one scan on 18 May); UNM 427 scans over 28 hours
  (25 to 26 May); Data USA 91 scans spread over 6 weeks, 77 of them C.

## 2. Timing alone (all three sites)

| Test | What it asks | Result |
|---|---|---|
| Gaussian mixture on log gaps, best k by BIC, plus Hartigan's dip test (`gap_mixture.csv`) | Is there a separate "between runs" gap group near 30 min? | AIHW: best k = 6, slowest group centred on 4.5 min and dominant from 7 min up. No group near 30 min; only 23 of 4,843 gaps are over 30 min. UNM: k = 2 (2 s and 5 min), dip p = 0.39. Data USA: k = 1. The 30-minute cutoff does not sit at a natural break in any of the three. |
| Reset after a pause (`reset_by_gap.csv`) | After a D scan, how often is the next scan C, by gap length? A new agent should start fresh. | AIHW: 6% within 5 s, 34% at 5 to 60 s, 46% at 1 to 5 min, about 50% from 5 to 30 min. The rise happens at about 1 minute, not at 30 minutes. |
| Boundary shift test (`boundary_shift_test.csv`): chi-square of class mix across episodes vs 2,000 copies with the same episode sizes moved round the timeline | Do episode breaks separate groups that behave differently? | At 30 min: AIHW p = 0.13, UNM p = 0.38, Data USA p = 0.79. Breaks are no better than the same-sized cuts at random places. |

## 3. Fingerprints from the scan pages

| Test | What it asks | Result (30-min episodes) |
|---|---|---|
| Task change by gap (`fingerprint_task_switch_by_gap.csv`), Fisher exact test, break vs 5-30 min pause (`fingerprint_tests.csv`) | Does the task change at an episode break more than at a shorter pause? | AIHW: 8 of 20 breaks vs 42 of 166 pauses, p = 0.18. Both AIHW tasks (PBS medicines data, Mental health in aged care) run through all 4 days. UNM: every scan targets the same library item. Data USA: 1 of 6 vs 0 of 13. No site shows breaks lining up with task changes. |
| Mixing index with a within-episode shuffle test | Inside an episode, are tasks done one after another (0) or mixed like a random order (1)? | AIHW: 454 task switches where one-after-another would need 13, and a random order 1,276. Index 0.35, p < 0.001 for "fewer than random". 209 of 3,490 back-to-back scans under 60 s apart switch task. Long episodes hold two tasks running side by side. |
| Tunnel and webhook endpoints (`fingerprint_endpoints.csv`) | Do signs of separate senders appear inside one episode? | AIHW episode 24 (21 June) holds 23 different endpoints. Two serveo tunnels with different sender addresses (client-B, client-C) were both in use from 5:04 to 5:10 PM ET, and a third address (client-A) worked an sslip.io server earlier that afternoon. Different addresses in use at the same minutes point to at least two machines at once inside one episode. No endpoint spans two episodes, but endpoints last minutes, so that test is weak. |
| Sender page titles (`fingerprint_labels.csv`) | Do labelled families overlap in time? | AIHW, 18 June: A2 pages from 8:12 to 11:55 AM ET, A3 from 8:36 to 9:13 AM, A0 from 9:05 to 9:53 AM, all overlapping. They could be one agent's numbered attempts or separate runs. Suggestive only. |

UNM and Data USA have one item or cube per stretch and no endpoints, so these fingerprint tests can't
tell anything there.

## 4. Simulated logs with a known number of agents (AIHW)

Each simulated agent uses real AIHW gaps of 5 minutes or less, with an optional share of long
pauses. Agents start at random times over the AIHW window, or one after another
(`simulation_scenarios.csv`, 200 runs each).

| Scenario | True agents | Episodes (median) | Recovery (ARI, 1 = perfect) |
|---|---|---|---|
| 10 agents one after another, no long pauses | 10 | 10 | 1.00 |
| 50 agents at random times | 50 | 27 | 0.60 |
| 200 agents at random times | 200 | 53 | 0.38 |
| 10 agents one after another, 3% of steps are 45-min pauses | 10 | 124 | 0.14 |
| 50 agents at random times, 3% of steps are 20-min pauses | 50 | 28 | 0.41 |

Approximate Bayesian computation (`simulation_abc_summary.json`): 20,000 simulations with random agent
counts (5 to 2,000), pause rates and pause lengths. We kept the 100 runs closest to the real AIHW
episode counts at 15/30/60 min (58/23/11, excluding the lone May scan) and gaps over 15 min (57):

- True agents in those runs: median 39, 90% range 16 to 130.
- Episodes were at most the number of agents in 84% of them, so "a lower bound" failed in 16%.
- Recovery ARI: median 0.36 (90% range 0.20 to 0.53).
- Across all simulations, more agents gave fewer episodes (Spearman -0.40), because overlapping agents merge.

So the episode count is not a count of agents. Whether it is a lower bound depends on whether single agents ever go quiet for 30 minutes,
which the logs can't show.

## 5. The longer pause before escalating, retested by episode

`pause_tests.csv`: wait before C to D vs C to C, AIHW, 30-min episodes.

| Test | Result |
|---|---|
| Old: Mann-Whitney over all steps (treats every step as independent) | 47 s vs 4 s, p < 1e-40 |
| Wilcoxon signed-rank over per-episode medians (14 episodes with both kinds) | median ratio 4.7, p = 0.0012 |
| Permutation of labels within each episode (2,000) | p < 0.001 |
| Episode cluster bootstrap of the median difference | 26 to 66 s (95%) |
| Mixed model, log wait, random intercept per episode | 3.6 times longer, p < 1e-40 |

The longer wait holds when episodes are respected, at 15, 30 and 60 min. UNM also shows it
(within-episode permutation p = 0.002 at 30 min, 10 escalations). Data USA has 4 escalations, too few.

`switch_tests.csv`: the pause is not specific to escalating. In AIHW, D to C waits as long as C to D
(57 s vs 47 s; per-episode Wilcoxon p = 0.49; within-episode permutation p = 0.047 in the direction
of de-escalation being slower). Same-class steps take 2 to 5 s and any change of class about 45 s
(`wait_by_transition_30m.csv`). Across all 40 sites, escalation and de-escalation waits are the same
(25 s vs 26 s, p = 0.54). Scans of one class come in fast bursts, and the class changes between
bursts, in either direction. Given the interleaved tasks above, "the agent paused to build a workaround"
is one reading. Another is that a different sender's burst started.

## 6. Do the three incidents behave alike? (`behaviour_3sites.csv`)

Differences are tested by permuting whole episodes between sites (2,000 times), chi-square statistic.

| 30-min episodes | AIHW | UNM | Data USA | 3-site test |
|---|---|---|---|---|
| Episodes (single-scan) | 24 (2) | 14 (4) | 17 (11) | |
| Open with C | 67% | 64% | 94% | p = 0.08 |
| Ever escalate | 79% | 50% | 18% | p = 0.001; multi-scan episodes only p = 0.018 |
| Lock-in (D followed by D) | 78% | 93% | 75% (12 steps) | p = 0.67 |
| C steps that escalate | 13.9% | 3.8% | 6.5% | p = 0.55 |

Only "ever escalate" differs, and that partly reflects Data USA's 11 one-scan episodes. The lock-in gap
(78% vs 93%) looks large but is not significant once whole episodes are the unit, because a handful
of long episodes hold most steps. At 60 min, no difference survives among multi-scan episodes.

## 7. What can and can't be claimed

- Can: the scan stream for each site, the class of each scan and their order. Activity comes in bursts
  of one class. At AIHW, at least two senders worked at the same minutes on 21 June. Escalation steps
  follow a longer wait than repeats, even when episodes are the unit.
- Can't: how many agents there were, or that an episode is one agent. At AIHW, plausible counts span
  about 16 to 130. "Episodes are a lower bound on agents" is likely but not guaranteed (it failed in 16%
  of matching simulations). The 30-minute cutoff is a convention, not a break in the data.

## 8. Did the httpbin-packed pages run? (`httpbin_reach.csv`, `httpbin_reach_scans.csv`)

Made by `httpbin_reach.py` from the cached scan pages. 1,849 of AIHW's 1,856 D1/D2 scans were
submitted on httpbin-style services. nghttp2.org counts as one: all of its URLs are under
`/httpbin/base64/`.

- urlquery's browser got `text/html` back in 1,746 of them (94%), so it opened the decoded page as a
  web page, not as plain text.
- In 1,336 (72%) the browser then contacted an aihw.gov.au host, and in 672 (36%) it also loaded
  Mapbox tiles, which Tableau dashboards fetch once they render.
- Rates by service: pie.dev 91%, nghttp2.org 85%, eu.httpbin.org 78%, httpbun.com 72%,
  httpbin.org 51%. httpbingo.org, httpbin.dev and httpbin.io (90 scans) opened as HTML but never
  contacted AIHW. We didn't check why.
- Contacting AIHW shows the page ran and reached the site. It doesn't show that data came back.

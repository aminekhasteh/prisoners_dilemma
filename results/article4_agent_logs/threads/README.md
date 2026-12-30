# Article 4 with fingerprint-based activity threads (new method, next to the old one)

Made by `scripts/article4_agent_logs/activity_threads.py` (5,000 shuffles per test, about 3 minutes).
Amin asked for all six method changes on 28 Dec 2026. The old 30-minute results are kept in each
table under `unit_type = burst` (the old "episodes", renamed bursts), so the two can be compared.

## The new unit

**Activity thread** = scans on one site that asked for the same task, split where that task's own
stream goes quiet for more than 15, 30 or 60 minutes. The task comes from the submitted URL and any
base64 page inside it (AIHW: PBS medicines data or Mental health in aged care; UNM: library item;
Data USA: data cube). So a direct fetch, a proxy fetch and a script for the same task share a
thread. Tunnels and scripts were not used for grouping, because only D1/D2 scans have them, which
would push lock-in up by construction. A thread is still not an agent: several senders on one task
can share it.

## 1. How many scans can be fingerprinted (`coverage.csv`)

| Site | Scans | Task read | C / D1 / D2 with task |
|---|---|---|---|
| AIHW | 4,844 | 4,530 (93.5%) | 91% / 99.6% / 90% |
| UNM | 427 | 409 (95.8%) | 93% / 100% / 100% |
| Data USA | 91 | 67 (73.6%) | 71% / 1 of 3 / 100% |

That is enough for threads at AIHW and UNM. Data USA is described only.

## 2. Old bursts vs new threads, 30 minutes (`thread_metrics.csv`)

| | AIHW bursts | AIHW threads | UNM bursts | UNM threads | Data USA threads |
|---|---|---|---|---|---|
| Units (one-scan) | 24 (2) | 55 (10) | 14 (4) | 14 (4) | 14 (8) |
| Open with C | 67% | 69% | 64% | 64% | 100% |
| Ever escalate | 79% | 58% | 50% | 50% | 14% |
| Lock-in (D then D) | 77.6% | 82.1% | 92.6% | 93.3% | 9 of 11 |
| D steps back to C | 22% | 18% | 7% | 7% | 2 of 11 |
| C steps that escalate | 13.9% | 12.0% | 3.8% | 3.7% | 7% |

At AIHW, splitting by task more than doubles the units. The share that ever escalate drops from 79%
to 58%, because many PBS-only and MH-only stretches never left C. At 15/30/60 min, AIHW threads
escalate 58% / 58% / 67% (bursts 64% / 79% / 67%). UNM barely changes, because it had one task.

## 3. Is lock-in more than chance? (`lockin_tests.csv`)

Lock-in = share of D1/D2 scans followed by another D1/D2 scan in the same unit. Two shuffle tests:
**A** shuffles classes inside each unit (keeps its mix), and **B** shuffles only inside each unit's
1-hour windows (also keeps slow changes in the mix). Each test was run on all steps, and on steps
more than 60 s apart, so fast same-class bursts don't drive it. Holm correction across the 16 primary
tests (30 min, all scans).

| 30 min | Steps | Observed | Chance A | Holm p | Chance B | Holm p |
|---|---|---|---|---|---|---|
| AIHW threads | all (1,793 from D) | 82.1% (95% CI 74.8 to 87.0) | 52.5% | 0.003 | 63.3% | 0.003 |
| AIHW threads | > 60 s apart (463) | 62.4% | 53.2% | 0.003 | 60.7% | 0.85 |
| AIHW bursts | all | 77.6% | 46.3% | 0.003 | 57.4% | 0.003 |
| AIHW bursts | > 60 s apart | 53.2% | 43.8% | 0.003 | 53.0% | 1.0 |
| UNM threads | all (149) | 93.3% | 74.6% | 0.003 | 79.8% | 0.003 |
| UNM threads | > 60 s apart (20) | 65.0% | 66.3% | 1.0 | 76.9% | 1.0 |

Lock-in is real at the level of the stream, but it comes from two things: fast runs of the same
class within a minute (one script or batch firing many scans), and the mix shifting from hour to
hour. Once scans are more than a minute apart, the chance that a D is followed by a D is what that
hour's mix predicts. Results are the same at 15 and 60 minutes, and with linked direct fetches only
(sensitivity family, Holm across 48 tests).

## 4. Direct fetches linked to automation (`C_filter = linked`)

A direct fetch counts as linked when its URL itself shows an automated sender: a cache-buster,
nonce, run tag or dashboard filter parameter, or a host that is not the target site (proxy,
shortener, tunnel, test page). AIHW 1,695 of 2,988 C (57%), UNM 35 of 274 (13%), Data USA 45 of 77.

- AIHW threads, linked only: 60 threads, 58% open with C, 68% ever escalate, lock-in 86.6%. Beyond
  60 s: 70.4% vs 69.0% within-hour chance (Holm p = 1.0). Same story as with all scans.
- UNM, linked only: most UNM direct fetches are plain item addresses, so dropping them leaves mostly
  D scans (open with C 11%, lock-in 98.6%). UNM opening and escalation numbers therefore depend on
  whether plain direct fetches count as agent activity, which the data can't settle.

## 5. Pause before escalating, inside threads (`pause_tests_threads.csv`)

AIHW, 30 min: C to D waits 70 s, C to C 4 s (within-thread permutation p = 0.0002; Wilcoxon over
18 threads p = 0.006; Holm p = 0.001). D to C waits 72 s, the same as C to D (p = 0.71). UNM:
C to D 158 s vs 2 s (p = 0.001, 9 steps), D to C 204 s, no different (p = 0.92). As before, the wait
comes with any change of class, not escalation in particular.

## 6. Do the sites differ? (`site_comparison_threads.csv`)

Whole threads permuted between sites, Holm within each cutoff. With threads, no difference survives:
at 30 min AIHW vs UNM opening C p = 1.0, ever escalate p = 0.48, lock-in p = 0.33. The
earlier "ever escalate" difference with bursts (p = 0.001) came from how bursts were cut.

## 7. The other sites (`lockin_all_sites.csv`)

No scan pages were fetched for the other 37 sites, so their numbers stay burst-based. Whole-stream
lock-in could be tested for 16 sites with at least 10 steps from D. All 16 are above a
whole-stream shuffle (Holm p = 0.003). On steps more than 60 s apart against a within-hour shuffle,
only UNCTAD stays above chance (63.7% vs 57.1%, Holm p = 0.002). Thrill Data (p = 0.08) and Mapillary
(p = 0.08) are borderline, and the rest are at chance.

What can stay for the other 37 sites: scan counts, class shares, gap distributions, and burst counts
as a description of activity. What can't: anything per agent, and lock-in read as "an agent
stays in workaround mode".

# Chapter 48. Final Preparation Roadmap

**Tier:** ★ Core · **Tracks:** S, M, L · **Study time:** 1 hour, then the last two weeks · **Prerequisites:** Chapters 2, 3 and 47

The last two weeks are for repair, not coverage.

**Learning objectives**

- Turn self-ratings and mock scores into a verdict and three areas to repair.
- Follow a fixed routine for the last 48 hours and interview day.
- Keep a 45- or 60-minute round on phase timings, with an exit test for each phase.
- Write post-interview notes that feed the practice log.

## 48.1 The last two weeks: weak-area repair

Rate eleven track-weighted areas (`WEIGHTS` in `chapters/ch48_final_roadmap/solutions/ex03_readiness.py`) 0–4:
0 never studied, 1 recognise it, 2 solve with hints, 3 solve alone in time, 4 explain trade-offs
and teach it. Readiness = 70 % self-rating + 30 % the mean of your
last two mock totals (capped at 70 with no mocks). READY ≥ 80, ALMOST ≥ 65, but any weight-3+ area
rated ≤ 1 caps it at ALMOST. Repairs are ranked by **points lost**, `weight × (4 − rating)`:

```python
lost = [(w[a] * (4 - ratings[a]), a) for a in AREAS if w[a] * (4 - ratings[a]) > 0]
lost.sort(key=lambda t: (-t[0], t[1]))
```

Candidate A (track S, mocks 62 and 71):

```text
  self-assessment :  70.5
  mock evidence   :  66.5
  readiness       :  69.3 -> ALMOST
  gate            : critical gap in techniques
  repair techniques         (-9 pts) chapters [18, 19, 20, 21]
  repair trees_graphs       (-8 pts) chapters [14, 15, 16, 17]
  repair concurrency        (-4 pts) chapters [27, 28]
```

`trees_graphs` (rated 2, weight 4) loses almost as much as `techniques` (rated 1, weight 3).

| Days | Repair |
|---|---|
| 1–5 | Weakest area: summary card, then 2 problems a day from its chapters |
| 6–9 | Second and third areas, same routine |
| 10 | Full timed mock, scored on the §47.3 rubric |
| 11–12 | Drill the two weakest rubric criteria (→ §47.5) |
| Daily | Up to 3 spaced reviews (→ §3.4); overdue ones roll forward |

## 48.2 Final 48 hours checklist

- [ ] No new topics. Revise summary cards, gotchas and the complexity table.
- [ ] Re-solve two or three solved problems.
- [ ] Say the clarifying questions (§2.2) aloud once.
- [ ] Confirm time zone, format, link or address, and whether AI is allowed.
- [ ] Virtual: test camera, mic, screen share, editor. Onsite: route, ID, host.
- [ ] Prepare two questions to ask. Sleep at your usual time.

## 48.3 Interview-day routine

| When | Do |
|---|---|
| T−3h | Eat, drink water, one warm-up problem you have already solved |
| T−30m | Blank editor, pen and paper, notifications off, charger plugged in |
| T−15m | Onsite: check in |
| T−5m | Breathe; first line ready: restate the problem |
| In the round | §48.4 clock; stuck → §2.5; bug → §2.8 |

## 48.4 Long-form playbook revision (timings per phase)

Run the six steps (§2.1) on the §2.7 clock: 5-minute intro and close, working time split
15 / 25 / 40 / 20 %, rounded by largest remainder so the total stays exact. The planner also prints
clock times and exit tests.

| Phase | 45 min | 60 min | Revise | Behind? |
|---|---|---|---|---|
| Clarify + examples | 5 | 8 | §2.2 | State assumptions, move on |
| Brute + optimise | 9 | 12 | §2.4, §2.5 | Code the best idea; name the better one |
| Code | 14 | 20 | §2.3 | Stub helpers, finish the main path |
| Test | 7 | 10 | §2.6 | Trace one normal, one edge case |

→ repo: `chapters/ch48_final_roadmap/solutions/ex04_interview_day_checklist.py`

## 48.5 After the interview: notes and follow-ups

- **Within 1 hour:** note the problem, your questions, where the time went, any hints.
- **Within 24 hours:** a short thank-you if appropriate; log each problem honestly.
- **Before the next round:** self-score on §47.3, re-rate, rerun the scorer.

## Interviewer's view

Interviewers see your routine, not your preparation:

- **Settled start:** restatement and questions (§2.2) before typing.
- **Visible pacing:** "I'll code the O(n log n) version and describe the faster one" beats an
  unfinished sketch.
- **Testing kept:** a dry run even when time is short.
- **Calm recovery:** name the bug, fix it and re-test (§2.8).

## Exercises

Index: `chapters/ch48_final_roadmap/README.md`.

| ID | Title | Tier | Pattern |
|---|---|---|---|
| ex01 | Study-plan generator | ◆ | plans as data |
| ex02 | Spaced-repetition scheduler | ★ | grouping + dates |
| ex03 | Readiness scorer | ★ | weighted scoring + gate |
| ex04 | Interview-day checklist, phase plan | ★ | largest remainder |

## Checkpoint quiz

1. Why rank repairs by points lost, not by rating?
2. Readiness is 95, but a weight-3 area is rated 1. What is the verdict?
3. What changes in the last 48 hours?
4. Code and test minutes in a 60-minute round?
5. Why write notes within an hour?

<details>
<summary>Answers</summary>

1. Weights differ: a 2 at weight 4 loses 8 points; a 1 at weight 3 loses 9.
2. ALMOST: the gate caps it.
3. No new topics: revision, warm-ups, logistics, sleep.
4. 20 and 10: 40 % and 20 % of the 50 working minutes.
5. Details fade; notes feed the next repair plan.

</details>

## Summary card

- **Two weeks:** 70/30 self/mocks; repair top 3 areas by points lost; ≤ 3 reviews a day.
- **48 hours:** no new topics; warm-ups, logistics, sleep.
- **Day:** T−3h warm-up · T−30m set up · T−5m first sentence.
- **60 min:** 5 · 8 · 12 · 20 · 10 · 5, with an exit test per phase.
- **After:** notes within 1 h; thank-you and log within 24 h.

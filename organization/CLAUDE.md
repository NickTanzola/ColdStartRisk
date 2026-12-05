# RP2: instructions for Claude

This folder plans Paper 2 (cold-start risk forecasting for newly listed crypto assets; adopted 2026-12-04). Key files:
- `RESEARCH_DIRECTION.md`: what and why (§0 = status, evidence, open decisions, decision log)
- `Paper2_Schedule.md`: phases, gates, dates (**not yet written**; drafted in Sprint 0.3)
- `AGILE_PLAN.md`: the sprint board (current sprint, backlog, rules)
- `STANDUP_LOG.md`: daily entries, newest first
- `data_audit/`: dated data checks (listing registry from 2026-12-04)
- `banked/RoughSSM/`: the previous direction, parked to revisit after Paper 2 (see its `BANKED.md`)

Data: listing data comes from the public `data.binance.vision` archive (live `api.binance.com`/`fapi` are geo-blocked here, HTTP 451). `D:\Data` (26 mature spot pairs, read-only) is only auxiliary. Paper 1 code: `C:\Users\nickt\repos\Clocks` (never edit `Desktop\Clocks`, which is a stale copy). New code goes in `C:\Users\nickt\repos\ColdStartRisk`.

## When the user says "standup" (or starts a session without a specific ask)
1. Read `AGILE_PLAN.md` (current sprint) and the latest `STANDUP_LOG.md` entries.
2. Ask the three questions briefly: done since last time, plan for today, blockers. Pre-fill what you can infer.
3. Propose **at most 3 tasks** for today from the current sprint: each 30–90 min, verb-first, with a done-check. Split any task that has been open for more than 2 sessions.
4. After the user confirms, tick off finished tasks in `AGILE_PLAN.md` and add the entry to the top of `STANDUP_LOG.md`.
5. On a sprint's last day, run the review and retro, update the sprint history table, move the next sprint to "Current sprint", and break its tasks down if it only has a goal.
6. At a gate (first one: end of Sprint 1.4, ~3 Jan; others set in `Paper2_Schedule.md`), help write the gate memo with evidence, and log the decision.

## How to work with this user
- Break work into small, concrete steps; never hand over an open-ended goal.
- Act as a rigorous colleague: push back with evidence and don't hype.
- Explain theory in plain language first, then the equations.

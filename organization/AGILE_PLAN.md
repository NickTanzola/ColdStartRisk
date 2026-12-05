# Agile Plan: Cold-Start Risk Forecasting (Paper 2)

*Created 2026-12-04, replacing the Rough SSM board (banked in `banked/RoughSSM/AGILE_PLAN.md`). `RESEARCH_DIRECTION.md` says **what** and **why**. `Paper2_Schedule.md` (to be written in Sprint 0.3) will say **when**. This file says **what to do next**.*

---

## How it works

| ritual | when | what happens | where it's recorded |
|---|---|---|---|
| **Daily standup** | Start of every work session (~5 min) | 1. What did I finish? 2. What will I do today (max 3 tasks)? 3. What's blocking me? | `STANDUP_LOG.md` |
| **Sprint** | 3–4 days | One sprint goal, one **deliverable** at the end | This file |
| **Sprint review** | Last day of the sprint | Show the deliverable: does it meet its done-check? | `STANDUP_LOG.md` |
| **Retro** | Right after the review (~5 min) | Keep / change / try next sprint | `STANDUP_LOG.md` |
| **Sprint planning** | Right after the retro | Pick the next sprint's tasks from the backlog; break them down | This file |
| **Gate** | End of a phase | Go / adjust / stop decision, with evidence | `STANDUP_LOG.md` + `RESEARCH_DIRECTION.md` §0 decision log |

**To run a standup with Claude:** open Claude Code in the RP2 folder and type **`standup`**. Claude reads this board and the log, asks the three questions, proposes today's tasks, and appends the entry.

### Task rules
- Each task takes **30–90 minutes**, starts with a **verb**, and has a **done-check** (how you know it's finished).
- If a task is still open after 2 sessions, **split it** at the next standup.
- Stuck for more than 30 minutes? Write it under *blockers* and ask; don't grind.

### Definition of Done (for every sprint deliverable)
1. The code is committed in the project repo and runs from a clean start.
2. Outputs (tables and plots) are saved in a dated results folder.
3. A **3-line summary** is in `STANDUP_LOG.md`: what was produced, what it shows, what's next.

### Time budget
- Dec 1–17 (finals): about 1 h/day, so tasks are reading and setup only
- Dec 18 – ~Jan 20: ≥5 h/day, so 3 tasks/day
- Semester (from late Jan): about 15–20 h/week (to be confirmed), so sprints become 4 days with lighter task loads

---

## Current sprint

### ▶ Sprint 0.1 · Dec 5–8 · Set up the workspace
**Goal:** a working code environment that can fetch and read one new listing's data.
**Deliverable:** a repo with a script that downloads one recent perp listing's first 7 days of aggTrades and prints basic stats, plus a confirmation that PyTorch sees the GPU.

- [ ] **Create the repo** `C:\Users\nickt\repos\ColdStartRisk` (outside OneDrive), `git init`, and add folders `src/`, `scripts/`, `results/`, `notes/`. Copy in `data_audit/2026-12-04_listing_registry/` as `data/registry/`.
  *Done when:* `git status` works and the registry CSVs are committed.
- [ ] **Check the GPU:** run `python -c "import torch; print(torch.__version__, torch.xpu.is_available())"`.
  *Done when:* the output is in `notes/env.md` (if `False`, log a blocker; CPU is fine for now).
- [ ] **Write `scripts/fetch_one_listing.py`:** pick one 2026 USDT perp from `registry_um.csv`, download its first 7 *daily* aggTrades files from `data.binance.vision`, and print: first-trade timestamp (= listing time), trades per day, buy share, min/max price.
  *Done when:* the numbers print, and day 1 has visibly more trades or wider price range than day 7 (or you note that it doesn't).

---

## Sprint backlog: Phase 0 (finals, light ~1 h/day)

### Sprint 0.2 · Dec 9–12 · Read the two closest papers
**Deliverable:** `notes/closest_work.md` answering the questions below.
- [ ] Read TMAML (arXiv 2610.04547): task setup and results. *Done when:* you can say what "cold-start" means in their setup, what they forecast, and why it isn't variance or tails.
- [ ] Read Zhang, Zhang, Cucuringu & Qian (2024), the unseen-stock experiment. *Done when:* you can say how they tested universality and why a 3-hour-old token is a different test.
- [ ] Write 5 lines: what our paper does that neither does. *Done when:* it matches §2.5 of `RESEARCH_DIRECTION.md` or you've noted where it doesn't.

### Sprint 0.3 · Dec 13–17 · Exact listing times and scope
**Deliverable:** listing registry with exact first-trade timestamps, plus a scope memo and a new `Paper2_Schedule.md`.
- [ ] Extend the registry: for each USDT perp, read the first trade from its first *daily* file. *Done when:* `listing_ts_ms` column for all 935 perps (failures listed).
- [ ] Estimate download size: first 30 days per perp listing since 2021. *Done when:* one number in GB, from file sizes in the S3 listing.
- [ ] **Scope memo** (`notes/scope.md`): resolve the open decisions in `RESEARCH_DIRECTION.md` §0 (markets, baselines kept, venue/deadline, hours). Then draft `Paper2_Schedule.md` with phases and gates. *Done when:* both files exist and the decisions are logged.

---

## Sprint backlog: Phase 0 proper (full time from Dec 18; goals only, broken down at planning)

| sprint | dates | goal | deliverable |
|---|---|---|---|
| 1.1 | Dec 18–21 | Novelty sweep + bulk download | arXiv/SSRN sweep notes; first 30 days of every perp listing on disk |
| 1.2 | Dec 22–25 | Launch vs cross-listing labels | A label column with its source, and counts per group |
| 1.3 | Dec 26–30 | Stylized facts vs listing age | RV, trade intensity, imbalance vs age τ: median + bands |
| 1.4 | Dec 31–Jan 3 | **Anchor figure + gate** | The "volatility life-cycle" figure; gate memo: is the age effect large and consistent enough to forecast? |

---

## Sprint history

| sprint | dates | deliverable | met? | note |
|---|---|---|---|---|
| (RoughSSM 0.1) | Dec 2–4 | workspace setup | n/a | not started; direction switched on Dec 4 (see decision log) |

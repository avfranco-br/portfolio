---
title: "Keeping ClickUp Read-Only in an AI-Assisted Personal Operating System"
description: "How an 8-stage Skill and a SQLite-backed TypeScript dashboard keep ClickUp read-only while handling intraday task churn and reload-safe background refreshes."
pubDate: 2026-12-02
tags:
  - "agentic-ai"
  - "enterprise-architecture"
  - "clickup"
  - "personal assistant"
  - "governance"
author: "Alexandre Franco"
slug: "clickup-pos-read-only-ai-decision-architecture"
target: tech-blog
status: approved
content_type: technical-problem-solution
claim_calibration:
  status: pass
  claims_reviewed: 12
  direct_claims: 3
  derived_claims: 3
  observed_outcomes: 3
  unsupported_claims_removed_or_reframed: 3
---

# Keeping ClickUp Read-Only in an AI-Assisted Personal Operating System

> [!NOTE]
> **Classification Level**: `PUBLIC - THOUGHT LEADERSHIP` — Alexandre Franco Enterprise Architecture Portfolio.

Between 21 and 30 November 2026, I moved my personal and company work out of five disconnected tools into ClickUp Free. Within hours of the first live pull on 30 November, my task count shifted from 39 to 37 to 42 inside a single day. That intraday churn turned the previous day's static export stale almost at once. If an AI decision assistant reasons over a stale list, or writes half-baked notes back into your tracker, your system of record stops being trustworthy.

An AI-assisted Personal Operating System stays governable under live churn when three boundaries hold together. First, ClickUp stays a strict read-only system of record. Second, the AI Skill reads live work state on every run rather than hard-coding priorities. Third, the companion dashboard commits incoming snapshots atomically beside a separate local store for notes, capacity, and decisions.

One thing to be clear about up front: I didn't hand-build the Skill or the dashboard. I designed the operating model, wrote the governing documents, and made the decisions in ClickUp. My personal AI assistant, Archie (Muse), implemented the POS Decision Framework Skill v0.1, extended the ClickUp connector with the three read-only GET commands, ran the first live weekly, daily and reassessment executions, built the Covey matrix, and built the POS dashboard — including diagnosing and fixing the refresh that initially left it empty.

## Five Scattered Tools and Why I Refused to Build Another Task App

Before this build, tasks and notes lived across Google Tasks, Google Keep, Obsidian, GitHub Projects, and Apple Notes. Moving everything into ClickUp Free fixed that split without creating custom software to maintain. I briefly considered building my own task UI, database, sync engine, and mobile capture app. I dropped that idea quickly because task capture is commodity plumbing.

ClickUp Free gave me one Workspace across five domain Spaces and a five-state lifecycle: `INBOX`, `NEXT`, `IN PROGRESS`, `AWAITING / LATER`, and `COMPLETE`. What I actually needed was not another task editor. I needed a repeatable way to decide what deserves focus this week and today, backed by a read-only audit trail.

## Separating Stable Operating Rules from Volatile ClickUp State

Prompt files rot fast when they mix enduring rules with today's task list. Archie implemented the Skill from my Blueprint and Framework, and in `skills/pos-decision-framework/SKILL.md`, lines 27 to 57 draw a hard line between stable operating principles and volatile execution state. The Skill defines an eight-stage workflow, from `Stage 01 Context Establishment` through `Stage 08 Validation and Learning`, supporting weekly, daily, and reassessment runs.

It also enforces a strict document hierarchy: the Blueprint outranks the Decision Framework, which outranks the Skill. If any governing file is missing or renamed, the Skill must stop instead of guessing rules from memory. Permanent instructions must never hard-code Goals, projects, task statuses, or temporary decisions.

Every run retrieves live ClickUp state fresh and treats the earlier `~/workspace/your_files/clickup-pos-baseline-v1/` export as a stale reference only. In `references/output-templates.md`, every material statement must also carry an explicit label: `Fact`, `User decision`, `Inference`, `Assumption`, `Recommendation`, or `Approved decision`. That labelling keeps AI guesses visibly separate from verified workspace facts and my own choices.

## What the First Live ClickUp Run Exposed

Live retrieval at 12:10 UTC on 30 November 2026 brought back 4 Goals, 6 Key Results, 5 Spaces, 13 Lists, and 39 tasks. Later that same day, the task count moved from 39 to 37 and then to 42. Worse than the churn, the underlying data was messy in ways that break naive automation.

None of the 39 tasks had an effort estimate, and 26 had no description at all. Formal hold states were missing too. Instead, pauses lived inside task comments, which hid resume signals on items such as `Deploy fine tunning`.

API behaviour added further constraints that `SKILL.md` records explicitly. Archived Lists and archived tasks are omitted from list and team queries, the folders endpoint returns empty, and the `subtasks` array is empty so parent links must come from the `parent` field. The Skill also forbids using Goal or Key Result progress percentages to rank work.

## Isolating ClickUp Snapshots from Local Continuity in pos-dashboard

Seeing those data gaps led to `pos-dashboard`. Archie built it as a TypeScript and SQLite Space with `@hatch/space-sdk`, React 19, Drizzle ORM, and Zod. The core design rule sits in `pos-dashboard/server/src/schema.ts`. ClickUp-derived snapshot tables (`pos_tasks`, `pos_goals`, `pos_key_results`, `pos_changes`, `pos_meta`) sit alongside separate local continuity tables (`notes` and `decisions`).

```mermaid
flowchart TD
  CU["ClickUp<br/>Read-only system of record"]
  COL["Collector<br/>goals · spaces · lists<br/>tasks · comments"]
  SNAP["SQLite snapshot<br/>pos_tasks · pos_goals<br/>pos_key_results · pos_changes<br/>pos_meta"]
  UI["Dashboard UI<br/>App.tsx · Widget.tsx"]
  LOCAL["Local continuity<br/>notes · decisions · capacity"]

  CU --> COL
  COL -->|"savePosSnapshot<br/>one db.batch"| SNAP
  SNAP -->|"getPosState<br/>15s poll while refreshing"| UI
  UI -->|"setCapacity · addNote<br/>addDecision"| LOCAL
  LOCAL -.->|"preserved across refreshes"| UI
```

When `savePosSnapshot` runs in `pos-dashboard/server/src/actions.ts`, it diffs incoming tasks against the prior `posTasks` rows and logs up to 80 changes in `pos_changes`. It then deletes and replaces `posTasks`, `posKeyResults`, and `posGoals`, updates `fetched_at`, and clears `refresh_started_at` inside a single `db.batch` transaction.

```ts
export const posChanges = sqliteTable("pos_changes", {
  id: integer("id").primaryKey({ autoIncrement: true }),
  fetchedAt: text("fetched_at").notNull(),
  kind: text("kind").notNull(),
  taskName: text("task_name").notNull(),
  detail: text("detail").notNull().default(""),
});

export const notes = sqliteTable("notes", {
  id: integer("id").primaryKey({ autoIncrement: true }),
  title: text("title").notNull(),
  body: text("body").notNull().default(""),
  createdAt: integer("created_at", { mode: "timestamp_ms" }).notNull().$defaultFn(() => new Date()),
});

export const decisions = sqliteTable("decisions", {
  id: integer("id").primaryKey({ autoIncrement: true }),
  title: text("title").notNull(),
  rationale: text("rationale").notNull().default(""),
  status: text("status", { enum: ["open", "decided", "superseded"] }).notNull().default("decided"),
  createdAt: integer("created_at", { mode: "timestamp_ms" }).notNull().$defaultFn(() => new Date()),
});
```

Local continuity actions (`setCapacity`, `addNote`, `deleteNote`, `addDecision`, `updateDecisionStatus`, and `deleteDecision`) write only to SQLite. Because `savePosSnapshot` never touches `notes`, `decisions`, or `capacity_hours_per_day`, my working assumptions survive every refresh without mutating ClickUp.

## Keeping Background Refreshes Safe Across Page Reloads

Initial handover of `pos-dashboard` was withheld because early refresh state lived only in client memory. If the browser reloaded during a background run, the UI lost track of whether a refresh was still underway. Fixing that required moving refresh tracking into SQLite and deriving the UI state from timestamps.

In `actions.ts`, `refreshFromClickUp` writes `refresh_started_at` to `pos_meta` before calling `ctx.agent.spawnTask` with `dedupeKey: 'pos-clickup-refresh'`. An embedded Python collector reads `goals`, `goal`, `spaces`, `lists-space`, `tasks-team`, and non-closed task `comments` into `/tmp/pos-refresh.json`. If spawning fails right away, `refreshFromClickUp` deletes `refresh_started_at`; otherwise `savePosSnapshot` clears it when the batch commits.

```ts
const fetchedAtMs = state.data?.fetchedAt ? Date.parse(state.data.fetchedAt) : NaN;
const refreshStartedMs = state.data?.refreshStartedAt ? Date.parse(state.data.refreshStartedAt) : NaN;
const refreshRunning = !isNaN(refreshStartedMs) && (isNaN(fetchedAtMs) || refreshStartedMs > fetchedAtMs);
const refreshStalled = refreshRunning && Date.now() - refreshStartedMs > 12 * 60 * 1000;
useEffect(() => {
  if (!refreshRunning || refreshStalled) return;
  const iv = setInterval(() => qc.invalidateQueries({ queryKey: ["pos-state"] }), 15000);
  return () => clearInterval(iv);
}, [refreshRunning, refreshStalled, qc]);
```

On the client, `pos-dashboard/client/src/App.tsx` polls `getPosState` every 15 seconds while a refresh is active and flags runs past 12 minutes as stalled. A type-only RPC import in `api.ts` keeps server imports out of the React bundle, while `space.json` schedules a daily cron refresh and feeds a compact `'today'` widget.

## Architectural Trade-Offs and What Remains Unproven

- **ClickUp Free over custom task software**: Choosing ClickUp avoided building commodity capture, mobile sync, and lifecycle tooling, at the cost of missing effort estimates, sparse descriptions, comment-only holds, and API exclusions on archived Lists and empty `subtasks` arrays.
- **Live retrieval over static Skill baselines**: Fetching ClickUp on every run stops stale snapshots from leaking into priority calls, though it forces Stage 01 re-establishment every time and fails closed when governing files or live data are unavailable.
- **Local SQLite continuity over ClickUp write-back**: Keeping capacity assumptions, notes, and decisions inside `pos-dashboard` shields ClickUp from tentative AI output, yet those local records stay inside the hosted Space rather than syncing across ClickUp or external apps.
- **Server markers plus a 12-minute stall heuristic**: Persisting `refresh_started_at` in `pos_meta` survives page reloads, at the price of 15-second polling and an arbitrary 12-minute timeout to surface hung runs.

During the 21 to 30 November build window, Archie ran acceptance tests `AT-01` through `AT-11`, which passed, and `AT-12` partially passed. A post-execution check in ClickUp confirmed 39 tasks and 4 Goals with no recorded mutations, and dashboard handover resumed once persisted refresh tracking landed a usable snapshot.

Three evidence gaps remain open. First, `pos-dashboard/package.json` defines `bun` `typecheck` and `build` scripts only. No automated tests or acceptance-test logs sit in the repo. Second, `/home/hatch/workspace/custom-connectors/custom.clickup/bin/clickup.py` sits outside the inspected repo. Its HTTP `GET`-only behaviour inside that script was not inspected, so read-only limits rest on `SKILL.md`, the subcommands in `actions.ts`, and agent prompt rules. Third, weekly use has not yet lasted long enough to measure focus, decision quality, or mental load.

## Where Your Own Agent Boundaries Might Break First

What I am still learning is how thin the line sits between helpful decision support and silent state drift. Keeping ClickUp read-only and storing notes in SQLite gave me a clean split between work items and working thoughts. Whether that pays off week after week still remains to be seen.

Where in your own agent-assisted workflows does live operational state mix with tentative reasoning, and which boundary would break first if your task counts shifted mid-afternoon?

## Old - New Architecture

### 1. Old state — system context

```mermaid
flowchart LR
  user([Alexandre])

  keep["Google Keep\nCapture, project notes, checklists\nand status labels"]
  tasks["Google Tasks\nBroad initiatives plus\nsome action context"]
  obsidian["Obsidian\nExisting knowledge store\nrarely used"]
  apple["Apple Notes\nUser-reported capture source"]
  github["GitHub Projects\nIdea Pipeline and CAS roadmap\nengineering delivery"]
  calendar["Google Calendar\nTime commitments"]
  agents["AI agents / skills\nNo governed shared read model"]

  user --> keep
  user --> tasks
  user --> obsidian
  user --> apple
  user --> github
  user --> calendar
  user --> agents

  keep -. "overlapping themes\nand statuses" .-> tasks
  keep -. "overlapping initiatives" .-> github
  tasks -. "no clear portfolio\ncontrol layer" .-> github
  obsidian -. "not routinely\nused" .-> agents
  github -. "partial project context" .-> agents
```

**Observed implication:** no system is the authoritative cross-project portfolio view. Capture, commitment, delivery, and reference material are mixed across applications.

### 2. Old state — component view

```mermaid
flowchart TB
  subgraph GKeep[Google Keep]
    capture["Rapid captures"]
    project_notes["Project and initiative notes"]
    checklists["Checklist actions"]
    keep_labels["NOW / NEXT / PLANNED /\nIN PROGRESS / ON-HOLD labels"]
  end

  subgraph GTasks[Google Tasks]
    planned["PLANNED list\n9 broad active entries"]
    next["NEXT list\nno active entries"]
    progress["IN PROGRESS list\nno active entries"]
  end

  subgraph GitHub[GitHub Projects]
    idea_pipeline["Ideas-to-Life Idea Pipeline\nidea to validation stages"]
    cas_roadmap["CAS Product Roadmap\ninitiatives and delivery status"]
    issues["Issues, repositories,\nbranches and pull requests"]
  end

  subgraph Other[Other sources]
    obs["Obsidian notes"]
    apple_notes["Apple Notes"]
    cal["Google Calendar"]
  end

  capture --> project_notes
  project_notes --> checklists
  checklists -. "duplicated or manually\nre-entered intent" .-> planned
  keep_labels -. "duplicate status model" .-> planned
  planned -. "broad initiatives\nwithout clear next actions" .-> next
  project_notes -. "manual linking" .-> idea_pipeline
  project_notes -. "manual linking" .-> cas_roadmap
  idea_pipeline --> issues
  cas_roadmap --> issues
  obs -. "inconsistent use" .-> project_notes
  apple_notes -. "additional capture" .-> capture
  cal -. "separate time view" .-> planned
```

### 3. New state — system context

```mermaid
flowchart LR
  user([Alexandre])
  clickup["ClickUp workspace\nHuman operating surface and\nportfolio control plane"]
  github["GitHub\nTechnical delivery source of truth"]
  calendar["Google Calendar\nTime commitments and focus blocks"]
  legacy["Keep, Tasks, Obsidian, Apple Notes\nLegacy/reference sources during transition"]
  runtime["Chief-of-Staff agent runtime\nCodex or Claude"]
  human{Human approval\nrequired}

  user -->|capture, review, decide| clickup
  clickup <-->|MCP / OAuth| runtime
  runtime -->|briefings, triage and\nrecommendations| user
  runtime -->|proposed write| human
  human -->|approved update| clickup
  clickup <-->|linked delivery context| github
  clickup <-->|calendar integration| calendar
  legacy -->|selected migration or links| clickup
```

**Design principle:** ClickUp is the single human control plane. GitHub remains authoritative for code and engineering delivery. An agent is a decision-support and workflow assistant, not an autonomous priority setter.

### 4. New state — component view

```mermaid
flowchart TB
  subgraph CU[ClickUp — control plane]
    inbox["Inbox\nAll new captures"]
    portfolio["Portfolio dashboard\nOutcomes, initiatives,\nstate, rationale, review date"]
    work["Project Lists\nTasks, milestones,\ncommitments and dependencies"]
    docs["Docs\nBriefs, decisions, research\nand working context"]
    views["This Week / Today views\nOnly approved active work"]
  end

  subgraph CoS[Personal Agent / Chief-of-Staff skill pack]
    triage["Inbox Triage\nClassify and propose destination"]
    daily["Daily Briefing\nFocus, calendar conflicts, risks"]
    weekly["Weekly Portfolio Review\nContinue, pause, stop, decide"]
    health["Project Health Review\nStale work, duplicates, blockers"]
    research["Research-to-Action\nSynthesis with confidence labels"]
  end

  github["GitHub\nProjects, issues, repositories\nand delivery evidence"]
  calendar["Google Calendar\nMeetings and focus blocks"]
  approval{Human review\nand approval}

  inbox --> triage
  triage -->|proposed classification| approval
  approval -->|approved| portfolio
  approval -->|approved| work
  portfolio --> views
  work --> views
  docs --> weekly
  portfolio --> weekly
  work --> daily
  calendar --> daily
  github --> health
  work --> health
  docs --> research
  research -->|proposed insight or action| approval
  weekly -->|recommended portfolio decision| approval
  daily -->|recommended daily focus| approval
  health -->|recommended correction| approval
  work <-->|linked issue, PR, delivery status| github
  work <-->|time block or due-date context| calendar
```

---

*© 2026 Alexandre Franco. Ideas-to-Life. All rights reserved.*

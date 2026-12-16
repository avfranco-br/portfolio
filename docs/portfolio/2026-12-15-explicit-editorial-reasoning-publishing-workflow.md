---
title: "Making Editorial Judgement Inspectable Before Any AI Draft Is Written"
date: 2026-12-15
target: portfolio
status: approved
source_repo: ideas-to-life-publishing-workflow
summary: "Separating inspectable editorial judgement from channel writing with deterministic quality and claim gates."
related_links:
  - label: "Tech Blog: Preventing AI Over-Claiming with Automated Claim-Linting"
    path: "tech-blog/posts/2026-08-07-preventing-generative-over-claiming-with-claim-linting.md"
---

# Making Editorial Judgement Inspectable Before Any AI Draft Is Written

> [!NOTE]
> **Classification Level**: `PUBLIC` — Alexandre Franco Enterprise Architecture Portfolio.

## Challenge

Most AI publishing workflows turn existing content straight into social posts. That shortcut looks fast, yet it kept letting me down. The output condensed what was already on the page. It missed why the work mattered or how it linked to what I was building.

Hiding editorial judgement inside one prompt carried a real cost. It became hard to hold a steady public thread across my thinking, live Ideas to Life experiments, and emerging products. Posts sounded neat, while rarely starting useful conversations.

I set out to split editorial selection from writing. The question was whether a reusable workflow could weigh Weekly Learnings, active experiments and products, and portfolio content before drafting a single line.

Three explicit trade-offs shaped the experiment from the start:

- I gave up one-prompt simplicity to add an inspectable reasoning stage before generation.
- I pulled context from published sources instead of manual summary files, accepting extra lookup work to cut drift and duplication.
- I optimised for long-term positioning and knowledge compounding rather than short-term engagement metrics.

## My Approach

I split the system into two layers: editorial selection and channel writing. Separating those two jobs means a weak angle gets stopped before a writer agent ever runs.

Layer 1 runs through `/editorial-select` as a seven-stage pipeline. First, four read-only analysts gather context from primary sources. `evidence-analyst` reads Weekly Learnings, `exploration-context` checks experiments and products, and `professional-context` maps portfolio themes. When code matters, `technical-context` inspects the target repository.

The orchestrator then checks `editorial-history/*.json` to filter out repeated angles. From there, `editorial-analyst` selects a content subject (`solution`, `pattern`, `problem_solution`, `process`, or `comparison`), weighs candidate angles, and calibrates claims against evidence. Thin or unoriginal ideas receive `publish: false`. Passing angles produce a versioned brief in `editorial-briefs/` and an idempotent JSON record in `editorial-history/`.

Layer 2 separates drafting by channel. `/editorial-articulation-linkedin` dispatches `linkedin-articulator`, and `/editorial-articulation-tech-blog` dispatches `technical-blog-writer`. A third path, `/portfolio-case-study`, runs `portfolio-case-study-writer` directly from repository documents rather than an editorial brief. Upstream, `/weekly-learning` can also turn raw notes into validated Weekly Learnings.

Every channel pairs `personalities/voice.md` with its own profile (`linkedin.md`, `tech-blog.md`, or `portfolio.md`). Before saving, a hybrid gate checks the draft in two steps.

First, `scripts/voice_quality_check.py` runs rule checks on each paragraph. It flags readability above Grade 12, banned phrases, AI transitions, summary pivots, missing sections, and blocked claim words. Next, `voice-qa-reviewer` checks evidence boundaries, privacy, and repeated openers. The orchestrator feeds it recent lines from `editorial-qa/used-hooks.md`, a 20-entry log managed by `scripts/opener_memory.py`. Writers get at most one revision pass. Hard failures block saving and fail CI in `.github/workflows/voice-qa.yml`.

I chose native Markdown Skills and sub-agents over an agentic framework such as LangGraph, AutoGen, CrewAI, or Google ADK (`ADR-0001`). Prompts, contracts, and stages stay as plain Markdown and JSON diffs that run locally with no framework runtime. The layout is mirrored across `.agents/` (Antigravity) and `.claude/` (Claude Code), checked by `tests/test_dual_target_parity.py`. Choosing plain files meant giving up built-in framework tracing and evaluation. I later added lightweight, non-blocking stage telemetry through `scripts/workflow_telemetry.py` and `scripts/telemetry_report.py` to track runs without framework lock-in.

## Results & Impact

Repository outputs and CI checks show the workflow running across all three channels, while external audience impact remains unmeasured:

- **Editorial selection trail**: The repository holds `23` Markdown briefs in `editorial-briefs/` paired with `23` JSON audit records in `editorial-history/`.
- **Saved outputs on disk**: The pipeline has produced `17` LinkedIn posts (`linkedin-posts/`), `10` technical blog articles (`tech-blog-posts/`), `3` portfolio case studies (`portfolio-items/`), and `1` Weekly Learning (`weekly-learnings/`).
- **Documented architecture and specs**: Nine feature specifications (`specs/001` to `specs/009`) and one decision record (`ADR-0001`) capture how the system evolved.
- **Automated quality enforcement**: Three CI workflows (`.github/workflows/voice-qa.yml`, `markdown-lint.yml`, and `architecture-diagrams.yml`) and `7` passing Python unit test modules in `tests/` enforce structure, readability, and dual-target parity.
- **Validation status**: The source experiment note (`2026-07-15`) keeps the system at `validating` rather than proven.

The workflow now makes every choice traceable on disk. Unverified claims are blocked before saving. Whether this extra step lifts reach and reply quality over time remains open.

## Visual Assets

### System Architecture

```mermaid
flowchart LR
    classDef input fill:#F1F5F9,stroke:#64748B,stroke-width:1.5px,color:#0F172A
    classDef core fill:#EEF2FF,stroke:#3F51B5,stroke-width:1.5px,color:#1E1B4B
    classDef gate fill:#FEF3C7,stroke:#D97706,stroke-width:1.5px,color:#78350F
    classDef stop fill:#FEE2E2,stroke:#DC2626,stroke-width:1.5px,color:#7F1D1D
    classDef output fill:#DCFCE7,stroke:#15803D,stroke-width:1.5px,color:#14532D

    IN["Sources<br/>Learnings, Experiments,<br/>Portfolio, Repo Docs"]:::input

    subgraph L1["1. Selection (Judgement)"]
        CTX["Context & Novelty<br/>Resolution"]:::core
        DEC{"Evidence &<br/>Novelty Gate"}:::gate
    end

    STOP["Stop<br/>(publish: false)"]:::stop
    BRIEF["Versioned<br/>Editorial Brief"]:::core

    subgraph L2["2. Channel Articulation"]
        WRT["Channel Writers<br/>LinkedIn · Tech Blog · Portfolio"]:::core
    end

    subgraph L3["3. Independent Quality Gate"]
        QA{"Deterministic +<br/>Triage QA"}:::gate
        REV["Bounded Revision<br/>(max 1 pass)"]:::core
    end

    BLK["Blocked Save<br/>(Hard Failure)"]:::stop
    OUT["Saved Artefact<br/>+ QA Report + Audit Log"]:::output

    IN --> CTX --> DEC
    DEC -->|"thin / repeated"| STOP
    DEC -->|"approved"| BRIEF --> WRT --> QA
    IN -.->|"portfolio repo"| WRT
    QA -->|"1st fail"| REV --> QA
    QA -->|"hard fail"| BLK
    QA -->|"pass"| OUT
```

This diagram shows the three-stage flow in `ideas-to-life-publishing-workflow`. Selection checks source context and past angles before writing a brief or stopping weak ideas. Channel writers then draft each format, with portfolio case studies reading repository sources directly. An independent quality gate allows at most one revision pass, then saves passing work or blocks hard failures.

## Live Demonstration

[Ideas-to-Life Publishing Workflow Showcase](https://ideas-to-life-publishing-showcase.avfranco.workers.dev/)

---

*© 2026 Alexandre Franco. Ideas-to-Life. All rights reserved.*

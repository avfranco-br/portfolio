---
title: "Opportunity-Specific Career Projections"
date: 2026-12-14
target: portfolio
status: approved
source_repo: interview-playbook-generator
summary: "Evidence-bounded career projections and interview playbooks grounded in a canonical career record and OKF graph."
related_links:
  - label: "Tech Blog: Career Projection Generator — Building an Evidence-Bounded System"
    path: "tech-blog/posts/2026-08-07-career-projection-generator-evidence-bounded-career-projection.md"
  - label: "Tech Blog: Decoupling Knowledge from Projection — A Four-Layer Architecture"
    path: "tech-blog/posts/2026-08-08-four-layer-agentic-pipeline-architecture.md"
---

# Opportunity-Specific Career Projections

> [!NOTE]
> **Classification Level**: `PUBLIC` — Alexandre Franco Enterprise Architecture Portfolio.

## Challenge

Every new role meant repeating the same manual translation exercise. I took one body of career history and portfolio notes, then reshaped it by hand for a new context. That work was slow, and it frayed right where accuracy mattered most.

The real work of role preparation sits in mapping evidence to a target role. You need to see where strong alignment exists, where gaps remain, and how to prepare credible interview stories without inventing experience. Loose AI prompting made that failure worse.

Early runs broke in three specific ways. Employment dates, formal job titles, employer links, and degrees drifted quietly from one draft to the next. Earlier target folders bled into new applications when the model read them as layout examples. ATS scoring also rewarded drafts that lifted enterprise platforms straight from a job description without supporting evidence.

I set out to test a governed workflow that separates evidence extraction, role analysis, projection, and interview coaching. That choice came with two clear boundaries. Evidence grounding takes priority over smooth persuasion, and the system stays a focused preparation tool rather than a broad recruitment product.

## My Approach

I built `interview-playbook-generator` (v0.6) as a local-first pipeline of 35 Markdown Agent Skills under `src/skills/`, deployed via `src/scripts/deploy_skills.py`. There is no custom LLM runtime service. The AI agent executes the workflow, while deterministic Python scripts in `src/scripts/` hold the boundaries.

Truth starts in `career-record.yaml`, a human-curated file covering employment, titles, dates, education, and certifications. `canonical_loader.py` reads it in under a second and fails fast if the schema breaks. Before drafting begins for any role, `canonical_selector.py` freezes the relevant facts into `out/<target-slug>/runtime/canonical-selection.yaml`.

Next, 11 skills build an Open Knowledge Format (`OKF v0.2`) graph in `out/okf/`. That chain runs from `portfolio-ingestor` and `src/scripts/ingest_portfolio.py` (which skips `quarantine/`) through to `story-engine`. It stores sources, achievements, STAR evidence cards, capabilities, executive identity, voice rules, positioning statements, and narrative libraries. Every non-heading line must carry a `[evidence]`, `[inference]`, `[recommendation]`, or `[assumption]` tag plus a source footnote.

Role analysis happens inside `out/<target-slug>/runtime/` and `out/okf/`. Skills including `opportunity-analyzer`, `archetype-classifier`, `gap-classifier`, `archetype-fit-evaluator`, `projection-strategy-generator`, and `interview-strategy-generator` map the role against evidenced capability. Before assembly, `knowledge-gaps` runs as a gate. To stop keyword stuffing, ATS vocabulary is split into `required_job_vocabulary` and `candidate_evidenced_vocabulary`. Words from a job advert cannot pose as candidate experience.

A pluggable `projection-registry` renders read-only views under `out/<target-slug>/`. These include `resume-projection` (Executive, ATS, and Recruiter formats), `cover-letter-projection`, `linkedin-projection`, `opportunity-alignment-view`, `executive-brief-view`, `upwork-proposal`, and `playbook-assembler` (for the playbook and interview cheat sheet). Formatting examples come only from fact-free synthetic templates in `templates/projections/`. Strict boundary rules block any write back to canonical records and any read across `out/<other-target-slug>/`.

Output checks run through `canonical_validator.py`, `employment_validator.py`, `projection_validator.py`, and `upwork_validator.py`, alongside `brand-validator` and `archetype-fit-validator`. Repairable drift in dates, titles, or degrees is rewritten to match canonical truth with a logged alert. Un-sanitisable claims, such as invented certifications or unevidenced platforms, halt the run with exit code 1. Finally, `market-feedback-evaluator` logs real-world outcomes in `evaluation/opportunities/`. I would revisit one early choice here. Relying on regex pattern checks kept the validators simple to build, though it misses subtler phrasing drift.

## Results & Impact

- **Automated tests (observed):** All 250 tests across 43 modules pass (`./.venv/bin/pytest -q`). They check record loading and fact freezing before a run starts. They also test conflict rules, source links, boundary rules, and rewrite steps.
- **Fast-fail loading and isolation (observed):** `canonical_loader.py` checks `career-record.yaml` in under a second (`<1s`). It reads the file without writing back and stops fast on schema errors. Two-stage checks split fixable drift from hard-fail claims. Each role writes only to its own `out/<target-slug>/` folder.
- **Workflow status (observed):** The experiment is in the **Exploring / validating** stage. I am testing it on live roles right now. Those runs test whether drafts read cleanly and trace back to real sources. They also check if the workflow holds up when reused.
- **What remains open (limitations):** The validators rely on regex rules. They do not run full AST parsing or semantic checks. Regex can miss arbitrary tool names, secondary certs, or exact school dates. It can also miss cross-folder leaks. Runs are not locked inside a hermetic sandbox. Separate folders, skill rules, and post-run checks keep roles apart.

The pipeline now gives me repeatable, traceable drafts for new roles without re-entering facts by hand. Semantic claim checks and tighter runtime isolation remain open work as live trials continue.

## Visual Assets

### System Architecture

```mermaid
flowchart LR
  CR["career-record.yaml (read-only)"] --> CL["canonical_loader.py & canonical_selector.py"]
  CL --> CS["out/[target-slug]/runtime/canonical-selection.yaml"]

  PS["Portfolio Sources (excl. quarantine/)"] --> OKF["OKF Knowledge Layer Skills (out/okf/, OKF v0.2 tagged graph)"]

  CS --> RT["Runtime & Coaching Skills (opportunity-analyzer, classifiers, evaluators, interview-strategy-generator, knowledge-gaps)"]
  OKF --> RT
  RT --> RTD["out/[target-slug]/runtime/"]

  TPL["Fact-Free Synthetic Templates (templates/projections/)"] --> PR["projection-registry"]
  CS --> PR
  OKF --> PR
  RTD --> PR

  PR --> OUT["out/[target-slug]/ views (resumes, cover letters, playbooks, briefs, proposals)"]
  OUT --> VAL["Validators (canonical_validator.py, employment_validator.py, projection_validator.py, upwork_validator.py, brand-validator)"]
  VAL -->|Repairable drift| REW["Rewrite to canonical truth + alert"]
  VAL -->|Un-sanitisable claim| FAIL["Hard-fail block (exit 1)"]

  OUT -.-> MFE["market-feedback-evaluator"]
  MFE --> EVAL["evaluation/opportunities/"]
```

Architecture of `interview-playbook-generator`, showing how canonical career facts, the OKF v0.2 knowledge graph, role-specific runtime analysis, synthetic projection templates, deterministic validators, and outcome evaluation connect.

---

*© 2026 Alexandre Franco. Ideas-to-Life. All rights reserved.*

---
title: "Giving Architecture Decisions a Traceable Path from Code to Governance"
date: 2026-12-15
target: portfolio
status: approved
source_repo: ideas-to-life-cas
summary: "Giving architecture decisions a traceable path from code evidence to governed ADRs and promoted patterns."
related_links:
  - label: "CAS Long-Form Narrative"
    path: "narratives/cas.md"
  - label: "Tech Blog: Deterministic Delta Extraction Before Semantic AI Analysis"
    path: "tech-blog/posts/2026-05-17-deterministic-delta-extraction-before-semantic-ai-analysis.md"
---

# Giving Architecture Decisions a Traceable Path from Code to Governance

> [!NOTE]
> **Classification Level**: `PUBLIC` — Alexandre Franco Enterprise Architecture Portfolio.

## Challenge

I have watched architecture packs go stale in the time it takes a team to deliver one release. The costly moment comes later, when someone asks why a service was built a particular way and the room has to rebuild the answer from memory. That gap slows change, weakens design reviews, and leaves teams guessing at impact.

Static documents describe a moment that has already passed. They rarely show whether code still matches intent, or which decision caused a boundary to exist. Teams then pay twice: once to rediscover the reasoning, and again when a change crosses a boundary nobody documented. That is a business risk because slow reviews and unclear impact delay delivery.

The question I wanted the system to answer was simple. Why is this built this way? Does the implementation match intent? I built the Continuous Architecture System (CAS) to answer both from traced evidence, rather than depend on memory or slide decks. Change impact is the next aim. The vision note states it as target scope, and that note is still a draft.

## My Approach

I put decisions at the centre. The flow moves from work and signals into patterns, then decisions, architecture, and intent. An Architecture Decision Record is the single source of truth. Automation proposes; the architect decides.

The runtime is a Python 3.13+ CLI and flow runner. It has layered config with provenance, a model gateway, and telemetry. Six governance skills sit under `src/cas_skills/`. They cover feature changes, refactoring, audits, knowledge links, diagrams, and review sync.

The control model has three habits: guardrails before code, checks during review, and correction through architecture work. Governance skills and pattern guardrails sit before a change. A deterministic linter, three-pass diff and pull request checks, and a forensic diagnostic catch drift later. Those checks feed architecture work. That work updates the evolution map, alignment engine, and intent document.

Decisions land in a separate knowledge repository. It holds ADRs, patterns, intent, and governance actions with an immutable audit trail. I kept a four-link lineage chain across five artefacts: pattern proposal, promotion recommendation, promotion decision, ADR, global pattern. Each promoted pattern traces back to a recorded decision.

The pattern lifecycle flow starts with `cas run pattern-lifecycle-flow`. It extracts patterns, groups them by scope, recommends promotion, and drafts a reference architecture. A human approval gate remains. Approval can happen through the local CLI or an external architecture review portal.

Review sync brings approved, rejected, deferred, and conditional outcomes back into local Git state. Typed manifest keys keep architecture and ADR reviews apart. Approved reference architectures feed ADRs, and accepted ADRs feed global patterns. The runtime also updates steering files, builds architecture docs, and publishes a MkDocs Material governance portal.

## Results & Impact

- **Governed decisions now sit in one place.** ADRs, patterns, intent, and governance actions share a knowledge layer. An audit trail records each governance action. The lineage path links each promoted pattern back to a recorded decision.
- **Guardrails run before and during delivery.** Six governance skills cover the lifecycle. The feature and refactor skills sit before code changes. The other four cover audits, knowledge links, diagrams, and review sync. A linter, diff and pull request checks, and a forensic diagnostic catch drift later. Seven CI workflows cover validation, architecture loops, steering sync, and portal publishing. They also run skill evals, steering projection, and public distribution.
- **The system maps its own architecture.** The CAS diagnostic wrote the root `ARCHITECTURE.md` for this repository. It marked the result `discovered` with `high` confidence on 18 November 2026. That gives the team a working example of the path it offers to other codebases.
- **Pattern promotion stays reviewable.** The lifecycle flow extracts patterns, classifies scope, recommends what to promote, and drafts a reference architecture. Human approval and external review sync stay explicit. Approved reference architectures feed ADRs. Accepted ADRs feed global patterns.
- **The codebase is substantial.** The repository holds 118 specification folders and 131 Python source files. It also has 193 test modules and 7 GitHub Actions workflows. These counts were taken on 15 December 2026.

The repository records no measured baseline for drift, review time, or onboarding.

Some parts are still early. The vision note is a draft with medium confidence. The root architecture doc records a gap. The reasoning engine is unavailable, so recommendations lack expert semantic review.

One decision I would revisit is the symlink to the separate knowledge repository. It keeps governance artefacts independent, but it adds setup work and one more path that can break on a new clone. A bootstrap step or Git submodule may be a better default.

What the work made possible is a traceable route from code evidence to governed decisions. What remains open is proving the business gain and closing the semantic review gap.

## Visual Assets

### System Architecture

```mermaid
flowchart LR
    classDef input fill:#F1F5F9,stroke:#64748B,stroke-width:1.5px,color:#0F172A
    classDef core fill:#EEF2FF,stroke:#3F51B5,stroke-width:1.5px,color:#1E1B4B
    classDef gate fill:#FEF3C7,stroke:#D97706,stroke-width:1.5px,color:#78350F
    classDef stop fill:#FEE2E2,stroke:#DC2626,stroke-width:1.5px,color:#7F1D1D
    classDef output fill:#DCFCE7,stroke:#15803D,stroke-width:1.5px,color:#14532D

    IN["Work Signals &<br/>Codebase Evidence"]:::input

    subgraph L1["1. Guardrails Before Code"]
        SK["Governance Skills &<br/>Pattern Guardrails"]:::core
    end

    subgraph L2["2. Verification & Discovery"]
        CHK{"Linter & Diff<br/>Verification"}:::gate
        DIAG["Forensic Discovery<br/>& Alignment"]:::core
    end

    STOP["Blocked or<br/>Stopped Change"]:::stop

    subgraph L3["3. Architecture Decisions"]
        AW["Architecture Work<br/>& Evolution Map"]:::core
        DEC{"Human Review &<br/>ADR Decision"}:::gate
    end

    subgraph L4["4. Governed Knowledge & Projection"]
        KNOW["Governed Knowledge<br/>ADRs · Patterns · Intent"]:::output
        REV["External Review<br/>& Decision Sync"]:::core
        PUB["Steering Docs &<br/>Governance Portal"]:::output
    end

    IN --> SK
    SK --> CHK
    CHK -->|"violation"| STOP
    CHK -->|"clean"| DIAG
    DIAG --> AW
    AW --> DEC
    DEC -->|"rejected or deferred"| STOP
    DEC -->|"approved"| KNOW
    KNOW -->|"submit"| REV
    REV -->|"review outcomes"| KNOW
    KNOW --> PUB
    PUB -.->|"feedback"| SK
```

The diagram shows how human approval gates entry into governed knowledge, while rejected or deferred proposals stop. Published steering and portal outputs loop back to the guardrails.

## Live Demonstration

[Ideas-to-Life CAS Cookpit Showcase](https://cas-cockpit-showcase.avfranco.workers.dev/)

---

*© 2026 Alexandre Franco. Ideas-to-Life. All rights reserved.*

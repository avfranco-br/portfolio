---
title: "A bounded route from delivery friction to evidence-led automation"
date: 2026-12-15
target: portfolio
status: approved
source: "SOP Automation Arch Reference"
summary: "Conceptual operating model separating professional skills, deterministic execution, AI reasoning, and human accountability."
related_links:
  - label: "Architecture SOP: AI Augmented Workflows"
    path: "sop/ai-augmented-architecture.md"
---

# A bounded route from delivery friction to evidence-led automation

> [!NOTE]
> **Classification Level**: `PUBLIC` — Alexandre Franco Enterprise Architecture Portfolio.

## Challenge

The work became expensive when I had to keep returning to long conversation threads to recover decisions, patterns and context that should have been available as a durable reference. That is manageable once. It does not scale across repeat advisory work.

The underlying issue was broader than retrieval. Architecture and advisory delivery mixes judgement, stakeholder work and interpretation with repeatable activities such as information transformation, validation, documentation and reporting. When those activities remain interwoven, useful methods stay implicit, quality checks depend heavily on manual effort, and each engagement risks recreating work that should have become reusable.

I did not treat that as a reason to build an automation platform. The immediate problem was to establish a credible operating model for deciding what should be automated, what should remain human-led, and how any future automation could be evidenced rather than assumed useful.

## My Approach

I created a conceptual architecture blueprint for Architecture Delivery Automation: a single reference point for the problem, hypothesis, principles, boundaries and first experiments.

The central design decision was to separate four responsibilities:

- **Skills** capture the professional method: inputs, decision criteria, expected outputs and quality expectations.
- **Deterministic Python automation** handles repeatable execution such as parsing, validation, transformations, calculations and document generation.
- **AI/LLM capability** is reserved for contextual reasoning: extracting evidence, identifying patterns, synthesising material and drafting.
- An **SOP CLI** is the proposed conductor, coordinating inputs, skills, deterministic processing, AI steps, intermediate artefacts, validation and reporting.

The control point matters as much as the components. A delivery problem becomes an automation candidate only when real work shows sufficient repetition, friction or opportunity for leverage. Each candidate should start with a hypothesis, use the smallest realistic experiment, and end with a decision to keep, improve, generalise, replace or stop.

I also made the human boundary explicit. Architecture judgement, consequential recommendations, risk acceptance, stakeholder alignment and final client-facing interpretation remain human-led unless evidence from later experiments supports a different arrangement.

This was a conceptual blueprint, not a completed automation platform. No production SOP CLI, reusable skill library or measured delivery improvement was evidenced in this thread. The cost of producing the blueprint and the time consumed by the previous manual process were not recorded.

The decision I would revisit first is the role of the SOP CLI. It is useful as a target coordination boundary, but it should not become infrastructure built ahead of proven use cases. If experiments show that individual skills and deterministic utilities can be used effectively without a shared conductor, I would defer it.

## Results & Impact

**Observed outcomes**

- Created one consolidated conceptual architecture reference rather than relying on dispersed conversation history.
- Established a clear responsibility boundary between professional method, deterministic execution, AI-assisted reasoning and human accountability.
- Defined an experiment-led selection rule: automate proven delivery friction, rather than automating because a task appears technically possible.
- Made evidence-backed intermediate artefacts a preferred control before AI-generated client narrative.

**Expected benefits and design intent — not yet measured**

- Reusable skills and deterministic automation are intended to reduce repeated delivery effort while preserving time for judgement and stakeholder work.
- Structured intermediate artefacts are intended to improve traceability of AI-assisted analysis.
- Human-led review is intended to retain accountability for consequential decisions.

The work made it possible to test bounded automation ideas against real delivery rather than committing prematurely to a general platform. What remains open is whether the proposed components produce measurable improvement in live engagements, which use cases justify generalisation, and whether an SOP CLI earns its place through repeated use.

## Visual Assets

### System Architecture

```mermaid
flowchart LR
    P[Delivery problem<br/>or friction]:::input
    G{Sufficiently repeatable<br/>and valuable?}:::gate
    X[Do not automate<br/>yet]:::stop

    subgraph Method["Professional method"]
        S[Reusable<br/>Skills]:::core
    end

    subgraph Orchestration["Execution coordination"]
        C[SOP CLI<br/>proposed conductor]:::core
    end

    subgraph Processing["Processing roles"]
        D[Deterministic<br/>automation]:::core
        A[AI-assisted<br/>reasoning]:::core
    end

    subgraph Accountability["Evidence and accountability"]
        E[Structured evidence<br/>and artefacts]:::output
        H[Human architect<br/>judgement]:::gate
        O[Client-facing<br/>deliverable]:::output
    end

    P --> G
    G -- No --> X
    G -- Yes --> C
    S --> C
    C --> D
    C --> A
    D --> E
    A --> E
    E --> H
    H --> O

    classDef input fill:#F1F5F9,stroke:#64748B,stroke-width:1.5px,color:#0F172A
    classDef core fill:#EEF2FF,stroke:#3F51B5,stroke-width:1.5px,color:#1E1B4B
    classDef gate fill:#FEF3C7,stroke:#D97706,stroke-width:1.5px,color:#78350F
    classDef stop fill:#FEE2E2,stroke:#DC2626,stroke-width:1.5px,color:#7F1D1D
    classDef output fill:#DCFCE7,stroke:#15803D,stroke-width:1.5px,color:#14532D
```

This is the proposed operating model: qualifying real delivery friction, separating deterministic and AI-assisted work, producing evidence before judgement, and retaining human accountability for the final deliverable.

## Live Demonstration

[Ideas-to-Life EA Practice Automation Showcase](https://sop-lab.ideas-to-life.ai/)

---

*© 2026 Alexandre Franco. Ideas-to-Life. All rights reserved.*

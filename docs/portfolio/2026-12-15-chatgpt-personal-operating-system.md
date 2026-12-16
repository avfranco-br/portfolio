---
title: "Making weekly priorities traceable against live work"
date: 2026-12-15
target: portfolio
status: approved
source: "Cake And Juice & Op Model Chat"
summary: "Read-only personal operating model framework surfacing ClickUp work, holds, and capacity assumptions before human review."
related_links:
  - label: "Tech Blog: Keeping ClickUp Read-Only in an AI-Assisted Personal Operating System"
    path: "tech-blog/posts/2026-12-01-clickup-pos-read-only-ai-decision-architecture.md"
---

# Making weekly priorities traceable against live work

> [!NOTE]
> **Classification Level**: `PUBLIC` — Alexandre Franco Enterprise Architecture Portfolio.

## Challenge

The problem became expensive when generating weekly priorities meant reconstructing the reasoning from a long prompt, then trying to work out afterwards what assumptions had shaped the answer. A plausible priority list was not enough. I needed to know whether the same decision process had been followed, why one item outranked another, and whether a recommendation had quietly overridden an earlier decision.

The source of work was ClickUp, but the information was not simple. Goals, Key Results, Lists, tasks, subtasks, dependencies, linked tasks and comments all carried relevant context. Work could support more than one Goal, regardless of the List or Space in which it sat. Some work was explicitly on hold. Other signals were ambiguous. Capacity was initially unavailable.

That matters because a task’s status is a fact; its strategic importance is an interpretation; and a recommendation to act is a proposal for a human decision. Blurring those categories would create a system that looked organised while making untraceable choices.

I was not trying to build an autonomous personal assistant. The immediate need was a repeatable, inspectable decision process that could work from current information without modifying the system of record.

## My Approach

I separated the decision framework from its execution mechanism. The POS Decision Framework v0.1 defined an eight-stage assessment: context establishment, strategic interpretation, work assessment, priority evaluation, conflict resolution, capacity assessment, recommendation generation, and validation and learning. The POS Decision Framework Skill became the reusable mechanism for Archie, the Muse personal agent, to execute that framework against live ClickUp data.

ClickUp remained the system of record. The Skill retrieved live Goals, Key Results, Lists, tasks, subtasks, dependencies, linked tasks and comments through the existing custom connector. It was deliberately read-only. It could produce a weekly assessment, reuse valid weekly context for a daily brief, and reassess a challenged recommendation without silently replacing the wider plan.

The governance decisions were as important as the retrieval. The Skill had to disclose missing data rather than manufacture confidence; preserve explicit hold decisions; distinguish facts, assumptions, inferences and recommendations; identify the versions of the governing artefacts; and leave approval authority with me. Recommendations were not commitments.

The cost was deliberate constraint. Version 0.1 did not include calendar integration, automatic ClickUp changes, automated scheduling, a final scoring algorithm or quantified performance reporting. Capacity had no source initially, so the first weekly plan was explicitly provisional and relative rather than converted into invented hours. Archived work could not be listed through the available connector access. Hold status was inferred from comments because ClickUp did not provide a formal blocked status for this purpose.

Live testing then exercised the core contract: weekly execution, daily reuse, reassessment, cross-Goal relationships, explicit holds, missing capacity, partial connector access, read-only behaviour, framework traceability, user challenge and repeated retrieval.

I would revisit the comment-based hold interpretation first. It was useful as a disclosed assumption, but it is not a strong operational control: a later technical comment can make it unclear whether a previous hold still applies.

## Results & Impact

- **Observed:** The Skill retrieved live data covering four Goals, six Key Results, 13 Lists and 39 tasks at the time of the recorded weekly execution, including five complete and six in progress.

- **Observed:** It recognised 10 tasks associated with multiple Goals, including work that sat outside the List or Space that might otherwise have implied its strategic relevance.

- **Observed:** The weekly assessment, daily brief, targeted reassessment and read-only check were run. A subsequent retrieval still returned 39 tasks and four Goals, providing evidence that the executions had not changed ClickUp.

- **Observed:** The assessment identified limitations instead of concealing them: archived work was not listable; capacity was missing in v0.1; and some hold decisions were ambiguous.

- **Observed:** A dashboard made the weekly brief, priority matrix, Goals and Key Results, capacity assumption, notes, open questions and decision log visible together. It distinguished retrieved information from retained human context and approved decisions.

- **Expected benefit / design intent:** Repeated use should make it easier to see whether recommendations remain aligned with strategic intent, realistic capacity and earlier decisions. This has not yet been measured.

- **What this made possible:** a controlled operational-validation phase in which recommendations can be challenged, decisions recorded and recurring weaknesses identified without treating the system as autonomous. What remains open is whether it improves decision quality, reduces cognitive overhead and fits actual capacity over repeated weekly cycles.

## Visual Assets

### System Architecture

```mermaid
flowchart LR
    CU[ClickUp<br/>system of record]:::input
    F[POS Decision Framework<br/>eight decision stages]:::core

    subgraph AG["Decision-support execution"]
      A[Archie<br/>POS Skill]:::core
      G{Sufficient evidence<br/>for commitment?}:::gate
      L[Disclose limits<br/>provisional assessment]:::stop
      R[Weekly or daily<br/>recommendation]:::output
    end

    subgraph HC["Human accountability"]
      H{Human review<br/>and decision}:::gate
      N[Notes and<br/>decision log]:::core
    end

    D[Dashboard<br/>visible decision state]:::output

    CU -->|live retrieval| A
    F -->|governs| A
    A -->|assess| G
    G -->|no| L
    G -->|yes| R
    L -->|review| H
    R -->|review| H
    H -->|records| N
    N -->|context| A
    R -->|shows| D
    N -->|shows| D

    classDef input fill:#F1F5F9,stroke:#64748B,stroke-width:1.5px,color:#0F172A
    classDef core fill:#EEF2FF,stroke:#3F51B5,stroke-width:1.5px,color:#1E1B4B
    classDef gate fill:#FEF3C7,stroke:#D97706,stroke-width:1.5px,color:#78350F
    classDef stop fill:#FEE2E2,stroke:#DC2626,stroke-width:1.5px,color:#7F1D1D
    classDef output fill:#DCFCE7,stroke:#15803D,stroke-width:1.5px,color:#14532D
```

The diagram shows a read-only decision-support system: live ClickUp information is assessed through a governed framework, uncertainty stops automatic commitment, and human decisions provide the durable context shown in the dashboard.

---

*© 2026 Alexandre Franco. Ideas-to-Life. All rights reserved.*

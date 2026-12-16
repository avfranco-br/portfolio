---
title: "Building a Pattern Library That Keeps Agent Design Decisions Visible"
date: 2026-12-16
target: portfolio
status: approved
source_repo: ideas-to-life-ai-web
---

# Building a Pattern Library That Keeps Agent Design Decisions Visible

> [!NOTE]
> **Classification Level**: `PUBLIC` — Alexandre Franco Enterprise Architecture Portfolio.

## Challenge

Agentic AI systems are moving faster than the shared architectural understanding around them. Patterns often stay implicit, tribal, or buried inside specific implementations. That makes design reasoning harder to see and reuse.

This experiment exists to close that gap. The aim is to make architecture patterns discoverable, evidence-based and reusable, rather than theoretical or framework-bound. Better patterns should increase velocity and clarity, and make design decisions more transparent for technical and non-technical collaborators.

The experiment asks four questions. Can patterns be extracted from real code and execution signals? Can they be structured in a reusable, evidence-backed format? Does making them explicit reduce design friction and improve decision quality? Could the system evolve into an agentic decision-support tool?

## My Approach

I kept the focus on the pattern system itself, not on a single implementation. The extraction rules treat a working repository as the only source of truth. A pattern has to trace back to code, prompts, schemas or orchestration logic.

The extractor prompt carries that rule. It reviews a codebase with an agentic focus: agent boundaries, orchestration versus autonomy, tool control flow, state, human checkpoints, evaluation and safeguards. It asks for a system map, between eight and twenty patterns or heuristics, up to five evidenced anti-patterns, and structured JSON. Every entry needs an evidence path or symbol and a confidence level. Weak evidence is marked low or left out.

A second prompt turns that JSON into a published pattern entry. It cannot add patterns or invent outcomes. Omission beats speculation, and uncertainty stays visible in the text.

The pattern template defines the shape of an entry. It has sections for intent, context, the agentic profile, forces, solution, implementation signals, evidence, consequences, reuse notes and confidence. Its consequences section gives space to benefits, costs and failure modes, so trade-offs stay visible.

The pipeline orchestrator prompt sets the rest of the order. It checks the JSON structure and stops if it is invalid. The documented steps cover pattern Markdown generation, SVG diagram generation, diagram linking, deployment, architecture section sync and validation. The prompt specifies a deterministic, idempotent and non-destructive pipeline that stops on failure rather than leaving partial state. That is the design contract, not a measured runtime result.

Two smaller decisions mattered. The site's content schema defines required frontmatter fields for a pattern, and Astro validates them when content loads. An editorial rule also keeps raw repository paths out of reader-facing evidence and sources, so those paths stay in generation and validation.

The catalogue now holds thirty pattern entries. A selector in the public cheat sheet asks about the reader's scenario and returns a recommendation with alternatives. Each card shows when to use a pattern, when to avoid it, a real example and the key risk.

## Results & Impact

Observed, from what the repository contains:

- Thirty pattern entries exist as structured Markdown in the content collection.
- A typed frontmatter schema defines fields for every pattern, including confidence, status and related material.
- Extraction and publication are separate prompts, and neither may invent patterns, evidence or benefits.
- The pattern template defines a consistent section structure for each entry.
- The pipeline prompt specifies deterministic, idempotent and non-destructive steps, with stop-on-failure handling.
- The Agentic AI Patterns cheat sheet includes an interactive selector with scenario questions, a recommendation and alternatives.
- Pattern entries can link related experiments and learnings.

Expected benefits, not yet measured:

- Higher velocity and clarity when designing agentic systems.
- Less design friction and better decision quality.
- Design decisions that are easier for technical and non-technical collaborators to follow.
- A path towards an agentic decision-support tool.

What the repository does not show: no time saved, no velocity figure, no adoption count, and no measured change in decision quality. The selector has no user-testing evidence. Moving to Validating still requires evidence that the catalogue improves clarity or velocity in at least one real design context.

## Visual Assets

### System Architecture

```mermaid
flowchart LR
    classDef input fill:#F1F5F9,stroke:#64748B,stroke-width:1.5px,color:#0F172A
    classDef core fill:#EEF2FF,stroke:#3F51B5,stroke-width:1.5px,color:#1E1B4B
    classDef gate fill:#FEF3C7,stroke:#D97706,stroke-width:1.5px,color:#78350F
    classDef stop fill:#FEE2E2,stroke:#DC2626,stroke-width:1.5px,color:#7F1D1D
    classDef output fill:#DCFCE7,stroke:#15803D,stroke-width:1.5px,color:#14532D

    REPO["Repository Under Study<br/>Code · Prompts · Schemas"]:::input

    subgraph L1["1. Evidence Extraction"]
        EXT["Pattern Extractor<br/>Agentic AI Focus"]:::core
        CAT["Structured Catalogue<br/>Patterns + Confidence"]:::core
        SCHEMA{"Catalogue<br/>Schema Gate"}:::gate
    end

    subgraph L2["2. Pattern Publication"]
        MD["Pattern Entries<br/>Intent · Evidence · Cost"]:::core
        SVG["Pattern Diagrams<br/>SVG Assets"]:::core
        VAL{"Link & Build<br/>Validation"}:::gate
    end

    subgraph L3["3. Reader Access"]
        LIB["Pattern Library<br/>Published Pages"]:::output
        SEL["Pattern Selector<br/>Scenario Questions"]:::core
    end

    STOP["Stop Run<br/>No Partial State"]:::stop
    WEAK["Weak Evidence<br/>Marked or Omitted"]:::stop

    REPO --> EXT --> CAT --> SCHEMA
    SCHEMA -->|"invalid"| STOP
    SCHEMA -->|"valid"| MD
    EXT -.->|"low confidence"| WEAK
    MD --> SVG --> VAL
    VAL -->|"fails"| STOP
    VAL -->|"passes"| LIB
    MD --> LIB
    LIB --> SEL
```

The diagram runs from a repository under study to a published pattern library. Extraction is gated on evidence and schema validity. Publication stops on any validation failure. The selector gives readers a way into the catalogue.

## Live Demonstration

[Ideas-to-Life Agentic AI Patterns Showcase](https://ideas-to-life.ai/cheatsheets/agentic-ai-patterns/)

---

*© 2026 Alexandre Franco. Ideas-to-Life. All rights reserved.*

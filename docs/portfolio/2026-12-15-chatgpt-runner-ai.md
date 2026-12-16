---
title: "Stabilising an agentic running intelligence experiment around durable weekly snapshots"
date: 2026-12-15
target: portfolio
status: approved
source: "Runner-Agentic Intelligence Experiment"
summary: "Stabilisation blueprint anchoring agentic running intelligence around persisted weekly snapshots and deterministic chart specs."
related_links:
  - label: "Runner Agentic Intelligence Narrative"
    path: "narratives/runner-agentic-intelligence.md"
---

# Stabilising an agentic running intelligence experiment around durable weekly snapshots

> [!NOTE]
> **Classification Level**: `PUBLIC` — Alexandre Franco Enterprise Architecture Portfolio.

## Challenge

The work became expensive when a refactor that was meant to improve the running-intelligence workflow stretched beyond a month and exposed failures across charts, historic uploads, language switching, goal progress and the Gradio interface.

This was a local, personal product experiment: turn uploaded running data into useful coaching insight, a proposed weekly plan and understandable charts. The problem was not a shortage of agent ideas. It was that the system’s outputs were not consistently recoverable or visible after the initial run. A chart could be generated but not reach the interface. Historic data could be present without the corresponding intelligence being rebuilt. A language change could retrieve the wrong cached snapshot.

Those failures matter because advice about training load and recovery needs a traceable basis. If the application cannot reliably distinguish what it has persisted, what it has derived, and what it is showing, the user has no good reason to trust its recommendation.

The underlying issue was architectural: the UI, orchestration flow, persistence and derived intelligence had accumulated overlapping responsibilities. Several state representations coexisted: weekly snapshots, intelligence snapshots, UI session state and separate trend and goal services. The application was capable of interesting analysis, but its behaviour was too dependent on the path a user had taken through the interface.

## My Approach

I treated this as stabilisation work, not an excuse to redesign the product.

The central decision was to retain `WeeklySnapshot` as the persisted source of truth and make `IntelligenceSnapshot` a derived, UI-facing representation. The Gradio interface should consume prepared artefacts; it should not implicitly generate intelligence or repair missing state. That gave the orchestrator a clearer responsibility: run analysis, apply safety arbitration, create outputs and persist them.

The workflow used an ADK Orchestrator to coordinate feature engineering, a heuristic Injury & Fatigue Guardrail Agent, LLM-backed Insights and Plan Agents, and a Visualization Agent. SQLite held run records and snapshots. The Intent Router separated chart requests from conversational requests, while the Chat Agent could use recent insights to retain continuity.

Visualisation needed a more deterministic boundary. The project moved away from relying on an LLM to control chart production and towards `ChartSpec` objects and a Python executor. Charts were serialised from matplotlib figures to base64 for persistence, then decoded for Gradio rendering. I also separated full-run charts, useful immediately after upload, from weekly charts, which belong in persisted weekly snapshots.

The cost was real but not measured financially: an extended refactoring period, iterative defect resolution and a deliberately deferred backlog. I chose not to pursue a broader UI redesign, cloud deployment, real-time coaching or an asynchronous messaging channel. The work also did not make the health advice clinically validated, nor did it complete end-to-end scenario coverage.

One decision I would revisit is allowing snapshot enrichment to persist in two phases. It solved the immediate chart-persistence problem, but leaves a recognised, if rare, partial-state window. A snapshot-completeness guardrail was identified and deferred. In hindsight, defining the completion boundary earlier would have reduced some of the repeated debugging.

## Results & Impact

- **Observed:** Weekly snapshots were retained as the persistence source of truth, with derived intelligence used by the UI rather than separately persisted as a competing state model.

- **Observed:** Chart generation and rendering were decoupled; persisted charts could survive an application restart and be rendered from the stored representation.

- **Observed:** The orchestration flow was corrected for current, historical and multi-week uploads, including the distinction between full-run and weekly chart scope.

- **Observed:** Snapshot retrieval was made language-aware so English and Portuguese-BR outputs were not overwritten or incorrectly reused across languages.

- **Observed:** Regression testing was reported across Gemini, LiteLLM via Hugging Face, and OpenAI models under the same structured-output contract.

- **Observed:** The backlog explicitly retained open concerns: snapshot completeness, persistence-integrity tests, end-to-end weekly scenarios, fuller goal-lifecycle experience and future interaction channels.

- **Expected benefit, not measured:** A clearer persistence boundary should make failures easier to diagnose and reduce unnecessary recomputation.

The work made it possible to continue product learning from a more dependable weekly cycle: upload data, inspect intelligence and charts, capture what is useful or wrong, and evolve only the next priority. What remains open is proving coaching usefulness with real users, completing scenario-level validation, and deciding when the product needs richer runner feedback or a channel beyond Gradio.

## Visual Assets

### System Architecture

```mermaid
flowchart LR
    R[Runner<br/>uploads run data]:::input
    UI[Gradio UI<br/>and chat]:::input

    subgraph Analysis["Analysis and coordination"]
        FE[Feature Engineering<br/>Agent]:::core
        ORCH[ADK Orchestrator<br/>workflow control]:::core
        SAFE{Fatigue or injury<br/>risk high?}:::gate
        INT[Insights and Plan<br/>Agents]:::core
        VIZ[Visualisation Agent<br/>and chart executor]:::core
    end

    subgraph State["Durable state"]
        DB[(SQLite<br/>runs and snapshots)]:::core
        SNAP[WeeklySnapshot<br/>derived IntelligenceSnapshot]:::core
    end

    subgraph Outcomes["Runner-facing outputs"]
        ADJ[Safety-adjusted<br/>weekly plan]:::output
        CAUTION[Recovery or<br/>caution path]:::stop
        OUT[Insights and<br/>persisted charts]:::output
    end

    R --> FE
    FE --> ORCH
    ORCH --> SAFE
    SAFE -->|no| INT
    SAFE -->|yes| CAUTION
    CAUTION --> ADJ
    INT --> ADJ
    ORCH --> VIZ
    FE --> DB
    INT --> SNAP
    VIZ --> SNAP
    SNAP --> DB
    SNAP --> OUT
    ADJ --> UI
    OUT --> UI

    classDef input fill:#F1F5F9,stroke:#64748B,stroke-width:1.5px,color:#0F172A
    classDef core fill:#EEF2FF,stroke:#3F51B5,stroke-width:1.5px,color:#1E1B4B
    classDef gate fill:#FEF3C7,stroke:#D97706,stroke-width:1.5px,color:#78350F
    classDef stop fill:#FEE2E2,stroke:#DC2626,stroke-width:1.5px,color:#7F1D1D
    classDef output fill:#DCFCE7,stroke:#15803D,stroke-width:1.5px,color:#14532D
```

This shows the local workflow from uploaded runs through coordinated analysis and safety arbitration to persisted weekly artefacts and runner-facing outputs.

---

*© 2026 Alexandre Franco. Ideas-to-Life. All rights reserved.*

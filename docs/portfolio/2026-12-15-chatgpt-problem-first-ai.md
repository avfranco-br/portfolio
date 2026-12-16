---
title: "Making a research-agent prototype explicit about its state, tools and limits"
date: 2026-12-15
target: portfolio
status: approved
source: "Research multi-agent system and tool-use controls"
summary: "Control architecture blueprint separating graph state nodes, conditional routers, and deterministic tool-eligibility gates."
---

# Making a research-agent prototype explicit about its state, tools and limits

> [!NOTE]
> **Classification Level**: `PUBLIC` — Alexandre Franco Enterprise Architecture Portfolio.

## Challenge

The work stopped being a straightforward prototype when the LangGraph workflow began failing at its boundaries: a router returned a node name where the graph expected state; an edge pointed at a node that did not exist; and summarisation depended on token-counting support that the selected model client did not provide.

The intended system was a research assistant: take a topic, plan research, gather material, and produce a response. In practice, that meant deciding what belonged in graph state, what was a routing decision, what was a tool invocation, and what should happen when the available tools could not answer the question.

The people feeling the problem were the builders of the prototype. They could make individual parts work, but the behaviour between them was unreliable or unclear. A tool-using agent might answer without using its registered tool. A relevance check in a light Corrective RAG flow returned “no” for every retrieved chunk. Search-tool input did not match the state shape used by the graph. These are small-looking faults with a common consequence: there is no credible basis for trusting the overall flow.

The conversation record does not quantify delivery delay, operating cost, user impact, or production risk. It does show repeated integration failures and the need to make control flow explicit before adding more agent capability.

## My Approach

I treated this as an architecture and boundary problem, not as a prompt-writing exercise.

The working model centred on a `StateGraph` with a `ResearchManagerAgent`, `SpecializedResearchAgent`, `Finalizer`, and an `AnswerQuestionAgent`. The manager was intended to turn a research topic into a plan and sections; specialist research then used Tavily search; a finaliser assembled the result. A `SummarizationNode` was introduced to manage conversational context before routing.

The key decision was to separate nodes from routers. A node must return graph state. A router may return the name of the next node, but should be attached through conditional edges rather than registered as a state-changing node. That distinction addressed the `InvalidUpdateError` caused when a routing function returned `ResearchManagerAgent` rather than a state dictionary. It also avoided a second failure where an edge referenced `route_question` without that node being defined.

I also made the control boundary visible. Tool descriptions and system guidance can encourage a ReAct agent to use a tool, but they are not a hard control. For cases such as arithmetic, the proposed stronger pattern was deterministic pre-routing: detect an eligible request, call the approved tool, and reject or redirect requests that no available tool can handle. The same principle applies to research: an agent should not manufacture an answer merely because the graph reached an LLM.

There were material limitations. Tavily result handling, token accounting, relevance grading, and tool-only behaviour were discussed as implementation patterns; the thread does not establish that they were all integrated into a completed system. One reported fix did work, but there is no end-to-end acceptance result, evaluation set, security review, or production deployment evidence.

The decision I would revisit is the proposed fallback token counter for `SummarizationNode`. Estimating tokens from character length can unblock a prototype, but it is weak evidence for capacity or cost control. If token limits matter operationally, I would favour a model client with supported token accounting or make the approximation visible as an explicit, non-billing control.

## Results & Impact

- **Observed:** The investigation identified why a routing function could not be used as a graph node: it returned a destination string rather than a state update.
- **Observed:** The graph-design discussion exposed an undefined `route_question` edge and clarified that summarisation should precede routing when `summarize` is the entry point.
- **Observed:** The prototype encountered a model-client compatibility issue in which `get_num_tokens_from_messages()` was not implemented for the selected summarisation path.
- **Observed:** The existing light Corrective RAG relevance check was returning “no” for every query and retrieved chunk; no measured improvement to retrieval quality is recorded.
- **Design intent:** A manager-to-research-to-finaliser flow would make research planning, evidence gathering, and response composition separately inspectable.
- **Design intent:** Deterministic pre-routing and explicit refusal paths would reduce reliance on an LLM’s willingness to use tools.
- The work made it possible to discuss the prototype as a controlled flow rather than a collection of prompts. What remains open is the evidence that matters for use beyond a prototype: end-to-end tests, retrieval evaluation, source-quality controls, token and cost observability, and a defined policy for refusals.

## Visual Assets

### System Architecture

```mermaid
flowchart LR
    Q[Research question<br/>or follow-up]:::input

    subgraph Control["Explicit control flow"]
        S[Conversation<br/>summarisation]:::core
        R{Route by<br/>state and scope}:::gate
        P[Research plan<br/>and sections]:::core
    end

    subgraph Research["Research and response"]
        T[Tavily search<br/>evidence]:::input
        F[Finaliser or<br/>answer agent]:::core
    end

    G{Approved tool<br/>can handle it?}:::gate
    X[Refusal or<br/>redirect]:::stop
    O[Research response<br/>or final report]:::output

    Q --> S
    S --> R
    R -->|new research| P
    P --> T
    T --> F
    R -->|follow-up| G
    G -->|yes| F
    G -->|no| X
    F --> O

    classDef input fill:#F1F5F9,stroke:#64748B,stroke-width:1.5px,color:#0F172A
    classDef core fill:#EEF2FF,stroke:#3F51B5,stroke-width:1.5px,color:#1E1B4B
    classDef gate fill:#FEF3C7,stroke:#D97706,stroke-width:1.5px,color:#78350F
    classDef stop fill:#FEE2E2,stroke:#DC2626,stroke-width:1.5px,color:#7F1D1D
    classDef output fill:#DCFCE7,stroke:#15803D,stroke-width:1.5px,color:#14532D
```

This is the proposed control architecture discussed for the prototype, showing where state-based routing, tool eligibility, research activity, refusal, and response generation belong; it is not evidence of a completed production deployment.

---

*© 2026 Alexandre Franco. Ideas-to-Life. All rights reserved.*

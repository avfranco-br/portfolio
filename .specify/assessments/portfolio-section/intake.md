# Idea Intake: Proof-First Portfolio Section

- **Slug**: portfolio-section
- **Created**: 2026-12-15
- **Source**: `architecture/portfolio-section.md`
- **Type**: new-capability

## Idea (as captured)

> > [!NOTE]
> > **Classification Level**: `PUBLIC` — Alexandre Franco Enterprise Architecture Portfolio.
>
> # Proof-First Portfolio Section
>
> ## Problem Statement
> How might we evolve `Selected Work` into a unified, pipeline-fed **Portfolio** that lets executive scanners and technical evaluators verify hands-on build-and-govern credibility in under 2 minutes — without breaking the upstream 4-section Markdown contract or diluting built systems with conceptual blueprints?
>
> ## Recommended Direction
> Evolve the existing `Selected Work` top-level tab in `mkdocs.yml` into a unified **Portfolio** section (`docs/portfolio/`) with two clear tracks: **Enterprise Transformation** (retaining the BAT and BBC Studios leadership narratives) and **Built Systems & Architecture Case Studies** (the pipeline-fed items from `tmp/portfolio-items/`, explicitly tiered into *Live Demos & Built Systems* first and *Architecture Blueprints* second). Preserving/redirecting legacy `selected-work` links prevents broken external references while keeping the sticky top navigation clean at 7 tabs.
>
> Keep the publishing pipeline's fixed body contract (`Challenge`, `My Approach`, `Results & Impact`, `Visual Assets / System Architecture`, optional `Live Demonstration`) untouched, and solve the 2-minute scanner problem at the **presentation and build layer**. A custom Material template (`overrides/portfolio-item.html`) paired with `src/scripts/mkdocs_hooks.py` surfaces an **Executive Proof Strip** at the top of each item page — displaying an explicit Evidence Tier badge (`Live Demo` · `Working System` · `Architecture Blueprint`), a primary **Open Live Demo ↗** CTA when present, a direct **Jump to System Architecture** anchor, optional cross-links to companion `Tech Blog` posts, and a closing advisory/intro-call CTA.
>
> To protect executive trust as items arrive over time, mirror `tech-blog`'s governance model: require `status: approved` frontmatter to publish, hard-block unresolved `[TODO` placeholders in the build/validator, deduplicate multiple drafts per `source_repo`, and align `src/scripts/validate_governance.py` with portfolio banners, footers, and canonical terminology.
>
> ## Key Assumptions to Validate
> - [ ] **2-minute credibility lift:** Executive scanners and technical evaluators actually spot the Evidence Tier, Live Demo, and System Architecture faster with the top Proof Strip than with the raw template — *test by sharing the staging build with 3–5 trusted peers/hiring contacts and asking what they remember after a 90-second skim.*
> - [ ] **Tiering preserves trust instead of looking fragmented:** Separating *Built Systems* from *Architecture Blueprints* strengthens credibility rather than making the blueprint group feel like filler — *test by checking click-through and reader reaction on the first curated batch (5 repo-backed systems vs. 2–4 curated blueprints).*
> - [ ] **Low-friction pipeline ingestion:** Inferring defaults from existing frontmatter/content (`source_repo` → `Working System`, `## Live Demonstration` → `Live Demo` + CTA, `source` → `Architecture Blueprint`) keeps per-item publishing effort under 3 minutes — *test by running the ingestion/approval step on 2 real files from `tmp/portfolio-items/`.*
> - [ ] **Unified nav reduces confusion:** Retiring `Selected Work` into `Portfolio` (while keeping deep architectural essays in `Architecture & Governance`) eliminates overlap questions — *test by verifying no broken internal links (`mkdocs build --strict`) and checking home-page-to-portfolio click flow.*
>
> ## MVP Scope
> **In scope:**
> - **Unified IA & Landing Page (`docs/portfolio/index.md`):** Replaces `Selected Work` in `mkdocs.yml` (with legacy link handling/redirect for `selected-work.md`), organized into:
>   1. *Enterprise Transformation* (BAT, BBC Studios — existing `.grid.cards` styling from `DESIGN.md`)
>   2. *Built Systems & Live Demos* (curated, deduplicated repo-backed items, auto-generated or hook-enriched cards with Evidence Tier badge, 1-line summary, and direct Demo/Case Study links)
>   3. *Architecture Blueprints* (clearly labeled secondary band for conceptual/early-prototype items)
> - **Proof-First Item Presentation (`overrides/portfolio-item.html` + `src/scripts/mkdocs_hooks.py`):**
>   - Renders top **Executive Proof Strip** (Evidence Tier, source repo/origin, primary Live Demo button if present, Jump to Architecture link) without altering the upstream Markdown section order.
>   - Supports optional `related_posts` frontmatter to surface companion `Tech Blog` deep dives.
>   - Appends a subtle closing CTA (*Submit Advisory Brief* / *Book an Intro Call*).
> - **Publishing & Governance Gate (`src/scripts/mkdocs_hooks.py` + `src/scripts/validate_governance.py`):**
>   - Publishes only `status: approved` items (matching `tech-blog`).
>   - Fails/excludes items containing unresolved `[TODO` markers.
>   - Normalizes or validates `Classification Level` banner and copyright footer rules.
> - **Initial Curated Batch:** Promote the deduplicated, `[TODO]`-cleaned subset of `tmp/portfolio-items/` (resolving the two `ideas-to-life-publishing-workflow` drafts and clarifying cross-links with existing `CAS` and `Runner AI` narratives in `Architecture & Governance`).
> - **Home Page Alignment (`docs/index.md`):** Update the Home "Selected Work" links/CTA to route cleanly into the new `Portfolio` section.
>
> **Out of scope for MVP:**
> - Interactive client-side chip/tag filtering (revisit once published items exceed ~12).
> - Miniature Mermaid diagram previews on landing-page cards.
> - Automated reverse cross-linking from `Tech Blog` / `SOP` back into `Portfolio`.
>
> ## Not Doing (and Why)
> - **Chip filters and faceted search on the landing page** — premature at 6–9 items; adds Light/Dark CSS + JS maintenance for sparse 1–2 card filter results. Revisit at 12+ items.
> - **Diagram-first landing cards (Mermaid thumbnails)** — 10–14 node `flowchart LR` diagrams become illegible inside small multi-column cards and conflict with mobile scroll rules in `docs/css/mermaid.css`. Keep diagrams crisp and full-width on item pages.
> - **Changing the upstream publishing workflow's 4-section Markdown contract** — breaks deterministic channel checks in `ideas-to-life-publishing-workflow`. Presentation-layer inversion gives the UX win without coupling upstream generators to site layout.
> - **Auto-publishing raw pipeline dumps** — `tmp/portfolio-items/` already has duplicate repo drafts and `[TODO]` placeholders; raw ingestion erodes the senior, curated feel of the site.
> - **Adding an 8th top-level nav tab** — crowds the sticky Material tab bar and creates ambiguity between `Selected Work`, `Architecture & Governance`, and `Portfolio`.
>
> ## Open Questions
> 1. **Deduplication & overlap call:** Between the two `ideas-to-life-publishing-workflow` drafts (`2026-12-14` vs. `2026-12-15`), which one becomes canonical? And for `CAS` and `Runner AI`, should the new portfolio items replace the old cards on `Portfolio` while linking to `docs/narratives/cas.md` / `docs/narratives/runner-agentic-intelligence.md` as companion deep dives?
> 2. **Handling `[TODO: Add quantified impact]` lines:** For items with no measured baseline yet, should we strip the `[TODO]` bullets before approving (keeping the honest prose *"The repository records no measured baseline..."*), or replace them with observed structural outcomes?
> 3. **Ingestion workflow:** Should we add a lightweight skill/script (similar to `.agents/skills/publish-tech-blog`) to move an item from `tmp/portfolio-items/` into `docs/portfolio/items/` with normalized frontmatter/banner/footer, or handle banner/footer injection dynamically via `mkdocs_hooks.py`?
>
> ---
>
> *© 2026 Alexandre Franco. Ideas-to-Life. All rights reserved.*

## Restated

Evolving the existing `Selected Work` section into a unified, pipeline-fed `Portfolio` section that combines enterprise transformation narratives with tiered, evidence-led system case studies (`Live Demos & Built Systems` and `Architecture Blueprints`). The proposal keeps the upstream 4-section Markdown body contract intact while adding presentation-layer proof surfacing and build-time governance gates.

## Origin & Context

- **Raised by**: Alexandre Franco (via `architecture/portfolio-section.md`)
- **Trigger**: A growing set of templated portfolio case-study drafts emitted into `tmp/portfolio-items/` that need a governed, scannable presentation on the portfolio site. `[NEEDS CLARIFICATION: Whether there is a specific external milestone, campaign, or target launch date prompting this now.]`

## First-Glance Unknowns

- [NEEDS CLARIFICATION: Between the two ideas-to-life-publishing-workflow drafts (2026-12-14 vs. 2026-12-15) in tmp/portfolio-items/, which one is canonical, and how should CAS and Runner AI portfolio items relate to existing pages in docs/narratives/?]
- [NEEDS CLARIFICATION: How should unresolved [TODO: Add quantified impact] bullets in draft items be handled prior to approval (remove vs. replace with observed structural outcomes)?]
- [NEEDS CLARIFICATION: Should normalization of frontmatter, Classification Level banners, and copyright footers happen via a manual/scripted ingestion workflow or dynamically during the MkDocs build?]
- [NEEDS CLARIFICATION: How should legacy links to selected-work.md (internal and external) be preserved or redirected without triggering strict MkDocs validation errors?]
- [NEEDS CLARIFICATION: What measurable signal will confirm whether visitors grasp hands-on credibility and convert to advisory/intro-call actions?]

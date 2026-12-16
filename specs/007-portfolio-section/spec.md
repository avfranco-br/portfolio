# Feature Specification: Proof-First Unified Portfolio Section

**Feature Branch**: `007-portfolio-section`

**Created**: 2026-12-15

**Status**: Implemented

**Input**: User description: "Handoff summary from .specify/assessments/portfolio-section/decision.md (Option B — Proof-First Unified Portfolio), plus user-confirmed clarifications on canonical selection, placeholder policy, and legacy link continuity."

## Clarifications

### Session 2026-12-15

- Q: On the `/portfolio/` landing page, which track should appear first, and how should cards inside **Live Demos & Built Systems** be ordered? → A: Lead with **Enterprise Transformation** first, followed by **Live Demos & Built Systems** (Live Demo cards pinned first, then Working Systems newest-first by date), then **Architecture Blueprints** newest-first by date.
- Q: Should individual portfolio case studies appear in the left sidebar navigation under `Portfolio`, or only be linked from the `/portfolio/` landing page cards? → A: Accessible via `/portfolio/` landing-page cards only (hidden from left sidebar navigation), using clean `/portfolio/<slug>/` URLs matching Tech Blog posts.
- Q: What intellectual-property classification notice should published portfolio case studies carry, and should banners and footers live inside each approved source file or be injected only at build time? → A: `PUBLIC` classification banner and canonical copyright footer stored directly inside each approved source file; Executive Proof Summary and closing advisory CTA rendered dynamically during publication.
- Q: When `Selected Work` becomes `Portfolio`, how should the featured work section on the Home page be updated? → A: Rename to `Portfolio` with a balanced 2+2 featured grid (BAT, BBC Studios, CAS Live Demo, Publishing Workflow Live Demo) plus an "Explore Full Portfolio" link to `/portfolio/`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Unified Two-Track Portfolio Landing Experience (Priority: P1)

Executive scanners and technical evaluators visit the primary `Portfolio` top-level navigation item (replacing `Selected Work` without increasing the top-level navigation count) at `/portfolio/`. They see two clearly distinguished tracks ordered deliberately: first, **Enterprise Transformation** featuring strategic leadership engagements (BAT, BBC Studios), and second, **Built Systems & Architecture Case Studies**, explicitly split into two maturity bands — **Live Demos & Built Systems** presented first (with Live Demo cards pinned ahead of Working System cards, each ordered newest-first by date, showing clear evidence maturity indicators, concise summaries, and direct access to both the case study and any live demonstration) and **Architecture Blueprints** presented as a clearly labeled secondary band (ordered newest-first by date). Individual case studies open at clean `/portfolio/<slug>/` URLs from landing-page cards and stay hidden from the left sidebar navigation.

**Why this priority**: The primary `/portfolio/` landing page establishes the unified information architecture and prevents conceptual blueprints from diluting deployed or repo-backed systems. Without this structure, visitors cannot tell strategic leadership engagements, built systems, and early blueprints apart in a brief scan.

**Independent Test**: Navigate to the `Portfolio` top-level navigation item (`/portfolio/`). Verify the top navigation replaces `Selected Work` with `Portfolio` at 7 top-level entries, verify individual case studies stay hidden from the left sidebar navigation while opening cleanly at `/portfolio/<slug>/`, and verify the landing page displays **Enterprise Transformation** first, followed by **Live Demos & Built Systems** (Live Demos pinned first, then Working Systems newest-first), and then **Architecture Blueprints** (newest-first).

**Acceptance Scenarios**:

1. **Given** a visitor lands on the website, **When** they inspect the top-level navigation and open `Portfolio` (`/portfolio/`), **Then** `Portfolio` appears in place of `Selected Work` with the total top-level navigation count unchanged at 7 items and individual case studies omitted from the left sidebar navigation.
2. **Given** a visitor opens `/portfolio/`, **When** they scan the page from top to bottom, **Then** they see **Enterprise Transformation** (BAT, BBC Studios) first, followed by **Built Systems & Architecture Case Studies** with **Live Demos & Built Systems** (Live Demos pinned first, then Working Systems newest-first) displayed before a clearly separated **Architecture Blueprints** band (newest-first).
3. **Given** a visitor scans any card inside **Built Systems & Architecture Case Studies**, **When** they read the card metadata and follow its case-study link, **Then** each card shows its title, an explicit evidence maturity indicator (`Live Demo`, `Working System`, or `Architecture Blueprint`), a concise summary, a link resolving to `/portfolio/<slug>/`, and a direct link to the live demonstration whenever one exists.

---

### User Story 2 - Proof-First Case Study Scanning & Conversion Path (Priority: P2)

A time-constrained visitor opens any portfolio case study. Without altering the author's fixed 4-section editorial prose order (*Challenge*, *My Approach*, *Results & Impact*, *Visual Assets / System Architecture*, plus optional *Live Demonstration*), the page opens with a dynamically rendered **Executive Proof Summary** displaying the item's evidence maturity tier (*Live Demo*, *Working System*, or *Architecture Blueprint*), its source origin, a primary action to launch the live demonstration when available, and a direct jump link to the system architecture visual. Where companion technical articles or long-form architecture narratives exist (including CAS and Runner AI narratives and related technical blog essays), the page surfaces them as optional deep-dive links, and closes with a dynamically rendered, subtle call-to-action to submit an advisory brief or book an intro call.

**Why this priority**: In the upstream case-study format, architecture diagrams and live demonstrations appear at the bottom of 765–1,022-word pages. Surfacing proof and navigation anchors above the prose lets 2-minute scanners verify credibility immediately while keeping the upstream editorial contract intact.

**Independent Test**: Open a published portfolio case study that includes a live demonstration and companion deep dives, and one without a live demonstration. Verify the **Executive Proof Summary** renders above *Challenge* with maturity tier, source origin, conditional live-demo action, 1-click jump to *System Architecture*, optional companion deep-dive links, preserved 4-section body order, and closing advisory CTA.

**Acceptance Scenarios**:

1. **Given** a published portfolio case study with a live demonstration, **When** a visitor opens the page, **Then** the **Executive Proof Summary** above *Challenge* displays the `Live Demo` tier, the source origin, a primary action to open the live demonstration, and a 1-click jump link to the *System Architecture* visual, while the editorial sections below remain in their fixed order.
2. **Given** a published portfolio case study without a live demonstration, **When** a visitor opens the page, **Then** the **Executive Proof Summary** shows the appropriate tier (`Working System` or `Architecture Blueprint`), omits any live-demo action cleanly without empty placeholders, and still provides the 1-click jump link to the *System Architecture* visual.
3. **Given** a published portfolio case study with companion deep dives (such as existing CAS or Runner AI architecture narratives or related technical blog articles), **When** a visitor scans the page, **Then** optional links to those companion deep dives are surfaced clearly and the page concludes with a subtle call-to-action to submit an advisory brief or book an intro call.

---

### User Story 3 - Governed Curation, Approval & Completeness Gate (Priority: P3)

The portfolio author promotes curated case-study candidates from the upstream publishing workflow into the portfolio library. Approved source files carry the `PUBLIC` intellectual-property classification banner and canonical copyright footer directly on disk (uniform with site governance), while only items explicitly marked approved appear on the public site; unapproved drafts stay hidden without breaking site links, and approved individual case studies remain linked from `/portfolio/` rather than appearing in left sidebar navigation. Any approved item containing unresolved `[TODO` placeholders, violating canonical site terminology, missing required `PUBLIC` classification or copyright notices, or introducing an unintended duplicate canonical entry for the same source repository is caught and blocked prior to publication. For the initial batch, the `2026-12-15` publishing-workflow draft is canonical (the `2026-12-14` draft is excluded), and unresolved `[TODO]` impact bullets are removed prior to approval while retaining honest prose noting unmeasured baselines.

**Why this priority**: Raw upstream pipeline candidates include incomplete `[TODO]` placeholders, duplicate repository drafts, and missing governance notices. Automated publication gating protects executive trust and keeps ongoing per-item curation under 3 minutes.

**Independent Test**: Place one approved, cleaned case study (with `PUBLIC` classification banner and copyright footer on disk) and one unapproved draft case study in the portfolio library, plus run validation against a test case study containing an unresolved `[TODO` marker or missing IP notice. Verify only the approved item publishes publicly at `/portfolio/<slug>/` (omitted from left sidebar navigation), site build/links succeed with zero warnings, and the incomplete approved item is rejected by validation.

**Acceptance Scenarios**:

1. **Given** a portfolio case study marked as draft, under review, or missing approval status, **When** the site is published and validated, **Then** the item is excluded from `/portfolio/` listings and site navigation without causing any broken-link errors.
2. **Given** an approved portfolio case study that still contains an unresolved `[TODO` marker, a rejected terminology variant, missing `PUBLIC` intellectual-property classification/copyright notices on disk, or duplicates an already-approved canonical entry for the same source repository, **When** publication validation runs, **Then** validation fails and blocks publication until resolved.
3. **Given** the initial launch batch from the upstream pipeline candidates, **When** curated for publication, **Then** the `2026-12-15` publishing-workflow case study is published as canonical (with the superseded `2026-12-14` draft excluded), unresolved `[TODO]` impact bullets are removed while keeping prose acknowledging unmeasured baselines, and CAS and Runner AI portfolio items coexist cleanly with links to their existing long-form narratives.

---

### User Story 4 - Legacy Link Continuity & Home Page Alignment (Priority: P4)

Visitors arriving via legacy `/selected-work/` URLs (bookmarks, external profiles, or prior references) are automatically forwarded to `/portfolio/` without encountering a dead page. Internal navigation, the Home page's featured work section (updated to `Portfolio` with a balanced 2+2 mix of BAT, BBC Studios, CAS Live Demo, and Publishing Workflow Live Demo plus an explicit "Explore Full Portfolio" link), and site discovery indexes route cleanly to `/portfolio/` with zero broken links.

**Why this priority**: Preserving continuity for existing `/selected-work/` references ensures external shares and discovery indexes never hit dead ends when `Selected Work` evolves into `Portfolio`, while the updated Home page immediately showcases both enterprise strategy and live hands-on execution.

**Independent Test**: Request `/selected-work/` and inspect the Home page, navigation links, architecture diagrams, and site discovery index. Verify `/selected-work/` forwards visitors automatically to `/portfolio/`, the Home page shows the `Portfolio` heading with the 2+2 featured cards and "Explore Full Portfolio" link, and all internal references resolve with zero broken-link errors.

**Acceptance Scenarios**:

1. **Given** a visitor navigates to the legacy `/selected-work/` URL, **When** the page loads, **Then** they are automatically redirected to `/portfolio/` without seeing a missing-page error.
2. **Given** a visitor browses the Home page, internal navigation, or the site discovery summary, **When** they view the featured work section and follow links to the portfolio section, **Then** the Home page displays the `Portfolio` heading with BAT, BBC Studios, CAS Live Demo, and Publishing Workflow Live Demo plus an "Explore Full Portfolio" link, and all references resolve cleanly with zero broken-link warnings.

---

### Edge Cases

- What happens when an approved portfolio item has no live demonstration? The Executive Proof Summary and landing card omit the live demonstration action cleanly without empty buttons or broken placeholders.
- What happens when an approved portfolio item omits an explicit card summary or evidence maturity tier in its metadata? Sensible defaults are derived consistently from the item's source origin, live-demonstration presence, and opening challenge statement.
- What happens when an approved portfolio item accidentally retains a `[TODO` marker, uses rejected terminology, or lacks required intellectual-property classification and copyright notices? Publication validation fails and blocks release before the page reaches the live site.
- What happens when a draft or review-stage portfolio item exists in the library alongside approved items? It remains unpublished and excluded from public listings and navigation without triggering missing-page or unlinked-file errors.
- What happens when two candidates share the same source repository? Publication curation flags/prevents unintended duplicate canonical entries so only the chosen canonical entry is published.
- What happens when wide system architecture diagrams are viewed on narrow mobile or tablet screens? Diagrams remain legible and horizontally navigable without clipping or shrinking text below readable scale.
- What happens when a visitor opens `/selected-work/` with or without a trailing slash? Both paths resolve cleanly and forward the visitor to `/portfolio/`.
- What happens if a maturity band (such as Architecture Blueprints) has zero approved items? That band is omitted cleanly from `/portfolio/` rather than rendering an empty section heading.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The site navigation MUST replace the `Selected Work` top-level entry with `Portfolio` at `/portfolio/`, maintaining the existing count of 7 top-level navigation entries, and MUST keep individual portfolio case studies hidden from the left sidebar navigation while resolving them at clean `/portfolio/<slug>/` URLs linked from `/portfolio/`.
- **FR-002**: The `/portfolio/` landing page MUST present content in two distinct tracks ordered with **Enterprise Transformation** (retaining BAT and BBC Studios engagements) first, followed by **Built Systems & Architecture Case Studies**.
- **FR-003**: Within **Built Systems & Architecture Case Studies**, the landing page MUST visually separate **Live Demos & Built Systems** (primary band, with `Live Demo` items pinned first and `Working System` items following, each ordered newest-first by date) from **Architecture Blueprints** (secondary band, ordered newest-first by date) so conceptual work never appears at equal maturity weight to built or deployed systems; any band with zero approved items MUST be omitted cleanly.
- **FR-004**: Each portfolio case-study card on `/portfolio/` MUST display the item's title, evidence maturity tier (`Live Demo`, `Working System`, or `Architecture Blueprint`), a concise summary, a link to the full case study, and a direct link to the live demonstration whenever one exists.
- **FR-005**: Each published portfolio case-study page MUST preserve the upstream 4-section editorial body order (*Challenge*, *My Approach*, *Results & Impact*, *Visual Assets / System Architecture*, plus optional *Live Demonstration*) without requiring manual restructuring of the upstream prose.
- **FR-006**: Each published portfolio case-study page MUST dynamically render an **Executive Proof Summary** above the *Challenge* section containing: the evidence maturity tier, the system/source origin, a primary action link to the live demonstration (when present), and a direct navigation link to the *System Architecture* visual.
- **FR-007**: Each published portfolio case-study page MUST support optional links to companion deep dives (related technical blog articles and existing long-form architecture narratives, including CAS and Runner AI) and MUST dynamically conclude with a subtle advisory call-to-action linking to the advisory brief and intro-call booking options.
- **FR-008**: The publishing workflow MUST expose a portfolio item publicly only when explicitly marked approved; items marked draft, under review, or missing approval status MUST be excluded from public listings and navigation without breaking site link integrity, and approved items MUST remain omitted from the left sidebar navigation.
- **FR-009**: Publication validation MUST block any approved portfolio item containing unresolved `[TODO` markers, rejected terminology variants, or missing the required on-disk `PUBLIC` intellectual-property classification banner and canonical copyright footer.
- **FR-010**: Publication curation MUST prevent unintended duplicate published portfolio entries representing the same source repository; for the initial launch batch, the `2026-12-15` publishing-workflow draft MUST be published as canonical and the superseded `2026-12-14` draft excluded.
- **FR-011**: For the initial launch batch, unresolved `[TODO]` impact bullets MUST be removed during curation before approval while retaining accurate prose noting where quantified baselines are not yet measured.
- **FR-012**: The legacy `/selected-work/` address MUST automatically redirect visitors to `/portfolio/` so existing bookmarks and external links remain functional.
- **FR-013**: All internal site links, Home page featured work entries (updated to a `Portfolio` heading with a balanced 2+2 mix of BAT, BBC Studios, CAS Live Demo, and Publishing Workflow Live Demo plus an "Explore Full Portfolio" link to `/portfolio/`), and site discovery indexes (such as the site directory summary for automated readers) MUST point to `/portfolio/` (or the corresponding `/portfolio/<slug>/` case study) and validate with zero broken links.
- **FR-014**: Where optional card summaries or evidence maturity tiers are omitted in an approved item's metadata, the publishing process MUST derive consistent defaults from the item's source origin, live-demonstration presence, and opening challenge text.

### Key Entities

- **Portfolio Case Study**: An evidence-led system or blueprint record with title, date, approval status, evidence maturity tier (`Live Demo`, `Working System`, `Architecture Blueprint`), source origin (repository or conceptual source), optional summary, optional live demonstration URL, optional companion deep-dive links, and fixed 4-section narrative body including a system architecture diagram.
- **Enterprise Engagement Summary**: A curated strategic leadership engagement (BAT, BBC Studios) linking from the Enterprise Transformation track of `/portfolio/` to its existing full narrative.
- **Companion Deep Dive**: An optional cross-reference from a portfolio case study to an existing long-form architecture narrative or technical blog article providing deeper context on the same system.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of published portfolio case studies pass strict site build, link integrity, canonical terminology, and intellectual-property governance validation with 0 unresolved `[TODO` markers and 0 unintended duplicate entries per source repository.
- **SC-002**: In a 90–120 second staging review with 3–5 representative peers or hiring contacts, at least 80% accurately identify the evidence maturity distinction (built/live systems vs. blueprints), locate a live demonstration, and navigate to a system architecture diagram without assistance.
- **SC-003**: Visitors on any published portfolio case study can reach the live demonstration (when present) or the system architecture visual in 1 click from the initial viewport without scrolling through the prose.
- **SC-004**: 100% of legacy requests to `/selected-work/` automatically land on `/portfolio/` with zero broken-link errors across internal pages and discovery indexes.
- **SC-005**: The site author can curate, approve, and publish a newly emitted, cleaned portfolio candidate in under 3 minutes without altering the upstream 4-section prose contract.
- **SC-006**: Post-launch visitor engagement (click-through from `/portfolio/` to live demonstrations, companion deep dives, and contact/advisory actions) is measurable via existing site analytics after deployment.

## Assumptions

- The upstream publishing workflow's 4-section editorial body contract remains unchanged; proof-first surfacing is handled during site presentation rather than rewriting upstream prose order.
- Interactive filtering, faceted search, and miniature diagram thumbnails on landing cards are explicitly out of scope for v1 and deferred until published case studies exceed ~12 items.
- Existing long-form essays under `Architecture & Governance` and `Tech Blog` remain in place without rewriting or automated reverse back-linking in v1.
- The portfolio remains a static, single-maintainer site aligned with Constitution Principle IV (preferring lightweight, native platform capabilities over heavy custom code or external runtime services).
- Baseline visitor traffic and conversion numbers from existing site analytics are not yet exported into the repository and will be captured alongside post-launch monitoring.

## Implementation Traceability

- `[A] src/scripts/portfolio_items.py:1` — Domain models, maturity-tier and summary derivation, deterministic band sorting, landing/item projection, and `PORT-001`–`PORT-006` governance validation (`FR-002`–`FR-010`, `FR-014`).
- `[A] src/scripts/mkdocs_hooks.py:1` — Approval filtering, `NOT_IN_NAV` inclusion for portfolio items and legacy redirect stub, and dynamic projection hooks (`FR-001`, `FR-005`–`FR-008`, `FR-012`).
- `[A] src/scripts/validate_governance.py:1` — Blocking CLI enforcement for `PORT-001`–`PORT-006` portfolio findings (`FR-009`, `FR-010`, `SC-001`).

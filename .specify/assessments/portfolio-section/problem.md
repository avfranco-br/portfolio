# Problem Definition: Portfolio Showcase for Evidence-Led Systems

- **Slug**: portfolio-section
- **Created**: 2026-12-15
- **Inputs used**: intake.md, research.md

## Problem Statement

Executive visitors and technical evaluators landing on `alexandrefranco.dev` currently see only five static August 2026 narratives with no live demonstrations or inline system diagrams, while nine newly generated, evidence-led case-study drafts remain unpublished in `tmp/portfolio-items/`. Because those drafts mix deployed systems with early conceptual blueprints, contain unresolved `[TODO]` placeholders and duplicate-repository entries, lack IP/governance metadata, and place architecture diagrams and live demo links at the bottom of 765–1,022-word documents, publishing them as-is would neither let time-constrained visitors verify hands-on credibility quickly nor meet the site's curation and governance standards.

## Affected Users & Stakeholders

- **Users**: Executive scanners (CTOs, advisory clients) — need to assess strategic transformation leadership and hands-on AI/architecture execution within a brief scan and decide whether to initiate an advisory conversation (per `research.md`, actual visitor behavior is currently unmeasured in the repo and marked as an assumption to verify).
- **Users**: Technical evaluators (hiring managers, principal architects, engineering peers) — need fast access to verifiable technical proof (architecture topologies, live demos, clear distinction between built systems and conceptual blueprints, and links to deeper technical evidence) without wading through uncurated drafts.
- **Stakeholders**: Alexandre Franco (Portfolio Owner & Author) — decides scope and publishing standards; needs a low-friction, governance-compliant way to surface recurring case studies from the upstream publishing pipeline without duplicating existing narratives or eroding site trust.

## Goals

- Provide a single, coherent portfolio destination connecting enterprise transformation engagements with hands-on, evidence-led built systems without crowding or fragmenting top-level navigation.
- Make high-trust proof signals — evidence maturity (deployed/built system vs. conceptual blueprint), live demonstrations, and architectural topology — immediately scannable within a ~2-minute visit while preserving full case-study depth and respecting the upstream publishing pipeline's fixed 4-section Markdown body contract.
- Ensure only curated, deduplicated, governance-compliant items reach the live site — blocking unresolved `[TODO]` placeholders, unintended repository duplicates, and missing IP/terminology compliance.
- Preserve continuity for existing site links and narratives while keeping ongoing per-item publishing effort low as new candidates arrive.

## Non-Goals

- Changing the upstream `ideas-to-life-publishing-workflow` 4-section Markdown body contract.
- Publishing raw pipeline dumps without curation, or presenting conceptual blueprints with equal maturity weight to live/deployed systems.
- Building interactive filtering, faceted search, or miniature diagram galleries before the published catalogue grows large enough to require them.
- Replacing or rewriting long-form narratives under `Architecture & Governance` (`docs/narratives/`) or articles under `Tech Blog` (`docs/tech-blog/`).
- Expanding top-level navigation with an additional tab or dropping existing links without continuity.

## Success Metrics

- **Publish-readiness and governance integrity (measurable):** 100% of published portfolio items pass strict build validation, terminology checks, and IP classification/footer governance, with 0 unresolved `[TODO]` markers and 0 unintended duplicate entries per repository (baseline: 0 of 9 current drafts in `tmp/portfolio-items/` meet IP governance; 7 of 9 contain `[TODO]` markers; 2 duplicate the same repository).
- **Rapid-scan proof discoverability (qualitative):** 3–5 representative peer or hiring-contact reviewers can accurately identify evidence maturity, locate a live demonstration, and find the system architecture during a 90–120 second skim (baseline: unknown — no usability check recorded in repo).
- **Visitor engagement and conversion (measurable):** Click-through from portfolio pages to live demonstrations, companion deep dives, and contact/advisory actions via Cloudflare Web Analytics (baseline: unknown — beacon is configured in `docs/js/cloudflare-insights.js`, but no baseline metrics are exported in the repo).
- **Ongoing curation effort (measurable):** Time to review, approve, and publish a newly emitted pipeline draft remains sustainably low, targeting under ~3 minutes per cleaned item (baseline: unknown — no portfolio publishing workflow currently exists).

## Cost of Inaction

Visitors to `alexandrefranco.dev` continue encountering only five static August 2026 narratives with zero live demonstrations and zero inline architecture diagrams, forcing evaluators to leave the site for `ideas-to-life.ai` or GitHub to find hands-on systems work — or assume the portfolio lacks recent, verifiable builds. Meanwhile, newly generated case studies accumulate unused in `tmp/portfolio-items/`, stranding upstream authoring effort and hiding the strongest current proof of execution.

## Open Questions

- [NEEDS CLARIFICATION: What do live Cloudflare Web Analytics currently show for traffic, engagement, and click-through on `/selected-work/`, `/narratives/*`, `/tech-blog/*`, and `/contact/`?]
- [NEEDS CLARIFICATION: Between the two `ideas-to-life-publishing-workflow` drafts (2026-12-14 vs. 2026-12-15), which is canonical, and how should CAS and Runner AI portfolio items coexist with existing narratives in `docs/narratives/`?]
- [NEEDS CLARIFICATION: How often will the upstream publishing pipeline emit new portfolio candidates, and can its frontmatter schema be extended to supply approval status, summary, or maturity tier?]
- [NEEDS CLARIFICATION: How should unresolved `[TODO: Add quantified impact]` bullets in draft items be handled prior to publication (remove vs. replace with observed structural outcomes)?]
- [NEEDS CLARIFICATION: Are external inbound links (LinkedIn, CV PDF, shared URLs) pointing to `/selected-work/` that require continuity or redirection if the section is renamed or restructured?]

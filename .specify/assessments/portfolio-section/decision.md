# Decision: Portfolio Showcase for Evidence-Led Systems

- **Slug**: portfolio-section
- **Decided**: 2026-12-15
- **Verdict**: go
- **Artifacts reviewed**: intake.md | research.md | problem.md | concept.md

## Scorecard

| Criterion | Rating | Justification |
|-----------|--------|---------------|
| Problem validity | strong | Directly observed gap: `docs/selected-work.md` holds 5 static Aug 2026 narratives with zero live demos or diagrams while 9 newly generated case studies (including 2 live demos and 9 Mermaid diagrams) sit unpublished in `tmp/portfolio-items/` and are not publish-ready raw. |
| Evidence strength | adequate | High-confidence cited evidence across draft inventory, governance rules, prior specs (`001`, `002`), and platform constraints (`research.md` overall: `medium`); visitor demand and CTA conversion baselines remain unmeasured (Cloudflare analytics not exported into the repo) and are explicitly acknowledged as assumptions to validate post-launch. |
| Value vs. inaction | strong | Inaction strands 9 authored case studies and 2 live demos outside the live site, keeping `alexandrefranco.dev` static and forcing evaluators off-site to verify hands-on AI and governance execution. |
| Feasibility / appetite | adequate | Option B fits within a `small` appetite (several days) on the existing static MkDocs Material stack using proven patterns (`specs/002-tech-blog-approval-status/`), with bounded uncertainty around legacy `/selected-work/` link continuity and keeping theme customization minimal. |
| Strategic fit | strong | Aligns with Portfolio Constitution Principles I (markdown-native, lightweight), II (SDD), III (CAS governance), IV (single-person maintainability, avoiding premature filtering/JS bloat — with a spec-time mandate to favor native Material features over heavy overrides), and V (Systems Thinking & Transparency via Mermaid diagrams and honest maturity tiering). |
| Risk posture | adequate | Core risks (unfinished `[TODO]` drafts, duplicate repo entries, blueprint-vs-built dilution, scope creep into filters/thumbnails, and MkDocs 2.0 override surface) are explicitly identified and mitigated by approval/completeness gating, maturity tiering, and strict scope boundaries. |

## Verdict & Rationale

**Verdict: GO.** The problem is real and immediate, inaction wastes existing upstream content and hides the site's strongest hands-on proof, and **Option B — Proof-First Unified Portfolio** delivers all four problem goals within a `small` appetite while aligning with the Portfolio Constitution. Evidence strength is rated `adequate` rather than `strong` because live Cloudflare visitor/conversion baselines have not yet been exported into the repository; keeping Option B strictly lean (`small` appetite, no premature filters or miniature diagram galleries, and prioritizing native MkDocs Material features over heavy theme overrides per Constitution Principle IV and the MkDocs 2.0 warning) keeps the investment proportionate to current evidence. The five open editorial and continuity questions are concrete and well-suited to resolution during `/speckit-specify` and `/speckit-clarify`.

## If go — Handoff to `/speckit-specify`

- **Problem**: Executive scanners and technical evaluators visiting `alexandrefranco.dev` see only five static August 2026 narratives with no live demonstrations or inline system diagrams, while nine newly generated, evidence-led case-study drafts sit unpublished in `tmp/portfolio-items/` with mixed maturity, unresolved `[TODO]` markers, duplicate-repository entries, missing IP/governance metadata, and diagrams/demos buried at the bottom of long pages.
- **Chosen approach**: **Option B — Proof-First Unified Portfolio** — evolve `Selected Work` into a unified top-level `Portfolio` destination (preserving legacy `/selected-work/` link continuity) organized into *Enterprise Transformation* and tiered *Built Systems & Architecture Case Studies* (*Live Demos & Built Systems* first, *Architecture Blueprints* second); preserve the upstream 4-section Markdown body contract while surfacing an executive proof header (evidence maturity tier, live demo action, architecture jump, optional companion deep-dive links) and closing advisory CTA, enforced by an approval and completeness gate blocking unapproved drafts, unresolved `[TODO]` markers, and unintended repository duplicates. Prioritize native MkDocs Material features and lightweight build-time projection over heavy theme overrides (Constitution Principle IV).
- **In scope / out of scope**:
  - *In scope*: Unified `Portfolio` section replacing `Selected Work` with legacy link continuity; two-track landing layout (*Enterprise Transformation* + tiered *Built Systems & Live Demos* / *Architecture Blueprints*); proof-first case-study presentation preserving the upstream 4-section body; optional cross-links to companion `Tech Blog` posts and closing advisory CTA; `status: approved` + zero-`[TODO]` + IP/terminology governance gate; home-page link alignment; initial curated, deduplicated batch from `tmp/portfolio-items/`.
  - *Out of scope*: Client-side filtering/faceted search (revisit at 12+ published items); miniature Mermaid diagram previews on landing cards; altering the upstream `ideas-to-life-publishing-workflow` 4-section Markdown contract; auto-publishing raw pipeline dumps; rewriting existing `Architecture & Governance` narratives or `Tech Blog` posts; automated reverse back-links; adding an 8th top-level nav tab.
- **Success metrics**: 100% of published portfolio items pass `mkdocs build --strict`, terminology checks, and IP banner/footer governance with 0 unresolved `[TODO]` markers and 0 unintended duplicate entries per repository; 3–5 peer/hiring-contact reviewers identify maturity tier, live demo, and system architecture in a 90–120 second staging skim; click-through to demos/deep dives/contact tracked via Cloudflare Web Analytics; recurring curation/approval effort stays under ~3 minutes per cleaned draft.
- **Carried-forward open questions**:
  - What do live Cloudflare Web Analytics currently show for traffic, engagement, and click-through on `/selected-work/`, `/narratives/*`, `/tech-blog/*`, and `/contact/`? (Baseline for post-launch comparison.)
  - Between the two `ideas-to-life-publishing-workflow` drafts (`2026-12-14` vs. `2026-12-15`), which is canonical, and how should CAS and Runner AI portfolio items coexist with existing narratives in `docs/narratives/`?
  - How often will the upstream publishing pipeline emit new portfolio candidates, and can its frontmatter schema supply approval status, summary, or maturity tier (or should defaults be inferred)?
  - How should unresolved `[TODO: Add quantified impact]` bullets in draft items be handled prior to approval (strip vs. replace with observed structural outcomes)?
  - Are external inbound links (LinkedIn, CV PDF, shared URLs) pointing to `/selected-work/` that require redirect/continuity behavior, and what lightweight static mechanism should preserve them without adding unnecessary dependencies?

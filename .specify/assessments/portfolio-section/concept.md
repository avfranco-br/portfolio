# Concept: Portfolio Showcase for Evidence-Led Systems

- **Slug**: portfolio-section
- **Created**: 2026-12-15
- **Recommended option**: Option B — Proof-First Unified Portfolio

## Options

### Option A — Minimal In-Place Curation (Smallest Thing That Could Work)
- **Sketch**: Keep the existing `Selected Work` section, tab label, and page route untouched. Manually clean, deduplicate, and publish only the 2–3 strongest built-system case studies as standard site pages linked from cards beneath the existing enterprise narratives, preserving their upstream 4-section prose order without a proof-first header, explicit maturity tiers, or automated build gating.
- **Appetite**: `small` (1–2 days)
- **Trade-offs**: Wins on near-zero technical surface area, zero route-continuity risk, and zero future theme-override migration exposure; delivers live demos and diagrams quickly. Sacrifices rapid-scan proof surfacing (demos and diagrams remain at the bottom of ~800–1,000-word pages), leaves conceptual blueprints unaddressed, and relies entirely on manual discipline to prevent unfinished `[TODO]` placeholders or duplicates as new pipeline drafts arrive.
- **Rabbit holes**: Ad-hoc manual cleanup per draft drifting into inconsistent formatting across items; gradual clutter on `Selected Work` as more case studies are added alongside older narratives covering overlapping systems (CAS, Runner AI).

### Option B — Proof-First Unified Portfolio
- **Sketch**: Evolve `Selected Work` into a unified top-level `Portfolio` destination (preserving continuity for legacy `Selected Work` links) organized into two clear tracks: *Enterprise Transformation* (executive engagements) and *Built Systems & Architecture Case Studies*, with the latter explicitly tiered into *Live Demos & Built Systems* first and *Architecture Blueprints* second. Each case study preserves the upstream 4-section Markdown body untouched while opening with a concise executive proof header (evidence maturity badge, primary live-demo action when available, direct jump to system architecture, optional companion deep-dive links) and closing with a subtle advisory call-to-action, backed by an approval and completeness gate that blocks unapproved drafts, unresolved `[TODO]` markers, and duplicate entries.
- **Appetite**: `small` (several days; uncertainty: medium — depends on how legacy link continuity and governance/publishing normalization are resolved without adding heavy dependencies)
- **Trade-offs**: Directly satisfies every stated goal — unifies enterprise leadership and hands-on builds without adding an 8th top-level tab, solves the 2-minute scanner reading-order mismatch while respecting the upstream body contract, protects trust through explicit maturity tiering and automated completeness checks, and keeps recurring curation fast. Sacrifices absolute minimal simplicity by introducing presentation customization and publishing-gate logic, carrying moderate future migration exposure if the underlying documentation platform changes theming/plugin behavior.
- **Rabbit holes**: Over-engineering ingestion automation or taxonomy before publishing volume justifies it; getting stuck debating how to reconcile overlapping narratives (CAS, Runner AI) instead of choosing one canonical summary + cross-link rule; letting legacy URL redirection creep into custom infrastructure work; prematurely adding filters or diagram thumbnails.

### Option C — Externalize to Ideas-to-Life (Do Nothing on Main Site)
- **Sketch**: Leave `Selected Work` and `alexandrefranco.dev` unchanged as a curated executive career narrative site, publish the pipeline-generated system case studies exclusively on the separate `ideas-to-life.ai` property (or GitHub), and rely on clearer outbound links from the home page and `Selected Work` to send technical evaluators there.
- **Appetite**: `small` (<1 day for copy/link refinement on this site; external site work unestimated/unknown)
- **Trade-offs**: Wins on zero added complexity, zero governance or route-continuity risk, and zero content overlap inside this repository. Sacrifices the core objective of proving hands-on build-and-govern credibility directly on `alexandrefranco.dev`: time-constrained executive and hiring visitors must leave the primary portfolio domain to discover live demos and governed architectures, and visitors who never click off-site see only static August 2026 narratives.
- **Rabbit holes**: Cross-domain brand fragmentation and duplicated maintenance if case studies end up partially mirrored across both sites anyway.

## Recommendation

Recommend **Option B — Proof-First Unified Portfolio**. Option C fails the core problem by leaving `alexandrefranco.dev` without direct hands-on proof, while Option A fixes content availability but fails both rapid-scan discoverability (architecture diagrams and live demonstrations stay buried at the bottom of long pages) and recurring publish-readiness governance (relying on manual effort to catch `[TODO]` placeholders and duplicates). Option B fits within a `small` appetite while directly addressing all four goals in `problem.md` — unified navigation without adding an 8th tab, <2-minute proof discoverability, strict completeness and maturity gating, and low-friction recurring curation — provided scope remains strictly bounded against the listed rabbit holes. Because live visitor conversion data is currently unmeasured (`research.md`), keeping Option B lean (`small` appetite) keeps the investment proportionate to current evidence confidence.

## Out of Scope (for the recommended option)

- Client-side filtering, faceted search, or tag browsers (defer until published case studies exceed ~12 items).
- Miniature Mermaid diagram previews on landing-page cards.
- Modifying the upstream `ideas-to-life-publishing-workflow` 4-section Markdown body contract.
- Auto-publishing raw pipeline dumps without human approval or `[TODO]` resolution.
- Rewriting or replacing existing long-form essays in `Architecture & Governance` or `Tech Blog`, or building automated reverse back-links from those sections.
- Adding an 8th top-level navigation tab.

## Assumptions to Validate

- **Rapid-scan credibility lift**: A top proof header (maturity badge, live demo action, architecture jump) measurably improves what executive and technical reviewers recall after a 90–120 second skim compared to the raw section order.
- **Maturity tiering builds rather than dilutes trust**: Showing *Live Demos & Built Systems* separately from *Architecture Blueprints* reinforces intellectual honesty rather than making blueprints feel like filler.
- **Recurring supply justifies a repeatable gate**: The upstream publishing pipeline will continue emitting new portfolio candidates regularly enough that a repeatable approval/completeness gate pays back its small setup cost.
- **Legacy link continuity is straightforward**: Any external or internal links pointing to `/selected-work/` can be preserved or cleanly redirected within the site's static hosting constraints.
- **Content overlap can be resolved cleanly before specification**: Canonical selection between duplicate `ideas-to-life-publishing-workflow` drafts, `[TODO]` cleanup policy, and coexistence rules with existing `CAS` and `Runner AI` narratives will be decided up front so specification stays crisp.

# Idea Research: Proof-First Portfolio Section

- **Slug**: portfolio-section
- **Created**: 2026-12-15
- **Evidence confidence (overall)**: medium *(high-confidence codebase and draft inventory evidence; low-confidence user demand and conversion evidence)*

## Users & Demand

- Cloudflare Web Analytics beacon is configured in `docs/js/cloudflare-insights.js`, so live traffic data exists in Cloudflare, but no visitor, scroll-depth, click-through, or CTA conversion metrics are stored in this repository (`specs/lighthouse-baseline.md` also records an empty baseline table) — [source: `docs/js/cloudflare-insights.js`, `specs/lighthouse-baseline.md`] (confidence: high)
- The dual target audience (executive scanners and technical evaluators) and the 2-minute credibility / advisory-call conversion goal are author-stated objectives rather than observed user research or inbound feedback recorded in the repository — [source: `architecture/portfolio-section.md`, `specs/001-portfolio-restructure/spec.md` | ASSUMPTION for actual visitor behavior] (confidence: low)
- Internal content supply signal is directly observed: the upstream publishing workflow has generated 9 templated portfolio drafts in `tmp/portfolio-items/` (dated 2026-12-14 and 2026-12-15, 765–1,022 words each) that currently have no published location on the site — [source: `tmp/portfolio-items/`] (confidence: high)

## Prior Art

- **Portfolio Look & Feel Restructure (`specs/001-portfolio-restructure/spec.md`, Aug 2026)** — Restructured `alexandrefranco.dev` from a wiki layout into an executive hero (`overrides/home.html`), `.grid.cards` navigation (`docs/index.md`, `docs/selected-work.md`), and standardized `Challenge / Approach / Outcome` narrative headings while explicitly requiring zero URL breakage — [source: `specs/001-portfolio-restructure/spec.md`, `overrides/home.html`, `docs/selected-work.md`] (confidence: high)
- **Tech Blog Approval Status Gate (`specs/002-tech-blog-approval-status/spec.md`, Aug 2026)** — Established `status: approved | draft | review` filtering in `src/scripts/mkdocs_hooks.py` (`on_files`) and validation in `src/scripts/validate_governance.py` (`validate_frontmatter_status`), keeping drafts in Git while excluding them from `mkdocs build --strict` output — [source: `specs/002-tech-blog-approval-status/spec.md`, `src/scripts/mkdocs_hooks.py`, `src/scripts/validate_governance.py`] (confidence: high)
- **Tech Blog Publishing Runbook (`.agents/skills/publish-tech-blog/SKILL.md`)** — Standardized manual/skill-assisted ingestion: frontmatter schema, IP classification banner placed after `# H1`, canonical copyright footer, index table entry, local `bash src/scripts/run_governance.sh` + `pytest`, and `[skip-governance]` convention for prose-only PRs under `.github/workflows/cas-validate-sdd.yml` — [source: `.agents/skills/publish-tech-blog/SKILL.md`] (confidence: high)
- **Mermaid Diagram Legibility Assessment (`.specify/assessments/mermaid-diagram-legibility/`, `docs/css/mermaid.css`, Sep 2026)** — Documented mobile SVG readability limits and added `min-width: 480px` horizontal scrolling below 768px, directly relevant because all 9 drafts in `tmp/portfolio-items/` include 10–23 node Mermaid `flowchart LR` diagrams — [source: `.specify/assessments/mermaid-diagram-legibility/`, `docs/css/mermaid.css`, `tmp/portfolio-items/`] (confidence: high)
- **Existing Content Overlaps (`docs/narratives/`, `docs/tech-blog/posts/`)** — `docs/narratives/cas.md` and `docs/narratives/runner-agentic-intelligence.md` already cover CAS and Runner AI (and are linked from `docs/selected-work.md`), while `docs/tech-blog/posts/` already contains deep-dive posts for career projection (`2026-08-07-career-projection-generator-evidence-bounded-career-projection.md`), claim linting (`2026-08-07-preventing-generative-over-claiming-with-claim-linting.md`), personal operating system (`2026-12-01-clickup-pos-read-only-ai-decision-architecture.md`), and deterministic diff/delta extraction (`2026-05-17-deterministic-delta-extraction-before-semantic-ai-analysis.md`) — [source: `docs/narratives/`, `docs/tech-blog/posts/`] (confidence: high)

## Market & Context

- **Current site experience / cost of doing nothing:** Today `docs/selected-work.md` presents 5 static narratives from Aug 2026 with zero live demo links and zero inline architecture diagrams, while `docs/tech-blog/index.md` lists 5–9 minute engineering essays; the 9 newly generated case studies (including 2 live Cloudflare Workers demos) remain unpublished in `tmp/portfolio-items/` — [source: `docs/selected-work.md`, `docs/tech-blog/index.md`, `tmp/portfolio-items/`] (confidence: high)
- **Current visitor workaround:** Evaluators seeking hands-on systems must click external links to `ideas-to-life.ai` or GitHub (`overrides/home.html`, `mkdocs.yml`), leaving `alexandrefranco.dev` without a unified narrative linking enterprise EA leadership to live builds — [source: `overrides/home.html`, `mkdocs.yml`] (confidence: medium)
- **Executive vs. technical reading expectations:** Hypothesis that promoting Evidence Tier, Live Demo CTA, and architecture anchor above a fixed 4-section template serves both 2-minute executive scanners and deep technical evaluators without separate audience views — [source: ASSUMPTION] (confidence: low)

## Data & Constraints

- **Draft inventory (`tmp/portfolio-items/`):** 9 Markdown files (765–1,022 words each); 5 repo-backed (`source_repo`: `ideas-to-life-cas`, `ideas-to-life-publishing-workflow` ×2, `interview-playbook-generator`, `jev-cv-jd-evaluator`) and 4 conceptual/thread-backed (`source`: 4 ChatGPT-derived blueprints). Only 2 of 9 include `## Live Demonstration`; 9 of 9 contain a Mermaid `System Architecture` diagram (10–23 nodes each); 7 of 9 contain unresolved `[TODO` markers (11 total); 0 of 9 include the required IP `Classification Level` banner or copyright footer; 0 of 9 violate `governance/terminology.yaml` — [source: `tmp/portfolio-items/`, `governance/terminology.yaml`] (confidence: high)
- **Governance & strict-build enforcement:** `src/scripts/validate_governance.py` enforces canonical terminology (`governance/terminology.yaml`), `Classification Level` banners, and copyright footers across all `docs/**/*.md` files; `mkdocs.yml` promotes link/nav warnings to build failures under `mkdocs build --strict` (`src/scripts/run_governance.sh`, `.github/workflows/portfolio-governance.yml`). Any `src/**` changes also trigger CAS SDD/TDD governance (`AGENTS.md`, `.github/workflows/cas-validate-sdd.yml`) — [source: `src/scripts/validate_governance.py`, `mkdocs.yml`, `AGENTS.md`, `.github/workflows/`] (confidence: high)
- **Platform & dependency limits:** Site runs `mkdocs 1.6.1` with `mkdocs-material[imaging]`, `mkdocs-roamlinks-plugin`, `mkdocs-minify-plugin`, and `pyyaml` (`requirements.txt`). `mkdocs-redirects` is not installed. `mkdocs.yml` already has 7 top-level navigation tabs. Legacy references to `selected-work` exist in `mkdocs.yml:108`, `docs/index.md:21`, `docs/diagrams/architecture.md:12`, `llms.txt:15`, and `tests/portfolio-ip-report.md:300` — [source: `requirements.txt`, `mkdocs.yml`, `docs/index.md`, `docs/diagrams/architecture.md`, `llms.txt`, `tests/portfolio-ip-report.md`] (confidence: high)

## Evidence Against the Idea

- **No observed demand or conversion baseline in the repo:** Cloudflare Web Analytics exists (`docs/js/cloudflare-insights.js`), yet no traffic, bounce, or CTA conversion data has been pulled to prove that the current `Selected Work` layout is losing advisory leads or failing technical evaluators — [source: `docs/js/cloudflare-insights.js`, `specs/lighthouse-baseline.md`] (confidence: high)
- **Content overlap & canonical-truth fragmentation:** `CAS` and `Runner AI` already have full narratives in `docs/narratives/`, and multiple other items overlap with published `docs/tech-blog/posts/` essays. Introducing another portfolio stream risks confusing readers and multiplying maintenance across three overlapping sections — [source: `docs/narratives/`, `docs/tech-blog/posts/`, `tmp/portfolio-items/`] (confidence: high)
- **Low publish-readiness of the initial batch (78% incomplete):** 7 of 9 drafts carry raw `[TODO]` placeholders, 2 duplicate the same repo (`ideas-to-life-publishing-workflow`), 4 are conceptual blueprints rather than shipped systems, and 0 of 9 carry required IP banners/footers. Manually curating 2–3 strongest items into existing `Selected Work` / `narratives/` could deliver most of the proof benefit without custom hooks or theme overrides — [source: `tmp/portfolio-items/`, `src/scripts/validate_governance.py`] (confidence: high)
- **Route-retirement friction:** Retiring `selected-work.md` touches 5 repo references (including `llms.txt`) and requires redirect handling without `mkdocs-redirects` installed — [source: `requirements.txt`, `llms.txt:15`, `mkdocs.yml:108`] (confidence: high)
- **Upstream MkDocs 2.0 compatibility warning:** `mkdocs build --strict` emits an official Material for MkDocs warning that MkDocs 2.0 removes the plugin system and breaks theme overrides (`overrides/`), meaning custom hooks and overrides increase future migration cost — [source: `mkdocs build --strict` output] (confidence: medium)

## Gaps & Open Questions

- [NEEDS CLARIFICATION: What do live Cloudflare Web Analytics show today for traffic, engagement, and click-through on `/selected-work/`, `/narratives/*`, `/tech-blog/*`, and `/contact/`?]
- [NEEDS CLARIFICATION: Which of the two `ideas-to-life-publishing-workflow` drafts (2026-12-14 vs. 2026-12-15) is canonical, and how should CAS and Runner AI portfolio items coexist with `docs/narratives/cas.md` and `docs/narratives/runner-agentic-intelligence.md`?]
- [NEEDS CLARIFICATION: How often will `ideas-to-life-publishing-workflow` emit new portfolio candidates (weekly, monthly, ad hoc), and can its upstream frontmatter schema be extended to emit `status`/`summary`/`evidence_tier`?]
- [NEEDS CLARIFICATION: How should unresolved `[TODO: Add quantified impact]` bullets be resolved before publication?]
- [NEEDS CLARIFICATION: Are external inbound links (LinkedIn, CV PDF, external shares) pointing to `/selected-work/` that require an HTTP/meta redirect?]

## Sources

No external URLs were fetched during this research pass; all evidence comes from local repository inspection:
- `architecture/portfolio-section.md`
- `tmp/portfolio-items/*.md` (all 9 draft files)
- `mkdocs.yml`, `requirements.txt`, `DESIGN.md`, `llms.txt`, `AGENTS.md`
- `docs/index.md`, `docs/selected-work.md`, `docs/narratives/`, `docs/tech-blog/`, `docs/js/cloudflare-insights.js`, `docs/css/mermaid.css`, `docs/diagrams/architecture.md`
- `overrides/home.html`
- `src/scripts/mkdocs_hooks.py`, `src/scripts/validate_governance.py`, `src/scripts/run_governance.sh`
- `governance/terminology.yaml`
- `.agents/skills/publish-tech-blog/SKILL.md`
- `specs/001-portfolio-restructure/spec.md`, `specs/002-tech-blog-approval-status/spec.md`, `specs/lighthouse-baseline.md`
- `.specify/assessments/mermaid-diagram-legibility/`
- `.github/workflows/`
- `tests/portfolio-ip-report.md`

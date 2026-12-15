# Phase 0 Technical Research: Proof-First Unified Portfolio Section

**Feature**: `007-portfolio-section` | **Date**: 2026-12-15 | **Spec**: [spec.md](spec.md)

This document resolves all technical design choices for implementing `007-portfolio-section` on the existing static MkDocs Material stack without introducing new third-party runtime dependencies or heavy theme overrides.

---

## 1. Proof-First Item Presentation Mechanism

- **Decision**: Implement proof-first case-study rendering via MkDocs's `on_page_markdown` hook in `src/scripts/mkdocs_hooks.py`, delegating pure formatting and data extraction to `src/scripts/portfolio_items.py`, styled with a dedicated lightweight stylesheet `docs/css/portfolio.css` built on native MkDocs Material CSS variables. Add zero new Jinja template overrides under `overrides/`.
- **Rationale**:
  - Directly honors Portfolio Constitution Principle IV (*"Prioritise native MkDocs Material features over custom overrides"*).
  - Keeps future MkDocs 2.0 migration exposure low (an active build warning flags `overrides/` and plugin breakage in MkDocs 2.0, so avoiding a custom `overrides/portfolio-item.html` minimizes template debt).
  - Leaves each approved case-study Markdown file on disk strictly preserving the upstream 4-section editorial body (`Challenge`, `My Approach`, `Results & Impact`, `Visual Assets / System Architecture`, optional `Live Demonstration`).
  - Makes the Executive Proof Summary, optional companion deep-dive strip, and closing advisory CTA 100% deterministic and unit-testable in `pytest` as pure Python string/model functions.
- **Alternatives considered**:
  - *Custom `overrides/portfolio-item.html` Jinja template*: Increases theme-coupling surface against MkDocs 2.0 and spreads presentation logic between Python hooks and Jinja templates.
  - *Manually rewriting each Markdown file to move diagrams/demos to the top*: Violates `FR-005` (breaks the upstream 4-section body contract and adds manual friction per item).

## 2. File Path & URL Routing (`/portfolio/<slug>/` Hidden from Sidebar)

- **Decision**: Store portfolio items directly at `docs/portfolio/<slug>.md` alongside `docs/portfolio/index.md`. Register only `- Portfolio: portfolio/index.md` in `mkdocs.yml` `nav:`. In `src/scripts/mkdocs_hooks.py` (`on_files`), filter out any `portfolio/*.md` file (except `index.md`) whose frontmatter `status` is not `approved`, and assign `file.inclusion = InclusionLevel.NOT_IN_NAV` to approved portfolio items (mirroring the existing `tech-blog` `NOT_IN_NAV` pattern).
- **Rationale**:
  - Native MkDocs `use_directory_urls` (enabled by default) maps `docs/portfolio/<slug>.md` directly to `/portfolio/<slug>/` with zero URL rewriting.
  - Keeping only `Portfolio: portfolio/index.md` in `mkdocs.yml` preserves the exact 7 top-level navigation tabs (`FR-001`), keeps individual case studies hidden from the left sidebar navigation (`FR-001`, `FR-008`), keeps approved items indexed by Material search, and avoids `omitted_files` warnings on draft exclusions under `mkdocs build --strict`.
  - Enables `<3 minute` publishing cadence (`SC-005`): adding an approved file never requires editing `mkdocs.yml`.
- **Alternatives considered**:
  - *Storing items under `docs/portfolio/items/<slug>.md`*: Produces `/portfolio/items/<slug>/` instead of `/portfolio/<slug>/` unless URLs are monkey-patched.
  - *Configuring a second Material `blog` plugin instance*: Material `blog` couples index rendering to chronological post feeds and pagination, conflicting with the two-track layout and maturity-tier pinning (`FR-002`, `FR-003`).

## 3. Landing Page Projection (`docs/portfolio/index.md`)

- **Decision**: Author the page banner, intro prose, and **Enterprise Transformation** track (`BAT`, `BBC Studios` `.grid.cards` + summaries) in `docs/portfolio/index.md`, followed by a single bounded marker `<!-- PORTFOLIO_ITEMS:AUTO -->`. At build time, `on_page_markdown` replaces that marker deterministically with the **Built Systems & Architecture Case Studies** section split into **Live Demos & Built Systems** (`Live Demo` items pinned first, then `Working System` items ordered newest-first by `date`) and **Architecture Blueprints** (ordered newest-first by `date`). Omit any maturity band that has zero approved items.
- **Rationale**:
  - Reuses the CAS-ratified `pattern-proposal-only-steering-projection` pattern (bounded marker projection) while preserving full editorial ownership of the Enterprise Transformation narrative.
  - Uses Material's native `.grid.cards` markdown extension (`attr_list` + `md_in_html`) already documented in `DESIGN.md` — matching `docs/index.md` and `docs/selected-work.md` visually without custom JS or card frameworks.
  - Eliminates index drift when items are approved, updated, or returned to `draft` status.
- **Alternatives considered**:
  - *Hand-maintained card grids in `docs/portfolio/index.md`*: Requires editing two files per item, risks sort-order mistakes, and breaks automatically hiding `draft` items.
  - *Client-side JavaScript card rendering from JSON*: Violates Constitution Principle I (markdown-native, lightweight) and degrades SEO/no-JS readability.

## 4. Legacy `/selected-work/` Continuity Without New Dependencies

- **Decision**: Retain `docs/selected-work.md` outside `mkdocs.yml` `nav:` (assigned `InclusionLevel.NOT_IN_NAV` in `on_files`, with frontmatter `hide: [navigation, toc]` and `search: { exclude: true }`). Populate it with a canonical `<link rel="canonical" href="https://alexandrefranco.dev/portfolio/">`, `<meta http-equiv="refresh" content="0; url=../portfolio/">`, lightweight JS fallback `window.location.replace("../portfolio/")`, an explicit clickable fallback link (`[Continue to Portfolio →](portfolio/index.md)`), and the required `PUBLIC` IP banner and copyright footer. Update all active internal references (`mkdocs.yml`, `docs/index.md`, `docs/diagrams/architecture.md`, `llms.txt`) to point to `/portfolio/`.
- **Rationale**:
  - Compiles natively to `site/selected-work/index.html`, so both `/selected-work` and `/selected-work/` resolve with HTTP 200 on GitHub Pages and redirect immediately to `../portfolio/` without adding `mkdocs-redirects` or modifying `requirements.txt`.
  - Assigning `InclusionLevel.NOT_IN_NAV` avoids `nav.omitted_files` info noise and keeps `/selected-work/` out of search results while passing `mkdocs build --strict` and `validate_governance.py`.
- **Alternatives considered**:
  - *Installing `mkdocs-redirects`*: Adds a third-party plugin dependency while MkDocs 2.0 warns against plugin growth.
  - *Deleting `docs/selected-work.md`*: Breaks external bookmarks and `FR-012` / `SC-004`.

## 5. Blocking Governance Gate & Initial Curation Policy

- **Decision**: Implement pure portfolio parsing and validation (`validate_portfolio_items`) in `src/scripts/portfolio_items.py` and invoke it from `src/scripts/validate_governance.py` (`main()`). Fail the validator (`sys.exit(1)`) on any blocking finding for `status: approved` items under `docs/portfolio/`:
  - `PORT-001`: Unresolved `[TODO` placeholder present anywhere in the file.
  - `PORT-002`: Missing or invalid on-disk `PUBLIC` IP classification banner or canonical copyright footer.
  - `PORT-003`: Rejected terminology variant per `governance/terminology.yaml`.
  - `PORT-004`: Missing required upstream 4-section headings (`## Challenge`, `## My Approach`, `## Results & Impact`, `## Visual Assets` + `### System Architecture`).
  - `PORT-005`: Duplicate `source_repo` across multiple `status: approved` items.
  - `PORT-006`: Missing required frontmatter (`title`, `date`, `status`, and `source_repo` or `source`) or invalid `evidence_tier` / `related_links` structure.
  Preserve existing `validate_ip_governance` and `validate_terminology` behavior for non-portfolio files so existing unit tests (`tests/test_validate_ip.py`, `tests/test_validate_terminology.py`) remain green.
- **Rationale**:
  - Enforces `FR-009`, `FR-010`, and `SC-001` deterministically in both local runs (`bash src/scripts/run_governance.sh`) and CI (`.github/workflows/portfolio-governance.yml`).
  - Separates pure deterministic validation logic (`portfolio_items.py`) from CLI orchestration (`validate_governance.py`), aligning with `pure-functional-health-evaluation` and `rule-grounded-compliance-evaluation`.
- **Alternatives considered**:
  - *Printing non-blocking warnings only*: Fails `FR-009` ("MUST block").
  - *Hard-failing on non-portfolio terminology warnings*: Would alter existing expected exit behavior outside the feature scope.

## 6. Repeatable Curation Runbook & Initial 8-Item Batch

- **Decision**: Create `.agents/skills/publish-portfolio-item/SKILL.md` (mirroring `.agents/skills/publish-tech-blog/SKILL.md`) to standardize promoting candidates from `tmp/portfolio-items/` to `docs/portfolio/<slug>.md` in under 3 minutes. Curate and publish the initial 8-item launch batch from `tmp/portfolio-items/`:
  - **Live Demos & Built Systems (4 items)**:
    1. `2026-12-15-continuous-architecture-governance-platform.md` (`Live Demo` — `ideas-to-life-cas`, linked to `narratives/cas.md`)
    2. `2026-12-15-explicit-editorial-reasoning-publishing-workflow.md` (`Live Demo` — canonical for `ideas-to-life-publishing-workflow`; `2026-12-14-publishing-pipeline-that-can-refuse.md` excluded per `FR-010`, linked to `tech-blog` claim-linting post)
    3. `2026-12-14-governed-career-projection-interview-playbooks.md` (`Working System` — `interview-playbook-generator`, linked to `tech-blog` career-projection & 4-layer posts)
    4. `2026-12-14-structured-fit-scoring-edge-evaluator.md` (`Working System` — `jev-cv-jd-evaluator`)
  - **Architecture Blueprints (4 items)**:
    5. `2026-12-15-chatgpt-career.md` (`Architecture Blueprint` — `SOP Automation Arch Reference`, linked to `sop/ai-augmented-architecture.md`)
    6. `2026-12-15-chatgpt-personal-operating-system.md` (`Architecture Blueprint` — `Cake And Juice & Op Model Chat`, linked to `tech-blog` ClickUp POS post)
    7. `2026-12-15-chatgpt-problem-first-ai.md` (`Architecture Blueprint` — `Research multi-agent system and tool-use controls`)
    8. `2026-12-15-chatgpt-runner-ai.md` (`Architecture Blueprint` — `Runner-Agentic Intelligence Experiment`, linked to `narratives/runner-agentic-intelligence.md`)
  For all curated items, strip `[TODO` bullets while retaining honest unmeasured-baseline prose (`FR-011`), add `status: approved`, `PUBLIC` banner after `# H1`, and canonical copyright footer.
- **Rationale**: Keeps curation deterministic, repeatable, and single-maintainer friendly (`SC-005`, Constitution Principle IV) without building unnecessary ingestion CLIs.
- **Alternatives considered**: *Building a Python ingestion CLI script*: Premature automation for a single-author periodic workflow.

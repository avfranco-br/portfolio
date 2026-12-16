# Implementation Plan: Proof-First Unified Portfolio Section

**Branch**: `007-portfolio-section` | **Date**: 2026-12-15 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/007-portfolio-section/spec.md`

## Summary

Evolve the existing `Selected Work` section (`docs/selected-work.md`) into a unified, proof-first `Portfolio` section at `/portfolio/` (`docs/portfolio/`), combining **Enterprise Transformation** narratives (BAT, BBC Studios) with tiered **Built Systems & Architecture Case Studies** (**Live Demos & Built Systems** pinned with `Live Demo` first, followed by **Architecture Blueprints**, each newest-first). Keep the upstream 4-section editorial body contract intact on disk while using a pure Python projection & governance module (`src/scripts/portfolio_items.py`), MkDocs build hooks (`src/scripts/mkdocs_hooks.py`), and lightweight Material CSS (`docs/css/portfolio.css`) to dynamically surface an Executive Proof Summary, optional companion deep-dive links, and a closing advisory CTA. Enforce `status: approved`, zero-`[TODO` completeness, canonical terminology, on-disk `PUBLIC` IP metadata, and `source_repo` uniqueness via `src/scripts/validate_governance.py`, while preserving `/selected-work/` continuity via a lightweight static redirect and aligning `docs/index.md`, `docs/diagrams/architecture.md`, and `llms.txt`.

## Technical Context

**Language/Version**: Python 3.13 (local `.venv`) / Python 3.12 (GitHub Actions CI) + Markdown + CSS
**Primary Dependencies**: `mkdocs` 1.6.1, `mkdocs-material[imaging]`, `mkdocs-roamlinks-plugin`, `mkdocs-minify-plugin`, `pyyaml` (zero new dependencies added to `requirements.txt`)
**Storage**: Git-tracked Markdown files and YAML frontmatter under `docs/portfolio/` (static site — no database)
**Testing**: `pytest` (`tests/`), `mkdocs build --strict`, `src/scripts/validate_governance.py`, and `bash src/scripts/run_governance.sh`
**Target Platform**: Static HTML/CSS site hosted on GitHub Pages (`https://alexandrefranco.dev/`)
**Project Type**: Static MkDocs Material documentation/portfolio site with Python build hooks and governance validators
**Performance Goals**: Zero extra client-side JavaScript or runtime APIs; preserve fast static build (<5s) and Lighthouse Performance ≥ 90 / Accessibility ≥ 95 / SEO ≥ 95
**Constraints**: Single-person maintainability (Constitution Principle IV); zero new Jinja template overrides (`overrides/`) to minimize MkDocs 2.0 migration risk; 7 top-level navigation tabs max; upstream 4-section Markdown body preserved untouched on disk
**Scale/Scope**: Initial curated batch of 8 portfolio case studies (4 Built Systems / Live Demos + 4 Architecture Blueprints) alongside 2 Enterprise Transformation narratives; designed to scale cleanly to ~15–20+ items without editing `mkdocs.yml`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle / Constraint | Pre-Design | Post-Design | Justification / Evidence |
|------------------------|------------|-------------|--------------------------|
| **I. Documentation-First** (markdown-native, git-friendly, avoid CSS/JS bloat) | PASS | PASS | Content stored as plain Markdown + YAML frontmatter; card grids use native Material `.grid.cards`; zero new JS; single small CSS file (`docs/css/portfolio.css`) using theme variables. |
| **II. Specification-Driven Development (SDD)** | PASS | PASS | Preceded by full Spec Kit assessment (`intake` → `research` → `problem` → `concept` → `decision`) and clarified `specs/007-portfolio-section/spec.md`. |
| **III. CAS Governance Operationalisation** | PASS | PASS | Follows CAS SDD/TDD workflow, reuses ratified patterns from `.cas/patterns/patterns-catalogue.yaml`, and extends `validate_governance.py` with deterministic checks. |
| **IV. Operational Simplicity & Sustainability** (single maintainer, native Material over custom overrides, no premature automation) | PASS | PASS | Zero new Jinja `overrides/` templates (uses `on_page_markdown` + native `.grid.cards`), zero new `requirements.txt` plugins, and a simple skill runbook (`.agents/skills/publish-portfolio-item/SKILL.md`) instead of premature CLI tooling. |
| **V. Systems Thinking & Transparency** | PASS | PASS | Preserves every case study's Mermaid architecture diagram, surfaces 1-click architecture navigation, and separates built/live systems from conceptual blueprints honestly. |
| **Technical Constraints** (static site only, no DB/CMS/APIs) | PASS | PASS | 100% static generation via MkDocs Material + GitHub Actions deployment. |

**Result**: **PASS** — zero Constitution violations.

## CAS Pattern Alignment & Governance Routing

- **Governance Path**: **Path A (Governed Reuse)** — no net-new architectural pattern or cross-boundary dependency is introduced.
- **Ratified Patterns Reused** (from `.cas/patterns/patterns-catalogue.yaml`):
  - `contract-first-architecture` & `typed-execution-context`: Typed dataclasses (`PortfolioItem`, `CompanionLink`, `PortfolioValidationFinding`) and explicit schemas (`contracts/`) decouple pure logic in `src/scripts/portfolio_items.py` from `mkdocs_hooks.py` and `validate_governance.py`.
  - `pure-functional-health-evaluation` & `rule-grounded-compliance-evaluation`: Deterministic, side-effect-free `PORT-001..PORT-006` validation rules operating over explicit inputs with cited rule codes.
  - `build-time-governance`: Blocks unapproved items (`status != approved`), unresolved `[TODO` markers, duplicate `source_repo`, and missing `PUBLIC` IP metadata during build/validation rather than after publication.
  - `pattern-proposal-only-steering-projection`: Bounded `<!-- PORTFOLIO_ITEMS:AUTO -->` marker inside `docs/portfolio/index.md` projects deterministic card bands without overwriting human-authored prose.
  - `deterministic-core-selective-augmentation`: 100% deterministic Python derivation/projection with zero LLM calls at site build time.

## Project Structure

### Documentation (this feature)

```text
specs/007-portfolio-section/
├── plan.md                                             # This file (/speckit-plan output)
├── research.md                                         # Phase 0 technical decisions
├── data-model.md                                       # Phase 1 entities, derivation & sorting rules
├── quickstart.md                                       # Phase 1 runnable end-to-end validation guide
├── checklists/
│   └── requirements.md                                 # Spec quality checklist
├── contracts/
│   ├── portfolio-item-frontmatter.schema.yaml          # Frontmatter & body contract
│   └── portfolio-projection-interface.md               # Python module & rendering contract
└── tasks.md                                            # Phase 2 output (/speckit-tasks — not created here)
```

### Files that change (Source Code, Content, Configuration, Skills & Tests)

```text
src/scripts/
├── portfolio_items.py          # [NEW] Pure parser, tier/summary derivation, sorter, HTML/MD projector, PORT-001..006 validator
├── mkdocs_hooks.py             # [MODIFY] Filter unapproved portfolio/*.md, set NOT_IN_NAV for items & selected-work.md, project index & proof strips
└── validate_governance.py      # [MODIFY] Run validate_portfolio_items() and exit non-zero on blocking portfolio findings

tests/
├── test_portfolio_items.py     # [NEW] Unit & integration tests (TDD-first) for parsing, sorting, projection, and PORT-001..006 gates
└── test_mkdocs_hooks_portfolio.py # [NEW] Hook tests for approval filtering, NOT_IN_NAV inclusion, and in-memory markdown injection

docs/
├── index.md                    # [MODIFY] Rename Selected Work -> Portfolio, balanced 2+2 featured grid, Explore Full Portfolio link
├── selected-work.md            # [MODIFY] Lightweight static redirect page to ../portfolio/ (with PUBLIC banner & footer)
├── css/
│   └── portfolio.css           # [NEW] Material-variable styles for .portfolio-proof-strip, tier badges, .portfolio-cta
├── diagrams/
│   └── architecture.md         # [MODIFY] Update docs/selected-work.md reference to docs/portfolio/index.md
└── portfolio/
    ├── index.md                # [NEW] Two-track Portfolio landing page (Enterprise Transformation + <!-- PORTFOLIO_ITEMS:AUTO -->)
    ├── 2026-12-15-continuous-architecture-governance-platform.md        # [NEW] Approved Live Demo (ideas-to-life-cas)
    ├── 2026-12-15-explicit-editorial-reasoning-publishing-workflow.md   # [NEW] Approved Live Demo (ideas-to-life-publishing-workflow, canonical)
    ├── 2026-12-14-governed-career-projection-interview-playbooks.md     # [NEW] Approved Working System (interview-playbook-generator)
    ├── 2026-12-14-structured-fit-scoring-edge-evaluator.md              # [NEW] Approved Working System (jev-cv-jd-evaluator)
    ├── 2026-12-15-chatgpt-career.md                                     # [NEW] Approved Architecture Blueprint
    ├── 2026-12-15-chatgpt-personal-operating-system.md                  # [NEW] Approved Architecture Blueprint
    ├── 2026-12-15-chatgpt-problem-first-ai.md                           # [NEW] Approved Architecture Blueprint
    └── 2026-12-15-chatgpt-runner-ai.md                                  # [NEW] Approved Architecture Blueprint

mkdocs.yml                      # [MODIFY] Replace Selected Work tab with Portfolio: portfolio/index.md; register css/portfolio.css
llms.txt                        # [MODIFY] Update Selected Work link/summary to /portfolio/
src/skills/publish-portfolio-item/
└── SKILL.md                    # [NEW] Repeatable <3-minute portfolio curation runbook (deployed to .agents/skills/)
```

**Structure Decision**: Reuse the repository's existing `src/scripts/`, `tests/`, `docs/`, and `.agents/skills/` layout directly. Store approved and draft case studies flat under `docs/portfolio/<slug>.md` so MkDocs natively serves them at `/portfolio/<slug>/` while keeping them excluded from left sidebar navigation (`InclusionLevel.NOT_IN_NAV`).

## Order of Work

1. **Slice 1 — TDD Core & Governance Rules (`tests/test_portfolio_items.py` → `src/scripts/portfolio_items.py`)**:
   - Write failing tests covering frontmatter parsing, evidence-tier & fallback summary derivation, deterministic sorting (`Live Demo` pinned → `Working System` newest-first → `Architecture Blueprint` newest-first, empty-band omission), index marker projection, proof-strip/CTA injection preserving 4-section prose order, and `PORT-001..PORT-006` blocking validation.
   - Implement `src/scripts/portfolio_items.py` until Slice 1 tests pass cleanly.
2. **Slice 2 — MkDocs Hooks & Governance CLI Integration (`tests/test_mkdocs_hooks_portfolio.py` → `src/scripts/mkdocs_hooks.py`, `src/scripts/validate_governance.py`)**:
   - Write failing tests for `on_files` (excluding unapproved `portfolio/*.md`, marking approved items and `selected-work.md` as `NOT_IN_NAV`) and `on_page_markdown` (index projection + item proof-strip/CTA rendering), plus CLI non-zero exit on blocking portfolio findings.
   - Update `src/scripts/mkdocs_hooks.py` and `src/scripts/validate_governance.py` without breaking existing `tech-blog` hooks or `tests/test_validate_ip.py` / `tests/test_validate_terminology.py`.
3. **Slice 3 — Styling, Unified IA, Curated Content & Legacy Continuity (`docs/`, `mkdocs.yml`, `llms.txt`)**:
   - Add `docs/css/portfolio.css` and register it + `Portfolio: portfolio/index.md` in `mkdocs.yml`.
   - Create `docs/portfolio/index.md` (Enterprise Transformation track + `<!-- PORTFOLIO_ITEMS:AUTO -->`) and curate/promote the 8 canonical case studies from `tmp/portfolio-items/` (stripping `[TODO]` bullets, preserving unmeasured-baseline prose, adding `status: approved`, `PUBLIC` banner, canonical copyright footer, and companion `related_links` for CAS, Runner AI, and Tech Blog posts; excluding superseded `2026-12-14-publishing-pipeline-that-can-refuse.md`).
   - Convert `docs/selected-work.md` into the static redirect stub (`NOT_IN_NAV`), update `docs/index.md` (balanced 2+2 Portfolio grid + `Explore Full Portfolio` link), and update `docs/diagrams/architecture.md` and `llms.txt`.
4. **Slice 4 — Curation Runbook & End-to-End Verification (`.agents/skills/publish-portfolio-item/SKILL.md`)**:
   - Add the `<3-minute` curation runbook skill.
   - Execute full test suite, strict MkDocs build, governance validator, rendered HTML inspection (`quickstart.md`), and CAS governance verification.

## Risks & Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| *None* | *No Constitution violations* | *Design uses native MkDocs Material `.grid.cards`, pure Python hooks, and zero new Jinja overrides or external dependencies.* |

**Operational Risks & Mitigations**:
- **MkDocs 2.0 compatibility warning**: Mitigated by avoiding custom Jinja templates (`overrides/portfolio-item.html`) and keeping presentation injection isolated inside `src/scripts/portfolio_items.py` + `docs/css/portfolio.css`.
- **Backwards compatibility with existing governance tests**: `validate_governance.py` must continue passing `tests/test_validate_ip.py` and `tests/test_validate_terminology.py` while failing with non-zero exit code only on blocking `PORT-001..PORT-006` portfolio findings.
- **Mobile Mermaid legibility across 10–23 node diagrams**: Existing `docs/css/mermaid.css` horizontal-scroll rules apply automatically; verified during rendered build inspection.
- **Missing `docs/portfolio/` links under `--strict`**: Guarded by validating `related_links` paths in `PORT-006` and verifying `mkdocs build --strict` exits `0`.

## Proof & Verification

Run all checks after final edits (and follow `specs/007-portfolio-section/quickstart.md`):

```bash
# 1. Unit & integration test suite
.venv/bin/pytest tests/ -v

# 2. Full strict build, favicon check & portfolio governance gate
bash src/scripts/run_governance.sh

# 3. CAS architectural lint & diff verification
cas governance lint --target-dir .
cas governance verify-diff --target-dir .
```

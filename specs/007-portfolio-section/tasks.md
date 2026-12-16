---

description: "Dependency-ordered TDD task list for Proof-First Unified Portfolio Section"
---

# Tasks: Proof-First Unified Portfolio Section

**Input**: Design documents from `/specs/007-portfolio-section/` (`plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/portfolio-item-frontmatter.schema.yaml`, `contracts/portfolio-projection-interface.md`, `quickstart.md`)

**Tests**: Mandatory TDD workflow per `AGENTS.md` Mandate #5 — failing unit and hook tests under `tests/` MUST be written before modifying or creating production code under `src/`.

**Organization**: Tasks are grouped by user story (`US1`–`US4`) in priority order so each story can be implemented, tested, and verified independently.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: User story label (`[US1]`, `[US2]`, `[US3]`, `[US4]`) — used in User Story phases only
- Every task includes exact repository file paths

## Path Conventions

- Python modules: `src/scripts/`
- Tests: `tests/`
- Documentation & styling: `docs/`, `mkdocs.yml`, `llms.txt`
- Curation skills: `src/skills/` (deployed to `.agents/skills/`)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm clean test baseline and prepare shared portfolio styling and directory layout.

- [X] T001 Invoke `cas-add-or-modify-feature`, run `cas governance route-plan --target-dir .`, verify existing test suite baseline passes via `.venv/bin/pytest tests/`, and create portfolio directory `docs/portfolio/`
- [X] T002 [P] Create Material-variable stylesheet for Executive Proof Summary, maturity tier badges, and closing advisory CTA in `docs/css/portfolio.css`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core domain models, parser, derivation rules, and deterministic sorting shared by all user stories.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [X] T003 Write failing unit tests for `PortfolioItem`, `CompanionLink`, `EvidenceTier` derivation, `Live Demonstration` link extraction, fallback `summary` extraction, and deterministic band sorting in `tests/test_portfolio_items.py`
- [X] T004 Implement frozen dataclasses (`CompanionLink`, `PortfolioItem`, `PortfolioValidationFinding`), `is_approved_portfolio_item`, and `parse_portfolio_item` in `src/scripts/portfolio_items.py`
- [X] T005 Implement `load_approved_portfolio_items` and deterministic band sorting (`Live Demo` pinned → `Working System` newest-first → `Architecture Blueprint` newest-first, tie-broken by `slug`) in `src/scripts/portfolio_items.py` and verify Phase 2 tests pass

**Checkpoint**: Foundation ready — user story implementation can now proceed in priority order or parallel across independent stories.

---

## Phase 3: User Story 1 - Unified Two-Track Portfolio Landing Experience (Priority: P1) 🎯 MVP

**Goal**: Replace `Selected Work` with a unified `Portfolio` top-level tab at `/portfolio/` (preserving 7 total tabs), display **Enterprise Transformation** first followed by tiered **Built Systems & Architecture Case Studies** (**Live Demos & Built Systems** before **Architecture Blueprints**, empty bands omitted), and expose approved case studies at `/portfolio/<slug>/` hidden from left sidebar navigation.

**Independent Test**: Navigate to `/portfolio/`. Verify top navigation shows `Portfolio` in place of `Selected Work` at 7 top-level tabs, individual case studies stay hidden from left sidebar navigation while resolving at `/portfolio/<slug>/`, and `/portfolio/` renders **Enterprise Transformation** first, **Live Demos & Built Systems** second (Live Demos pinned first, newest-first), and **Architecture Blueprints** third (newest-first).

### Tests for User Story 1 ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T006 [P] [US1] Write failing unit tests for `render_portfolio_index_sections` and `project_portfolio_index` (two bands, Live Demo pinning, newest-first ordering, empty-band omission, card links) in `tests/test_portfolio_items.py`
- [X] T007 [P] [US1] Write failing hook tests for `on_files` (excluding non-approved `portfolio/*.md`, marking approved items `NOT_IN_NAV`) and `on_page_markdown` (`portfolio/index.md` marker projection) in `tests/test_mkdocs_hooks_portfolio.py`

### Implementation for User Story 1

- [X] T008 [US1] Implement `render_portfolio_index_sections` and `project_portfolio_index` (`<!-- PORTFOLIO_ITEMS:AUTO -->`) in `src/scripts/portfolio_items.py`
- [X] T009 [US1] Update `on_files` and add `on_page_markdown` index projection plus `portfolio/*.md` approval/`NOT_IN_NAV` filtering in `src/scripts/mkdocs_hooks.py`
- [X] T010 [US1] Create unified two-track Portfolio landing page with `PUBLIC` banner, Enterprise Transformation track (BAT, BBC Studios), `<!-- PORTFOLIO_ITEMS:AUTO -->` marker, and canonical copyright footer in `docs/portfolio/index.md`
- [X] T011 [US1] Replace `Selected Work: selected-work.md` with `Portfolio: portfolio/index.md` (preserving 7 top-level tabs) and register `css/portfolio.css` under `extra_css` in `mkdocs.yml`

**Checkpoint**: User Story 1 is functional and independently testable as the MVP landing experience.

---

## Phase 4: User Story 2 - Proof-First Case Study Scanning & Conversion Path (Priority: P2)

**Goal**: Dynamically render an **Executive Proof Summary** above `## Challenge` (evidence maturity tier, source origin, conditional Live Demo primary button, `#system-architecture` jump link), optional **Companion Deep Dives**, and a closing advisory CTA on every approved portfolio case study while preserving the upstream 4-section prose order untouched on disk.

**Independent Test**: Open one approved portfolio case study with a live demonstration and companion deep dives and one without a live demonstration. Verify the Executive Proof Summary renders above `## Challenge`, conditional Live Demo action omits cleanly when absent, `#system-architecture` jump link works, upstream 4-section order stays intact, companion links render, and the closing advisory CTA appears above the copyright footer.

### Tests for User Story 2 ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T012 [P] [US2] Write failing unit tests for `render_portfolio_item_page` (Executive Proof Summary above `## Challenge`, conditional Live Demo CTA omission, `#system-architecture` jump link, preserved 4-section body order, optional Companion Deep Dives, closing Advisory CTA before copyright footer) in `tests/test_portfolio_items.py`
- [X] T013 [P] [US2] Write failing hook tests for `on_page_markdown` dynamic proof-strip and CTA rendering on approved `portfolio/<slug>.md` pages in `tests/test_mkdocs_hooks_portfolio.py`

### Implementation for User Story 2

- [X] T014 [US2] Implement `render_portfolio_item_page` (Executive Proof Summary, optional Companion Deep Dives, Closing Advisory CTA) in `src/scripts/portfolio_items.py`
- [X] T015 [US2] Wire `render_portfolio_item_page` into `on_page_markdown` for approved `portfolio/*.md` pages in `src/scripts/mkdocs_hooks.py`

**Checkpoint**: User Stories 1 and 2 work together cleanly; scanners can inspect maturity, architecture, and demos in one click from the top of any case study.

---

## Phase 5: User Story 3 - Governed Curation, Approval & Completeness Gate (Priority: P3)

**Goal**: Enforce blocking `PORT-001`–`PORT-006` validation on `status: approved` portfolio items (`[TODO` block, on-disk `PUBLIC` banner/footer, canonical terminology, 4-section + Mermaid structure, unique `source_repo`, frontmatter/`related_links` validity), curate and publish the 8 canonical launch items from `tmp/portfolio-items/`, and document the repeatable `<3-minute` curation runbook.

**Independent Test**: Place an approved clean item and an unapproved draft item in `docs/portfolio/`, run governance validation against valid and invalid (`[TODO`, missing IP notice, duplicate `source_repo`) fixtures, and verify only the approved clean item publishes, unapproved drafts do not break `mkdocs build --strict`, and invalid approved fixtures cause non-zero failure in `src/scripts/validate_governance.py`.

### Tests for User Story 3 ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T016 [P] [US3] Write failing unit tests for `validate_portfolio_items` covering `PORT-001`–`PORT-006` (`[TODO`, `PUBLIC` banner/footer, terminology, 4-section structure + Mermaid, duplicate `source_repo` across approved items, frontmatter/`related_links` file existence and `status: approved` check for `tech-blog/` targets), non-blocking draft exclusion, and `validate_governance.py` `main()` CLI non-zero exit on blocking portfolio findings vs. exit `0` on clean docs in `tests/test_portfolio_items.py`

### Implementation for User Story 3

- [X] T017 [US3] Implement `validate_portfolio_items` (`PORT-001`–`PORT-006`, verifying `related_links` target existence and `status: approved` for `tech-blog/` targets) in `src/scripts/portfolio_items.py`
- [X] T018 [US3] Integrate `validate_portfolio_items` into `main()` with non-zero exit on blocking portfolio findings while preserving backwards-compatible non-portfolio checks in `src/scripts/validate_governance.py`
- [X] T019 [P] [US3] Curate and publish canonical CAS Live Demo case study (remove `[TODO]` bullets, keep unmeasured-baseline prose, add `status: approved`, `PUBLIC` banner, canonical footer, and companion links to `narratives/cas.md` and `tech-blog/posts/2026-05-17-deterministic-delta-extraction-before-semantic-ai-analysis.md`) from `tmp/portfolio-items/2026-12-15-continuous-architecture-governance-platform.md` to `docs/portfolio/2026-12-15-continuous-architecture-governance-platform.md`
- [X] T020 [P] [US3] Curate and publish canonical Publishing Workflow Live Demo case study (excluding superseded `2026-12-14-publishing-pipeline-that-can-refuse.md`; remove `[TODO]` bullets, add `status: approved`, `PUBLIC` banner, canonical footer, and companion link to claim-linting Tech Blog post) from `tmp/portfolio-items/2026-12-15-explicit-editorial-reasoning-publishing-workflow.md` to `docs/portfolio/2026-12-15-explicit-editorial-reasoning-publishing-workflow.md`
- [X] T021 [P] [US3] Curate and publish Career Projection Working System case study (add `status: approved`, `PUBLIC` banner, canonical footer, and companion links to career-projection and 4-layer Tech Blog posts) from `tmp/portfolio-items/2026-12-14-governed-career-projection-interview-playbooks.md` to `docs/portfolio/2026-12-14-governed-career-projection-interview-playbooks.md`
- [X] T022 [P] [US3] Curate and publish Structured Fit Scoring Working System case study (remove `[TODO]` bullets, add `status: approved`, `PUBLIC` banner, canonical footer) from `tmp/portfolio-items/2026-12-14-structured-fit-scoring-edge-evaluator.md` to `docs/portfolio/2026-12-14-structured-fit-scoring-edge-evaluator.md`
- [X] T023 [P] [US3] Curate and publish Evidence-Led Delivery Automation Architecture Blueprint (remove `[TODO]` bullet, add `status: approved`, `PUBLIC` banner, canonical footer, and companion link to `sop/ai-augmented-architecture.md`) from `tmp/portfolio-items/2026-12-15-chatgpt-career.md` to `docs/portfolio/2026-12-15-chatgpt-career.md`
- [X] T024 [P] [US3] Curate and publish Personal Operating System Architecture Blueprint (remove `[TODO]` bullet, add `status: approved`, `PUBLIC` banner, canonical footer, and companion link to the approved ClickUp POS Tech Blog post) from `tmp/portfolio-items/2026-12-15-chatgpt-personal-operating-system.md` to `docs/portfolio/2026-12-15-chatgpt-personal-operating-system.md`
- [X] T025 [P] [US3] Curate and publish Problem-First Research Agent Architecture Blueprint (remove `[TODO]` bullet, add `status: approved`, `PUBLIC` banner, canonical footer) from `tmp/portfolio-items/2026-12-15-chatgpt-problem-first-ai.md` to `docs/portfolio/2026-12-15-chatgpt-problem-first-ai.md`
- [X] T026 [P] [US3] Curate and publish Runner Agentic Intelligence Architecture Blueprint (remove `[TODO]` bullet, add `status: approved`, `PUBLIC` banner, canonical footer, and companion link to `narratives/runner-agentic-intelligence.md`) from `tmp/portfolio-items/2026-12-15-chatgpt-runner-ai.md` to `docs/portfolio/2026-12-15-chatgpt-runner-ai.md`
- [X] T027 [P] [US3] Create repeatable `<3-minute` curation runbook skill in `src/skills/publish-portfolio-item/SKILL.md` and deploy to `.agents/skills/publish-portfolio-item/SKILL.md`

**Checkpoint**: All 8 curated case studies are live, deduplicated, and protected by deterministic governance validation.

---

## Phase 6: User Story 4 - Legacy Link Continuity & Home Page Alignment (Priority: P4)

**Goal**: Preserve automatic forwarding from `/selected-work/` to `/portfolio/` without new plugins, update the Home page featured work section to `Portfolio` with a balanced 2+2 highlight + `Explore Full Portfolio` link, and update `docs/diagrams/architecture.md` and `llms.txt` references.

**Independent Test**: Inspect `site/selected-work/index.html` and confirm redirect metadata/canonical link/fallback link to `../portfolio/`; inspect `site/index.html` for `Portfolio` heading, balanced 2+2 cards (BAT, BBC Studios, CAS Live Demo, Publishing Workflow Live Demo), and `Explore Full Portfolio` link; inspect `docs/diagrams/architecture.md` and `llms.txt`; verify `mkdocs build --strict` exits 0.

### Tests for User Story 4 ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T028 [P] [US4] Write failing hook test confirming `selected-work.md` remains built with `InclusionLevel.NOT_IN_NAV` in `tests/test_mkdocs_hooks_portfolio.py`

### Implementation for User Story 4

- [X] T029 [US4] Mark `selected-work.md` as `InclusionLevel.NOT_IN_NAV` in `src/scripts/mkdocs_hooks.py` and convert `docs/selected-work.md` into the static redirect stub to `../portfolio/` (keeping redirect markup compact so the `PUBLIC` banner sits within the first 500 chars of the body for `validate_ip_governance`, plus canonical link, meta refresh, JS fallback, clickable fallback, and canonical footer)
- [X] T030 [P] [US4] Update Home page featured section heading to `Portfolio`, update cards to balanced 2+2 mix (BAT, BBC Studios, CAS Live Demo, Publishing Workflow Live Demo), and add `Explore Full Portfolio` link to `portfolio/index.md` in `docs/index.md`
- [X] T031 [P] [US4] Update `docs/selected-work.md` reference to `docs/portfolio/index.md` in `docs/diagrams/architecture.md`
- [X] T032 [P] [US4] Update Selected Work link and summary to `/portfolio/` in `llms.txt`

**Checkpoint**: Legacy `/selected-work/` URLs, Home page, internal diagrams, and `llms.txt` all resolve cleanly to `/portfolio/`.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: End-to-end validation across unit tests, strict MkDocs build, IP/terminology governance, rendered HTML inspection, and CAS governance.

- [X] T033 Run full unit and integration test suite via `.venv/bin/pytest tests/ -v` and verify zero regressions across all test files in `tests/`
- [X] T034 Run full strict MkDocs build and governance validation via `bash src/scripts/run_governance.sh` and inspect rendered HTML outputs per `specs/007-portfolio-section/quickstart.md`
- [X] T035 Run CAS governance compliance checks via `cas governance lint --target-dir .`, `cas governance verify-diff --target-dir .`, `cas governance review-pr --target-dir .`, and the read-only Fresh-Context Verifier subagent (`.agents/subagents/verifier.md`) across all modified files

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — starts immediately.
- **Foundational (Phase 2)**: Depends on Phase 1 (`T001`) — BLOCKS all user stories (`US1`–`US4`).
- **User Story 1 (Phase 3)**: Depends on Phase 2 completion (`T005`). Delivers MVP.
- **User Story 2 (Phase 4)**: Depends on Phase 2 completion (`T005`) and shares `src/scripts/portfolio_items.py` / `src/scripts/mkdocs_hooks.py` with US1 (sequence `T014` after `T008`, `T015` after `T009`).
- **User Story 3 (Phase 5)**: Validation tasks (`T016`–`T018`) depend on Phase 2 (`T005`) and sequence `T017` after `T014`; content curation tasks (`T019`–`T026`) and skill runbook (`T027`) depend on `T001` (`docs/portfolio/` exists) and can run in parallel once US1/US2/US3 validation wiring is ready (prior to `T033`–`T035`).
- **User Story 4 (Phase 6)**: `T028`–`T029` depend on `T009` (`mkdocs_hooks.py`) and `T010` (`docs/portfolio/index.md`); `T030` depends on `T010` and `T019`–`T020` (target links exist); `T031`–`T032` can run in parallel after `T010`.
- **Polish (Phase 7)**: Depends on Phases 1–6 completion.

### Within Each User Story

- Tests (`T003`, `T006`, `T007`, `T012`, `T013`, `T016`, `T028`) MUST be written and confirmed failing before writing/modifying production code in `src/`
- Pure logic in `src/scripts/portfolio_items.py` before hook/CLI wiring (`src/scripts/mkdocs_hooks.py`, `src/scripts/validate_governance.py`)
- Curated Markdown pages and internal link updates after landing page (`docs/portfolio/index.md`) and `mkdocs.yml` structure are in place

### Parallel Opportunities

- `T002` (`docs/css/portfolio.css`) can run alongside `T001`/`T003`.
- `T006` and `T007` (US1 unit + hook tests) can run in parallel; `T012` and `T013` (US2 tests) can run in parallel.
- `T019`–`T027` (all 8 curated portfolio files + `src/skills/publish-portfolio-item/SKILL.md`) touch independent files and can run in parallel.
- `T030`, `T031`, and `T032` (`docs/index.md`, `docs/diagrams/architecture.md`, `llms.txt`) touch independent files and can run in parallel.

---

## Parallel Example: User Story 3 Content Curation

```text
# Curate all 8 canonical portfolio items + runbook in parallel (independent target files):
T019: docs/portfolio/2026-12-15-continuous-architecture-governance-platform.md
T020: docs/portfolio/2026-12-15-explicit-editorial-reasoning-publishing-workflow.md
T021: docs/portfolio/2026-12-14-governed-career-projection-interview-playbooks.md
T022: docs/portfolio/2026-12-14-structured-fit-scoring-edge-evaluator.md
T023: docs/portfolio/2026-12-15-chatgpt-career.md
T024: docs/portfolio/2026-12-15-chatgpt-personal-operating-system.md
T025: docs/portfolio/2026-12-15-chatgpt-problem-first-ai.md
T026: docs/portfolio/2026-12-15-chatgpt-runner-ai.md
T027: src/skills/publish-portfolio-item/SKILL.md
```

---

## Implementation Strategy

### MVP First (Phase 1 + Phase 2 + Phase 3 + 1–2 Approved Items)

1. Complete Phase 1 (`T001`–`T002`) and Phase 2 (`T003`–`T005`).
2. Complete Phase 3 (`T006`–`T011`) to stand up `/portfolio/`, 7-tab `Portfolio` navigation, and auto-projected `.grid.cards` bands.
3. Add 1–2 curated items (e.g., `T019`, `T020`) and run `mkdocs build --strict` + `.venv/bin/pytest tests/` to validate the end-to-end MVP independently.

### Incremental Delivery

1. Setup + Foundational → core typed models, derivation, and sorting verified.
2. Add US1 (`T006`–`T011`) → unified two-track `/portfolio/` landing page.
3. Add US2 (`T012`–`T015`) → proof-first Executive Proof Summary, Companion Deep Dives, and Closing CTA.
4. Add US3 (`T016`–`T027`) → blocking `PORT-001`–`PORT-006` governance gate, full 8-item curated batch, and curation runbook.
5. Add US4 (`T028`–`T032`) → `/selected-work/` redirect continuity and Home/`llms.txt`/architecture diagram alignment.
6. Polish (`T033`–`T035`) → full pytest, `run_governance.sh`, `quickstart.md` HTML checks, and CAS governance verification.

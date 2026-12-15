# Quickstart Validation Guide: Proof-First Unified Portfolio Section

**Feature**: `007-portfolio-section` | **Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)

Use these runnable checks to verify end-to-end compliance with `US1`–`US4`, `FR-001`–`FR-014`, and `SC-001`–`SC-006`.

---

## 1. Prerequisites

- Active branch: `007-portfolio-section`
- Virtual environment with MkDocs & pytest dependencies installed (`.venv/`)

---

## 2. Automated Unit & Governance Test Suite

Run all Python unit and integration tests (including portfolio parsing, maturity-tier derivation, sorting, proof-strip injection, hook filtering, and governance checks):

```bash
.venv/bin/pytest tests/ -v
```

**Expected outcome**: All tests pass with 0 failures and 0 skipped assertions.

---

## 3. Full Site Build & Governance Validation

Run the canonical portfolio governance pipeline (favicon build, `mkdocs build --strict`, terminology checks, blog status check, IP banner/footer check, and blocking portfolio gate):

```bash
bash src/scripts/run_governance.sh
```

**Expected outcome**:
- Exit code `0`.
- `mkdocs build --strict` reports zero warnings or broken links.
- `validate_governance.py` reports zero terminology findings, zero IP findings, and zero `PORT-001..PORT-006` findings.

---

## 4. Rendered Output Verification Scenarios

After `bash src/scripts/run_governance.sh` builds `site/`, verify the generated static HTML directly:

1. **Top-Level Navigation & Track Separation (`US1`, `FR-001`–`FR-004`)**:
   - Inspect `site/index.html` and `site/portfolio/index.html`: top-level navigation contains 7 tabs with `Portfolio` replacing `Selected Work`, and individual `/portfolio/<slug>/` pages do not appear in the left sidebar navigation.
   - Verify `site/portfolio/index.html` renders **Enterprise Transformation** (BAT, BBC Studios) first, followed by **Live Demos & Built Systems** (Live Demo cards pinned ahead of Working System cards, newest-first), followed by **Architecture Blueprints** (newest-first).
2. **Proof-First Case Study Rendering (`US2`, `FR-005`–`FR-007`, `SC-003`)**:
   - Open `site/portfolio/2026-12-15-continuous-architecture-governance-platform/index.html` (with Live Demo): verify `.portfolio-proof-strip` renders *above* `## Challenge` with `Live Demo` badge, primary `Open Live Demo` link, `#system-architecture` jump link, preserved 4-section order, `Companion Deep Dives` link to `narratives/cas`, and closing advisory CTA.
   - Open `site/portfolio/2026-12-14-governed-career-projection-interview-playbooks/index.html` (without Live Demo): verify `Working System` badge, clean omission of the live-demo button (no broken/empty anchor), and `#system-architecture` jump link.
3. **Draft Exclusion & Blocking Gate (`US3`, `FR-008`–`FR-011`, `SC-001`)**:
   - Temporarily test a `status: draft` file under `docs/portfolio/` (covered hermetically in `tests/test_mkdocs_hooks_portfolio.py`): verify no `site/portfolio/<draft-slug>/` output is emitted, no card appears in `site/portfolio/index.html`, and `mkdocs build --strict` succeeds.
   - Verify negative cases in `tests/test_portfolio_items.py`: an `approved` item with `[TODO`, missing `PUBLIC` banner/footer, duplicate `source_repo`, or rejected terminology produces a blocking finding and non-zero exit from `validate_governance.py`.
4. **Legacy Continuity & Home Alignment (`US4`, `FR-012`–`FR-013`, `SC-004`)**:
   - Inspect `site/selected-work/index.html`: verify `<meta http-equiv="refresh" content="0; url=../portfolio/">`, canonical link to `https://alexandrefranco.dev/portfolio/`, and fallback link exist.
   - Inspect `site/index.html`: verify heading `Portfolio`, balanced 2+2 grid (`BAT`, `BBC Studios`, `CAS` Live Demo, `Publishing Workflow` Live Demo), and `Explore Full Portfolio` link to `portfolio/`.
   - Inspect `llms.txt` and `docs/diagrams/architecture.md`: verify references route to `portfolio/`.

---

## 5. CAS Governance Verification (Before Completion)

```bash
cas governance lint --target-dir .
cas governance verify-diff --target-dir .
```

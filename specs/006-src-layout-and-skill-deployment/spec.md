# Specification: `src/` Code Layout & Custom Skill Deployment

**Status:** Approved  
**Date:** 2026-12-01  
**Owner:** Alexandre Franco

---

## Executive Summary

This specification defines the consolidation of executable repository tooling under `src/scripts/`, the version-controlled storage of custom agent skills under `src/skills/`, and the introduction of a deterministic deployment script (`src/scripts/deploy_skills.py`) to deploy managed skills into the gitignored `.agents/skills/` workspace directory without disturbing existing third-party or Speckit-managed skills.

## Context & Rationale

Previously:
- Executable Python and shell tooling lived at the repository root under `scripts/`.
- `.agents/` is gitignored (`.gitignore` line 40) because it houses machine-generated Speckit commands/skills alongside local workspace extensions.
- Custom skills authored specifically for this repository (such as `publish-tech-blog`) therefore lived only locally inside `.agents/skills/` and were not versioned or reproducible across clones.

By separating **versioned source** (`src/skills/` and `src/scripts/`) from the **runtime deployment target** (`.agents/skills/`), custom skills become first-class, code-reviewed repository assets while preserving `.agents/` as an ignored local runtime directory.

## Scope & Architectural Boundaries

1. **Moved under `src/`**:
   - `scripts/` → `src/scripts/` (`build_favicons.py`, `mkdocs_hooks.py`, `run_governance.sh`, `validate_governance.py`, plus new `deploy_skills.py`).
   - `src/skills/` — canonical, version-controlled custom skills (starting with `src/skills/publish-tech-blog/SKILL.md`).
2. **Kept at repository root** (MkDocs-native & governance contracts):
   - `docs/`, `overrides/`, `governance/`, `tests/`, `specs/`, `.cas/`, `.github/`, `mkdocs.yml`, `AGENTS.md`, `ARCHITECTURE.md`, `CLAUDE.md`, `GEMINI.md`, `conftest.py`.
3. **Deployment Boundary (`src/scripts/deploy_skills.py`)**:
   - Deterministic, idempotent copy of each managed skill directory from `src/skills/<name>/` to `.agents/skills/<name>/`.
   - Validates `SKILL.md` presence and YAML frontmatter (`name` and non-empty `description`) for all selected/discovered skills **before** touching the target directory (fail-fast).
   - Preserves any unmanaged directories in `.agents/skills/` (such as `speckit-*` skills).
   - Supports `--source`, `--target`, `--skill`, `--dry-run`, and `--check`.

## CAS Architecture Decision

```yaml
output:
  feature:
    name: src-layout-and-skill-deployment
    module: src/scripts, src/skills
    description: Consolidate executable scripts under src/scripts/, track custom skills under src/skills/, and add deterministic skill deployment to .agents/skills/.

  decision:
    status: accepted
    reason: >
      Separates version-controlled tooling and custom skill definitions (src/)
      from MkDocs content (docs/) and gitignored runtime agent directories (.agents/),
      while preserving MkDocs root conventions and existing Speckit skills.

  architecture_decision: >
    Executable governance/build scripts move from scripts/ to src/scripts/,
    custom workspace skills live in src/skills/<name>/, and src/scripts/deploy_skills.py
    performs validated, idempotent, non-destructive directory deployment to .agents/skills/<name>/.

  architectural_impact:
    - component: src/scripts/
      patterns:
        - build-time-governance
        - deterministic-core-selective-augmentation
      notes: Consolidates executable tooling; REPO_ROOT resolution updated to two levels up (parent.parent).
    - component: src/skills/ & src/scripts/deploy_skills.py
      patterns:
        - prompt-as-code-separation
        - contract-first-architecture
      notes: Version-controls skill prompts separately from runtime .agents/ state and validates frontmatter contracts prior to deployment.
    - component: .github/workflows/, mkdocs.yml, AGENTS.md, ARCHITECTURE.md, tests/
      patterns:
        - build-time-governance
      notes: Updated CI watched paths (src/**), hook paths, pytest sys.path, and governance docs.

  risks:
    - Path resolution regression if REPO_ROOT in scripts uses parent instead of parent.parent (mitigated by pytest suite and mkdocs build --strict).
    - Stale copies in .agents/skills/ after pulling changes (mitigated by deploy_skills.py --check and documented local command).

  validation_notes:
    - Run `python src/scripts/deploy_skills.py` and `python src/scripts/deploy_skills.py --check`.
    - Run `bash src/scripts/run_governance.sh` (`mkdocs build --strict` + `validate_governance.py`).
    - Run `pytest tests/` (including new `tests/test_deploy_skills.py`).
```

## Verification Plan

1. Deploy `src/skills/publish-tech-blog` to `.agents/skills/publish-tech-blog` via `.venv/bin/python src/scripts/deploy_skills.py` and verify `.venv/bin/python src/scripts/deploy_skills.py --check` exits `0` while all existing `speckit-*` skills remain intact.
2. Run `bash src/scripts/run_governance.sh` and confirm `mkdocs build --strict` and `src/scripts/validate_governance.py` succeed with zero warnings.
3. Run `.venv/bin/pytest tests/` and confirm all existing and new tests pass.

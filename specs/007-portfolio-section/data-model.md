# Data Model: Proof-First Unified Portfolio Section

**Feature**: `007-portfolio-section` | **Date**: 2026-12-15 | **Spec**: [spec.md](spec.md)

## Domain Entities & Strongly Typed Models

All portfolio parsing, derivation, sorting, validation, and markdown projection operate over immutable, strongly typed dataclasses defined in `src/scripts/portfolio_items.py` (following `typed-execution-context` and `contract-first-architecture`).

### 1. `EvidenceTier` (Enumeration / Literal)

Valid values ordered by presentation priority within the landing page and proof header:

1. `Live Demo` — Deployed interactive showcase verified by a `## Live Demonstration` section containing a Markdown hyperlink (or explicit `evidence_tier: Live Demo` with a valid demo URL).
2. `Working System` — Repository-backed built system (`source_repo` present) without a live demonstration URL.
3. `Architecture Blueprint` — Conceptual or early-experiment architecture blueprint (`source` present, no `source_repo`).

**Derivation Rule (`derive_evidence_tier`)**:
1. If frontmatter `evidence_tier` is explicitly set to one of the three canonical values, use it (validated during governance checks).
2. Otherwise, if the markdown body contains `## Live Demonstration` with at least one `[label](url)` hyperlink → `Live Demo`.
3. Otherwise, if `source_repo` is non-empty → `Working System`.
4. Otherwise → `Architecture Blueprint`.

---

### 2. `CompanionLink`

Represents an optional cross-reference from a `PortfolioItem` to an existing long-form architecture narrative, technical blog article, or SOP page.

| Field | Type | Constraints | Notes |
|-------|------|-------------|-------|
| `label` | `str` | Non-empty, stripped | Display link text (e.g., `"CAS Long-Form Narrative"`, `"Tech Blog: Claim Linting"`) |
| `path` | `str` | Non-empty repo-relative `docs/` path or relative link | Normalized relative to `docs/portfolio/<slug>.md` when rendered so `mkdocs build --strict` validates link targets |

---

### 3. `PortfolioItem`

Represents a Markdown document at `docs/portfolio/<slug>.md` (excluding `docs/portfolio/index.md`).

| Field | Type | Required | Constraints / Derivation |
|-------|------|----------|--------------------------|
| `slug` | `str` | Yes (from filename) | Filename stem without `.md`; URL resolves to `/portfolio/<slug>/` |
| `rel_path` | `str` | Yes | Relative path under `docs/`, e.g., `portfolio/2026-12-15-continuous-architecture-governance-platform.md` |
| `title` | `str` | Yes | Frontmatter `title` (non-empty string) |
| `date` | `datetime.date` | Yes | Frontmatter `date` (`YYYY-MM-DD`) |
| `target` | `str` | Yes | Must equal `"portfolio"` |
| `status` | `Literal["draft", "review", "approved"]` | Yes (defaults to `"draft"` if omitted) | Only `"approved"` items are included in site build and `/portfolio/` projection |
| `source_repo` | `str \| None` | Conditional | Repository identifier for built/live systems; must be unique across all `approved` items |
| `source` | `str \| None` | Conditional | Conceptual/experiment origin when `source_repo` is absent (at least one of `source_repo` or `source` MUST be non-empty) |
| `evidence_tier` | `EvidenceTier` | Derived / Optional override | Derived via `derive_evidence_tier` if omitted |
| `live_demo_url` | `str \| None` | Derived | First HTTP(S) link URL parsed from `## Live Demonstration`; `None` if absent |
| `live_demo_label` | `str \| None` | Derived | First link label parsed from `## Live Demonstration`; defaults to `"Open Live Demo"` if needed |
| `summary` | `str` | Derived / Optional override | Explicit frontmatter `summary` if provided; otherwise derived from the first non-empty sentence under `## Challenge` (truncated cleanly at word boundary `<= 180` chars with `…` if longer) |
| `related_links` | `tuple[CompanionLink, ...]` | Optional (`()`) | Optional list of companion deep dives from frontmatter |
| `body` | `str` | Yes | Markdown body preserving the upstream 4-section editorial contract |

---

### 4. `EnterpriseEngagementSummary` (Static Track in `docs/portfolio/index.md`)

Author-maintained cards in the first track (`## Enterprise Transformation`) of `docs/portfolio/index.md`:
- `BAT: Governing Global Transformation` → `../narratives/bat-transformation.md`
- `BBC Studios: Reshaping Digital Operating Models` → `../narratives/bbc-studios-digital-evolution.md`

---

### 5. `PortfolioValidationFinding`

Represents a deterministic governance check result emitted by `validate_portfolio_items`.

| Field | Type | Constraints |
|-------|------|-------------|
| `code` | `str` | One of `PORT-001`..`PORT-006` |
| `file` | `str` | Path relative to `docs/`, e.g., `portfolio/<slug>.md` |
| `message` | `str` | Human-readable actionable error description |
| `blocking` | `bool` | `True` for `status: approved` violations (causes non-zero exit in `validate_governance.py`) |

---

## Lifecycle & State Transitions

```text
  [Upstream candidate in tmp/portfolio-items/]
                      │
          (Curate via publish-portfolio-item)
                      ▼
               status: draft / review
          ┌───────────┴───────────┐
          │ Excluded from build   │
          │ & /portfolio/ index   │
          └───────────┬───────────┘
                      │ (Author sets status: approved after cleanup)
                      ▼
               status: approved
          ┌───────────┴───────────┐
          │ Must pass PORT-001..  │
          │ PORT-006 + strict     │
          │ MkDocs build          │
          └───────────────────────┘
```

## Sorting & Band Assignment Rules

1. **Band 1 — `Live Demos & Built Systems`**: Contains all `approved` items where `evidence_tier in {"Live Demo", "Working System"}`.
   - Sort key: `(0 if evidence_tier == "Live Demo" else 1, -date.toordinal(), slug)` — pins `Live Demo` items first, then `Working System` items, newest-first by `date` within each tier, with `slug` tie-breaker.
2. **Band 2 — `Architecture Blueprints`**: Contains all `approved` items where `evidence_tier == "Architecture Blueprint"`.
   - Sort key: `(-date.toordinal(), slug)` — newest-first by `date`, with `slug` tie-breaker.
3. **Empty Band Omission**: If either band has 0 approved items, its heading and card grid are omitted from the projected Markdown output.

# Interface Contract: Portfolio Projection & Governance Module

**Module**: `src/scripts/portfolio_items.py`
**Consumers**: `src/scripts/mkdocs_hooks.py`, `src/scripts/validate_governance.py`, `tests/test_portfolio_items.py`, `tests/test_mkdocs_hooks_portfolio.py`

---

## 1. Architectural Invariants

1. **Pure Transformation & Validation**: Parsing, derivation, sorting, Markdown rendering, and rule checking functions MUST be deterministic, free of network/LLM calls, and operate on supplied strings or directory paths.
2. **Upstream Prose Preservation**: `render_portfolio_item_page` MUST NOT rewrite, reorder, or mutate paragraphs inside `## Challenge`, `## My Approach`, `## Results & Impact`, `## Visual Assets`, or `## Live Demonstration`. It injects presentation blocks *around* the upstream body in-memory during MkDocs build only.
3. **Bounded Marker Projection**: `project_portfolio_index` replaces only the exact marker `<!-- PORTFOLIO_ITEMS:AUTO -->` in `docs/portfolio/index.md` (`pattern-proposal-only-steering-projection`). Surrounding human-authored content MUST remain untouched.

---

## 2. Public Function Signatures

```python
def parse_portfolio_item(
    raw_content: str,
    rel_path: str,
) -> PortfolioItem | None:
    """Parse raw Markdown + YAML frontmatter into a typed PortfolioItem.
    Returns None if frontmatter is missing or unparseable."""

def is_approved_portfolio_item(raw_content: str) -> bool:
    """Return True iff YAML frontmatter defines status == 'approved' (case-insensitive)."""

def load_approved_portfolio_items(docs_dir: str) -> list[PortfolioItem]:
    """Scan `<docs_dir>/portfolio/*.md` (excluding index.md) and return all approved items
    sorted deterministically within their maturity bands."""

def render_portfolio_index_sections(items: Sequence[PortfolioItem]) -> str:
    """Render '## Built Systems & Architecture Case Studies' with:
       - '### Live Demos & Built Systems' (.grid.cards, Live Demo pinned first, then newest-first)
       - '### Architecture Blueprints' (.grid.cards, newest-first)
       Omits any empty band cleanly."""

def project_portfolio_index(index_markdown: str, items: Sequence[PortfolioItem]) -> str:
    """Replace `<!-- PORTFOLIO_ITEMS:AUTO -->` in index_markdown with rendered sections.
    Leaves index_markdown unchanged if the marker is absent."""

def render_portfolio_item_page(raw_content: str, item: PortfolioItem) -> str:
    """Given raw on-disk portfolio item Markdown (preserving YAML frontmatter, # H1,
    PUBLIC banner, 4-section body, and copyright footer):
      1. Inject the Executive Proof Summary block immediately before `## Challenge`.
      2. Inject optional Companion Deep Dives (if item.related_links is non-empty)
         and the Closing Advisory CTA block immediately before the closing footer divider (`---` / copyright)."""

def validate_portfolio_items(
    docs_dir: str,
    policy_path: str = "governance/terminology.yaml",
) -> list[PortfolioValidationFinding]:
    """Run deterministic governance checks PORT-001..PORT-006 across docs/portfolio/*.md
    (excluding index.md). Only 'approved' items emit blocking=True findings."""
```

---

## 3. Rendered Presentation Contracts

### Executive Proof Summary (Injected Above `## Challenge`)
Rendered inside `<div class="portfolio-proof-strip" markdown>` using Material theme tokens (`docs/css/portfolio.css`):
- **Evidence Tier badge**: `Live Demo` | `Working System` | `Architecture Blueprint`
- **Origin metadata**: `Source repo: <source_repo>` or `Origin: <source>`
- **Action row**:
  - Primary button (`.md-button.md-button--primary`): `[Open Live Demo ↗](<live_demo_url>){: target="_blank" rel="noopener" }` — **rendered only when `live_demo_url` is present; omitted cleanly otherwise.**
  - Secondary jump button (`.md-button`): `[Jump to System Architecture](#system-architecture)`

### Companion Deep Dives & Closing Advisory CTA (Injected Before Closing Footer)
- If `item.related_links` is non-empty: renders a concise `## Companion Deep Dives` list with links resolved relative to `portfolio/<slug>.md` (e.g., `../narratives/cas.md`, `../tech-blog/posts/...`).
- Always appends a subtle `<div class="portfolio-cta" markdown>` block linking to `../contact.md#advisory-brief` and `https://calendar.app.google/1cKarCCmCoNExvov7`.

---

## 4. Blocking Governance Finding Codes (`PORT-001..PORT-006`)

| Code | Trigger Condition (on `status: approved` portfolio items) | Blocking |
|------|----------------------------------------------------------|----------|
| `PORT-001` | Unresolved `[TODO` substring anywhere in file | Yes |
| `PORT-002` | Missing on-disk `PUBLIC` classification banner or canonical copyright footer | Yes |
| `PORT-003` | Rejected terminology variant per `governance/terminology.yaml` | Yes |
| `PORT-004` | Missing required upstream structure (`# H1`, `## Challenge`, `## My Approach`, `## Results & Impact`, `## Visual Assets`, `### System Architecture` with Mermaid fence) | Yes |
| `PORT-005` | Duplicate `source_repo` across multiple `status: approved` portfolio items | Yes |
| `PORT-006` | Invalid/missing required frontmatter (`title`, `date`, `target: portfolio`, `source_repo`/`source`, invalid `evidence_tier`), missing `related_links` target file, or `related_links` pointing to a `tech-blog/` post whose frontmatter `status` is not `approved` | Yes |

"""Pure domain models, parsing, sorting, projection, and governance for Portfolio items."""

from __future__ import annotations

import datetime
import os
import re
from dataclasses import dataclass
from html import escape
from pathlib import Path
from typing import Literal, Sequence

import yaml

EvidenceTier = Literal["Live Demo", "Working System", "Architecture Blueprint"]

VALID_STATUSES = frozenset({"approved", "draft", "review"})
EVIDENCE_TIERS: tuple[str, ...] = ("Live Demo", "Working System", "Architecture Blueprint")
PORTFOLIO_AUTO_MARKER = "<!-- PORTFOLIO_ITEMS:AUTO -->"

_FRONTMATTER_RE = re.compile(r"^---\s*\r?\n(.*?)\r?\n---(?:\r?\n|$)", re.DOTALL)
_LIVE_DEMO_SECTION_RE = re.compile(
    r"^##\s+Live\s+Demonstration\s*\n+(.*?)(?=^##\s+|\Z)",
    re.MULTILINE | re.DOTALL,
)
_CHALLENGE_SECTION_RE = re.compile(
    r"^##\s+Challenge\s*\n+(.*?)(?=^##\s+|\Z)",
    re.MULTILINE | re.DOTALL,
)
_MARKDOWN_LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")
_CHALLENGE_HEADING_RE = re.compile(r"^##\s+Challenge\b", re.MULTILINE)
_FOOTER_DIVIDER_RE = re.compile(r"\n---\s*\n+\*©[^\n]*\*\s*$")
_MERMAID_BLOCK_RE = re.compile(r"```mermaid\s*\n(.*?)\n```", re.DOTALL)
_FLOWCHART_LR_RE = re.compile(r"^(\s*(?:flowchart|graph)\s+)LR\b")
_PUBLIC_BANNER_RE = re.compile(
    r">\s*\[!NOTE\]\s*\n>\s*\*\*Classification Level\*\*:\s*`PUBLIC`",
    re.IGNORECASE,
)
_COPYRIGHT_FOOTER_RE = re.compile(
    r"(©|\bCopyright\b|Alexandre Franco.*Ideas.*Life|All rights reserved)",
    re.IGNORECASE,
)
_REQUIRED_STRUCTURE_CHECKS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("# <H1 Title>", re.compile(r"^#\s+\S", re.MULTILINE)),
    ("## Challenge", re.compile(r"^##\s+Challenge\b", re.MULTILINE)),
    ("## My Approach", re.compile(r"^##\s+My Approach\b", re.MULTILINE)),
    ("## Results & Impact", re.compile(r"^##\s+Results & Impact\b", re.MULTILINE)),
    ("## Visual Assets", re.compile(r"^##\s+Visual Assets\b", re.MULTILINE)),
    ("### System Architecture", re.compile(r"^###\s+System Architecture\b", re.MULTILINE)),
    ("```mermaid diagram fence", re.compile(r"```mermaid\b")),
)


@dataclass(frozen=True)
class CompanionLink:
    """Cross-reference from a portfolio case study to a companion narrative or blog post."""

    label: str
    path: str


@dataclass(frozen=True)
class PortfolioItem:
    """Typed representation of an evidence-led portfolio case study."""

    slug: str
    rel_path: str
    title: str
    date: datetime.date
    target: str
    status: str
    source_repo: str | None
    source: str | None
    evidence_tier: EvidenceTier
    live_demo_url: str | None
    live_demo_label: str | None
    summary: str
    related_links: tuple[CompanionLink, ...]
    body: str


@dataclass(frozen=True)
class PortfolioValidationFinding:
    """Deterministic governance finding emitted by validate_portfolio_items."""

    code: str
    file: str
    message: str
    blocking: bool


def _split_frontmatter(raw_content: str) -> tuple[dict | None, str]:
    """Return parsed YAML frontmatter dict (or None) and remaining Markdown body."""
    match = _FRONTMATTER_RE.match(raw_content)
    if not match:
        return None, raw_content
    try:
        loaded = yaml.safe_load(match.group(1))
    except yaml.YAMLError:
        return None, raw_content
    if not isinstance(loaded, dict):
        return None, raw_content
    return loaded, raw_content[match.end():]


def _coerce_date(value: object) -> datetime.date | None:
    """Coerce frontmatter date values into datetime.date."""
    if isinstance(value, datetime.datetime):
        return value.date()
    if isinstance(value, datetime.date):
        return value
    if isinstance(value, str):
        try:
            return datetime.date.fromisoformat(value.strip())
        except ValueError:
            return None
    return None


def _extract_live_demo(body: str) -> tuple[str | None, str | None]:
    """Extract the first HTTP(S) label and URL under `## Live Demonstration`."""
    section = _LIVE_DEMO_SECTION_RE.search(body)
    if not section:
        return None, None
    link = _MARKDOWN_LINK_RE.search(section.group(1))
    if not link:
        return None, None
    return link.group(1).strip(), link.group(2).strip()


def _truncate_cleanly(text: str, limit: int = 180) -> str:
    """Truncate text at a word boundary within limit chars, appending ellipsis if needed."""
    normalized = " ".join(text.split())
    if len(normalized) <= limit:
        return normalized
    clipped = normalized[: limit - 1].rsplit(" ", 1)[0].rstrip(" ,;:-")
    return f"{clipped}…"


def _extract_challenge_summary(body: str) -> str:
    """Derive a concise 1-sentence summary from the opening paragraph of `## Challenge`."""
    section = _CHALLENGE_SECTION_RE.search(body)
    if not section:
        return ""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", section.group(1).strip()) if p.strip()]
    for para in paragraphs:
        if para.startswith("#") or para.startswith("```") or para.startswith(">"):
            continue
        first_sentence = _SENTENCE_SPLIT_RE.split(" ".join(para.split()), maxsplit=1)[0]
        return _truncate_cleanly(first_sentence, limit=180)
    return ""


def _parse_related_links(raw_links: object) -> tuple[CompanionLink, ...]:
    """Parse optional frontmatter `related_links` list into CompanionLink tuples."""
    if not isinstance(raw_links, list):
        return ()
    links: list[CompanionLink] = []
    for entry in raw_links:
        if not isinstance(entry, dict):
            continue
        label = str(entry.get("label", "")).strip()
        path = str(entry.get("path", "")).strip()
        if label and path:
            links.append(CompanionLink(label=label, path=path))
    return tuple(links)


def _derive_evidence_tier(
    explicit_tier: object,
    live_demo_url: str | None,
    source_repo: str | None,
) -> EvidenceTier:
    """Derive canonical evidence tier from frontmatter override, demo URL, or source_repo."""
    if isinstance(explicit_tier, str) and explicit_tier.strip() in EVIDENCE_TIERS:
        return explicit_tier.strip()  # type: ignore[return-value]
    if live_demo_url:
        return "Live Demo"
    if source_repo:
        return "Working System"
    return "Architecture Blueprint"


def is_approved_portfolio_item(raw_content: str) -> bool:
    """Return True iff YAML frontmatter defines `status: approved` (case-insensitive)."""
    fm, _ = _split_frontmatter(raw_content)
    if not fm:
        return False
    status = str(fm.get("status", "")).strip().lower()
    return status == "approved"


def parse_portfolio_item(raw_content: str, rel_path: str) -> PortfolioItem | None:
    """Parse raw Markdown + YAML frontmatter into a typed PortfolioItem.

    Returns None if frontmatter is missing, unparseable, or lacks title/date.
    """
    fm, body = _split_frontmatter(raw_content)
    if not fm:
        return None

    title = str(fm.get("title", "")).strip()
    date_val = _coerce_date(fm.get("date"))
    if not title or date_val is None:
        return None

    slug = Path(rel_path).stem
    target = str(fm.get("target", "")).strip()
    status = str(fm.get("status", "draft")).strip().lower() or "draft"

    raw_repo = fm.get("source_repo")
    source_repo = str(raw_repo).strip() if raw_repo is not None and str(raw_repo).strip() else None

    raw_source = fm.get("source")
    source = str(raw_source).strip() if raw_source is not None and str(raw_source).strip() else None

    live_demo_label, live_demo_url = _extract_live_demo(body)
    evidence_tier = _derive_evidence_tier(fm.get("evidence_tier"), live_demo_url, source_repo)

    raw_summary = fm.get("summary")
    summary = (
        " ".join(str(raw_summary).split())
        if raw_summary is not None and str(raw_summary).strip()
        else _extract_challenge_summary(body)
    )

    related_links = _parse_related_links(fm.get("related_links"))

    return PortfolioItem(
        slug=slug,
        rel_path=rel_path.replace("\\", "/"),
        title=title,
        date=date_val,
        target=target,
        status=status,
        source_repo=source_repo,
        source=source,
        evidence_tier=evidence_tier,
        live_demo_url=live_demo_url,
        live_demo_label=live_demo_label,
        summary=summary,
        related_links=related_links,
        body=body,
    )


def sort_portfolio_items(items: Sequence[PortfolioItem]) -> list[PortfolioItem]:
    """Order items deterministically: Live Demo pinned -> Working System -> Architecture Blueprint, newest-first."""
    tier_rank = {
        "Live Demo": 0,
        "Working System": 1,
        "Architecture Blueprint": 2,
    }
    return sorted(
        items,
        key=lambda item: (tier_rank.get(item.evidence_tier, 99), -item.date.toordinal(), item.slug),
    )


_CARD_TIER_CLASS: dict[str, str] = {
    "Live Demo": "portfolio-tier-badge--live-demo",
    "Working System": "portfolio-tier-badge--working-system",
    "Architecture Blueprint": "portfolio-tier-badge--blueprint",
}


def _render_card(item: PortfolioItem) -> str:
    """Render a single Material `.grid.cards` list item for a PortfolioItem."""
    tier_class = _CARD_TIER_CLASS.get(item.evidence_tier, "portfolio-tier-badge--blueprint")
    demo_suffix = (
        f' · [Live demo ↗]({item.live_demo_url}){{: target="_blank" rel="noopener" }}'
        if item.live_demo_url
        else ""
    )
    summary_text = item.summary or "Evidence-led architecture case study."
    return (
        f'-   <span class="portfolio-card-tier {tier_class}">{item.evidence_tier}</span>\n\n'
        f"    **{item.title}**\n\n"
        f"    ---\n\n"
        f"    {summary_text}\n\n"
        f"    [:octicons-arrow-right-24: Read case study]({item.slug}.md){demo_suffix}"
    )


def _render_card_band(heading: str, intro: str, items: Sequence[PortfolioItem]) -> str:
    """Render a titled `.grid.cards` section for a non-empty list of PortfolioItem."""
    cards = "\n\n".join(_render_card(item) for item in items)
    return (
        f"### {heading}\n\n"
        f"{intro}\n\n"
        f'<div class="grid cards" markdown>\n\n'
        f"{cards}\n\n"
        f"</div>"
    )


def render_portfolio_index_sections(items: Sequence[PortfolioItem]) -> str:
    """Render '## Built Systems & Architecture Case Studies' with separated maturity bands.

    Omits any maturity band that has zero approved items.
    """
    sorted_items = sort_portfolio_items(items)
    built = [i for i in sorted_items if i.evidence_tier in {"Live Demo", "Working System"}]
    blueprints = [i for i in sorted_items if i.evidence_tier == "Architecture Blueprint"]

    bands: list[str] = []
    if built:
        bands.append(
            _render_card_band(
                "Live Demos & Built Systems",
                "Deployed showcases and repository-backed systems with traceable implementation evidence.",
                built,
            )
        )
    if blueprints:
        bands.append(
            _render_card_band(
                "Architecture Blueprints",
                "Early-stage architectural blueprints and conceptual operating models kept distinct from shipped code.",
                blueprints,
            )
        )

    if not bands:
        return ""

    return "## Built Systems & Architecture Case Studies\n\n" + "\n\n".join(bands)


def project_portfolio_index(index_markdown: str, items: Sequence[PortfolioItem]) -> str:
    """Replace `<!-- PORTFOLIO_ITEMS:AUTO -->` in index_markdown with rendered sections."""
    if PORTFOLIO_AUTO_MARKER not in index_markdown:
        return index_markdown
    projected = render_portfolio_index_sections(items)
    return index_markdown.replace(PORTFOLIO_AUTO_MARKER, projected)


def _render_proof_strip(item: PortfolioItem) -> str:
    """Render the Executive Proof Summary block injected above `## Challenge`."""
    tier_class = _CARD_TIER_CLASS.get(item.evidence_tier, "portfolio-tier-badge--blueprint")
    if item.source_repo:
        origin_label = "Source repo"
        origin_value = item.source_repo
    else:
        origin_label = "Origin"
        origin_value = item.source or "Portfolio case study"

    demo_action = ""
    if item.live_demo_url:
        demo_action = (
            f'[Open Live Demo ↗]({item.live_demo_url})'
            '{: .md-button .md-button--primary target="_blank" rel="noopener" } '
        )

    return (
        '<div class="portfolio-proof-strip" markdown="1">\n'
        '<div class="portfolio-proof-meta">\n'
        f'<span class="portfolio-tier-badge {tier_class}">{escape(item.evidence_tier)}</span>\n'
        f'<span class="portfolio-proof-origin"><strong>{origin_label}:</strong> '
        f'<code>{escape(origin_value)}</code></span>\n'
        '</div>\n\n'
        f'{demo_action}[Jump to System Architecture](#system-architecture){{: .md-button }}\n\n'
        '</div>'
    )


def _render_companion_and_cta(item: PortfolioItem) -> str:
    """Render optional Companion Deep Dives and closing advisory CTA."""
    blocks: list[str] = []
    if item.related_links:
        link_lines = "\n".join(
            f"- [{link.label}](../{link.path.lstrip('/')})" for link in item.related_links
        )
        blocks.append(f"## Companion Deep Dives\n\n{link_lines}")

    blocks.append(
        '<div class="portfolio-cta" markdown="1">\n\n'
        "**Explore how this pattern applies to your organisation**\n\n"
        "[Submit Advisory Brief](../contact.md#advisory-brief){: .md-button .md-button--primary } "
        "[Book an Intro Call ↗](https://calendar.app.google/1cKarCCmCoNExvov7)"
        '{: .md-button target="_blank" rel="noopener" }\n\n'
        "</div>"
    )
    return "\n\n".join(blocks)


def _enhance_mermaid_diagrams(body: str) -> str:
    """Convert wide LR flowcharts to TB and frame Mermaid blocks for high-contrast rendering."""

    def _replace_block(match: re.Match[str]) -> str:
        diagram = _FLOWCHART_LR_RE.sub(r"\1TB", match.group(1), count=1)
        return (
            '<div class="portfolio-diagram-frame" markdown="1">\n\n'
            f"```mermaid\n{diagram}\n```\n\n"
            "</div>"
        )

    return _MERMAID_BLOCK_RE.sub(_replace_block, body)


def render_portfolio_item_page(markdown_body: str, item: PortfolioItem) -> str:
    """Inject Executive Proof Summary above `## Challenge` and Companion/CTA before footer."""
    _, body = _split_frontmatter(markdown_body)
    body = _enhance_mermaid_diagrams(body)
    proof_strip = _render_proof_strip(item)

    challenge_match = _CHALLENGE_HEADING_RE.search(body)
    if challenge_match:
        idx = challenge_match.start()
        body = f"{body[:idx].rstrip()}\n\n{proof_strip}\n\n{body[idx:]}"
    else:
        body = f"{proof_strip}\n\n{body.lstrip()}"

    closing_blocks = _render_companion_and_cta(item)
    footer_match = _FOOTER_DIVIDER_RE.search(body)
    if footer_match:
        f_idx = footer_match.start()
        body = f"{body[:f_idx].rstrip()}\n\n{closing_blocks}\n{body[f_idx:]}"
    else:
        body = f"{body.rstrip()}\n\n{closing_blocks}\n"

    return body


def _check_terminology_in_text(
    text: str,
    rel_path: str,
    canonical_terms: dict,
) -> list[PortfolioValidationFinding]:
    """Check body text for rejected terminology variants while ignoring code and URLs."""
    cleaned = re.sub(r"```.*?```", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.DOTALL)
    cleaned = re.sub(r"~~~.*?~~~", lambda m: "\n" * m.group(0).count("\n"), cleaned, flags=re.DOTALL)
    cleaned = re.sub(r"`.*?`", "", cleaned)
    cleaned = re.sub(r"(\[.*?\])\(.*?\)", r"\1()", cleaned)

    findings: list[PortfolioValidationFinding] = []
    for canonical, details in canonical_terms.items():
        for variant in details.get("reject", []):
            pattern = r"\b" + re.escape(variant) + r"\b"
            for match in re.finditer(pattern, cleaned, re.IGNORECASE):
                findings.append(
                    PortfolioValidationFinding(
                        code="PORT-003",
                        file=rel_path,
                        message=f"Rejected terminology '{match.group()}'; prefer '{canonical}'",
                        blocking=True,
                    )
                )
    return findings


def _check_approved_frontmatter_and_links(
    fm: dict | None,
    rel_path: str,
    docs_path: Path,
) -> list[PortfolioValidationFinding]:
    """Validate PORT-006 frontmatter fields and related_links targets."""
    if not fm:
        return [
            PortfolioValidationFinding(
                code="PORT-006",
                file=rel_path,
                message="Missing or invalid YAML frontmatter.",
                blocking=True,
            )
        ]

    findings: list[PortfolioValidationFinding] = []
    if not str(fm.get("title", "")).strip():
        findings.append(
            PortfolioValidationFinding(
                code="PORT-006",
                file=rel_path,
                message="Missing required frontmatter 'title'.",
                blocking=True,
            )
        )
    if _coerce_date(fm.get("date")) is None:
        findings.append(
            PortfolioValidationFinding(
                code="PORT-006",
                file=rel_path,
                message="Missing or invalid ISO date in frontmatter 'date'.",
                blocking=True,
            )
        )
    if str(fm.get("target", "")).strip() != "portfolio":
        findings.append(
            PortfolioValidationFinding(
                code="PORT-006",
                file=rel_path,
                message="Frontmatter 'target' must equal 'portfolio'.",
                blocking=True,
            )
        )
    has_repo = bool(fm.get("source_repo") and str(fm.get("source_repo")).strip())
    has_source = bool(fm.get("source") and str(fm.get("source")).strip())
    if not (has_repo or has_source):
        findings.append(
            PortfolioValidationFinding(
                code="PORT-006",
                file=rel_path,
                message="Frontmatter must define non-empty 'source_repo' or 'source'.",
                blocking=True,
            )
        )

    explicit_tier = fm.get("evidence_tier")
    if explicit_tier is not None and str(explicit_tier).strip() not in EVIDENCE_TIERS:
        findings.append(
            PortfolioValidationFinding(
                code="PORT-006",
                file=rel_path,
                message=f"Invalid 'evidence_tier' '{explicit_tier}'; expected one of {EVIDENCE_TIERS}.",
                blocking=True,
            )
        )

    raw_links = fm.get("related_links")
    if raw_links is not None:
        if not isinstance(raw_links, list):
            findings.append(
                PortfolioValidationFinding(
                    code="PORT-006",
                    file=rel_path,
                    message="Frontmatter 'related_links' must be a list of {label, path} mappings.",
                    blocking=True,
                )
            )
        else:
            for entry in raw_links:
                if not isinstance(entry, dict) or not str(entry.get("label", "")).strip() or not str(entry.get("path", "")).strip():
                    findings.append(
                        PortfolioValidationFinding(
                            code="PORT-006",
                            file=rel_path,
                            message="Each 'related_links' entry requires non-empty 'label' and 'path'.",
                            blocking=True,
                        )
                    )
                    continue
                target_rel = str(entry["path"]).strip().lstrip("/")
                target_file = docs_path / target_rel
                if not target_file.is_file():
                    findings.append(
                        PortfolioValidationFinding(
                            code="PORT-006",
                            file=rel_path,
                            message=f"related_links target does not exist: '{target_rel}'.",
                            blocking=True,
                        )
                    )
                    continue
                if target_rel.startswith("tech-blog/") and target_rel != "tech-blog/index.md":
                    target_raw = target_file.read_text(encoding="utf-8")
                    if not is_approved_portfolio_item(target_raw):
                        findings.append(
                            PortfolioValidationFinding(
                                code="PORT-006",
                                file=rel_path,
                                message=f"related_links target '{target_rel}' is not status: approved.",
                                blocking=True,
                            )
                        )
    return findings


def validate_portfolio_items(
    docs_dir: str,
    policy_path: str = "governance/terminology.yaml",
) -> list[PortfolioValidationFinding]:
    """Run deterministic governance checks PORT-001..PORT-006 across docs/portfolio/*.md."""
    docs_path = Path(docs_dir)
    portfolio_dir = docs_path / "portfolio"
    if not portfolio_dir.is_dir():
        return []

    canonical_terms: dict = {}
    if policy_path and os.path.exists(policy_path):
        with open(policy_path, "r", encoding="utf-8") as f:
            policy = yaml.safe_load(f) or {}
        canonical_terms = policy.get("canonical_terms", {}) or {}

    findings: list[PortfolioValidationFinding] = []
    seen_repos: dict[str, str] = {}

    for entry in sorted(portfolio_dir.iterdir()):
        if not entry.is_file() or entry.suffix != ".md" or entry.name == "index.md":
            continue
        rel_path = os.path.relpath(entry, docs_dir).replace("\\", "/")
        raw_content = entry.read_text(encoding="utf-8")
        fm, body = _split_frontmatter(raw_content)

        if not fm or str(fm.get("status", "draft")).strip().lower() != "approved":
            continue

        if "[todo" in raw_content.lower():
            findings.append(
                PortfolioValidationFinding(
                    code="PORT-001",
                    file=rel_path,
                    message="Approved portfolio item contains unresolved '[TODO' placeholder.",
                    blocking=True,
                )
            )

        if not _PUBLIC_BANNER_RE.search(body[:500]):
            findings.append(
                PortfolioValidationFinding(
                    code="PORT-002",
                    file=rel_path,
                    message="Missing required on-disk PUBLIC IP classification banner within first 500 characters.",
                    blocking=True,
                )
            )
        if not _COPYRIGHT_FOOTER_RE.search(body[-500:]):
            findings.append(
                PortfolioValidationFinding(
                    code="PORT-002",
                    file=rel_path,
                    message="Missing required canonical copyright footer.",
                    blocking=True,
                )
            )

        if canonical_terms:
            prose_to_check = "\n".join(
                [str(fm.get("title", "")), str(fm.get("summary", "")), body]
            )
            findings.extend(_check_terminology_in_text(prose_to_check, rel_path, canonical_terms))

        for label, pattern in _REQUIRED_STRUCTURE_CHECKS:
            if not pattern.search(body):
                findings.append(
                    PortfolioValidationFinding(
                        code="PORT-004",
                        file=rel_path,
                        message=f"Missing required upstream structure element: {label}.",
                        blocking=True,
                    )
                )

        raw_repo = fm.get("source_repo")
        if raw_repo is not None and str(raw_repo).strip():
            repo_key = str(raw_repo).strip().lower()
            if repo_key in seen_repos:
                findings.append(
                    PortfolioValidationFinding(
                        code="PORT-005",
                        file=rel_path,
                        message=f"Duplicate source_repo '{raw_repo}' already approved in '{seen_repos[repo_key]}'.",
                        blocking=True,
                    )
                )
            else:
                seen_repos[repo_key] = rel_path

        findings.extend(_check_approved_frontmatter_and_links(fm, rel_path, docs_path))

    return findings


def load_approved_portfolio_items(docs_dir: str) -> list[PortfolioItem]:
    """Scan `<docs_dir>/portfolio/*.md` (excluding index.md) and return sorted approved items."""
    portfolio_dir = Path(docs_dir) / "portfolio"
    if not portfolio_dir.is_dir():
        return []

    approved: list[PortfolioItem] = []
    for entry in sorted(portfolio_dir.iterdir()):
        if not entry.is_file() or entry.suffix != ".md" or entry.name == "index.md":
            continue
        raw_content = entry.read_text(encoding="utf-8")
        if not is_approved_portfolio_item(raw_content):
            continue
        rel_path = os.path.relpath(entry, docs_dir).replace("\\", "/")
        parsed = parse_portfolio_item(raw_content, rel_path)
        if parsed is not None:
            approved.append(parsed)

    return sort_portfolio_items(approved)

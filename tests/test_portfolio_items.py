"""Tests for portfolio item parsing, derivation, sorting, projection, and governance."""

from __future__ import annotations

import datetime
from pathlib import Path
import pytest
import yaml

import validate_governance
from portfolio_items import (
    PORTFOLIO_AUTO_MARKER,
    CompanionLink,
    PortfolioItem,
    is_approved_portfolio_item,
    load_approved_portfolio_items,
    parse_portfolio_item,
    project_portfolio_index,
    render_portfolio_index_sections,
    render_portfolio_item_page,
    sort_portfolio_items,
    validate_portfolio_items,
)


def _sample_markdown(
    *,
    title: str = "Sample System",
    date: str = "2026-12-15",
    status: str = "approved",
    source_repo: str | None = "example-repo",
    source: str | None = None,
    evidence_tier: str | None = None,
    summary: str | None = None,
    related_links: list[dict[str, str]] | None = None,
    challenge_body: str = "Teams lose track of decisions quickly. Manual packs go stale after one sprint.",
    demo_section: str = "",
) -> str:
    fm_lines = [
        "---",
        f'title: "{title}"',
        f"date: {date}",
        "target: portfolio",
        f"status: {status}",
    ]
    if source_repo is not None:
        fm_lines.append(f"source_repo: {source_repo}")
    if source is not None:
        fm_lines.append(f'source: "{source}"')
    if evidence_tier is not None:
        fm_lines.append(f'evidence_tier: "{evidence_tier}"')
    if summary is not None:
        fm_lines.append(f'summary: "{summary}"')
    if related_links is not None:
        fm_lines.append("related_links:")
        for link in related_links:
            fm_lines.append(f'  - label: "{link["label"]}"')
            fm_lines.append(f'    path: "{link["path"]}"')
    fm_lines.append("---")

    parts = [
        "\n".join(fm_lines),
        f"# {title}",
        "> [!NOTE]\n> **Classification Level**: `PUBLIC` — Alexandre Franco Enterprise Architecture Portfolio.",
        f"## Challenge\n\n{challenge_body}",
        "## My Approach\n\nBuilt deterministic guardrails.",
        "## Results & Impact\n\n- Improved traceability.",
        "## Visual Assets\n\n### System Architecture\n\n```mermaid\nflowchart LR\n  A[In] --> B[Out]\n```",
    ]
    if demo_section:
        parts.append(demo_section)
    parts.append("---\n\n*© 2026 Alexandre Franco. Ideas-to-Life. All rights reserved.*")
    return "\n\n".join(parts) + "\n"


def test_is_approved_portfolio_item_statuses():
    assert is_approved_portfolio_item("---\nstatus: approved\n---\n# Hi\n") is True
    assert is_approved_portfolio_item("---\nstatus: APPROVED\n---\n# Hi\n") is True
    assert is_approved_portfolio_item("---\nstatus: draft\n---\n# Hi\n") is False
    assert is_approved_portfolio_item("---\nstatus: review\n---\n# Hi\n") is False
    assert is_approved_portfolio_item("---\ntitle: Missing\n---\n# Hi\n") is False
    assert is_approved_portfolio_item("# No frontmatter\n") is False
    assert is_approved_portfolio_item("---\n: invalid: [yaml\n---\n") is False


def test_parse_portfolio_item_live_demo_derivation():
    raw = _sample_markdown(
        title="CAS Platform",
        date="2026-12-15",
        source_repo="ideas-to-life-cas",
        related_links=[{"label": "CAS Narrative", "path": "narratives/cas.md"}],
        demo_section="## Live Demonstration\n\n[Ideas-to-Life CAS Showcase](https://cas.example.workers.dev/)",
    )
    item = parse_portfolio_item(raw, "portfolio/2026-12-15-cas.md")
    assert isinstance(item, PortfolioItem)
    assert item.slug == "2026-12-15-cas"
    assert item.rel_path == "portfolio/2026-12-15-cas.md"
    assert item.title == "CAS Platform"
    assert item.date == datetime.date(2026, 12, 15)
    assert item.target == "portfolio"
    assert item.status == "approved"
    assert item.source_repo == "ideas-to-life-cas"
    assert item.source is None
    assert item.evidence_tier == "Live Demo"
    assert item.live_demo_url == "https://cas.example.workers.dev/"
    assert item.live_demo_label == "Ideas-to-Life CAS Showcase"
    assert item.summary == "Teams lose track of decisions quickly."
    assert item.related_links == (CompanionLink(label="CAS Narrative", path="narratives/cas.md"),)


def test_parse_portfolio_item_working_system_and_blueprint_derivation():
    ws_raw = _sample_markdown(title="Fit Scorer", source_repo="jev-cv-jd-evaluator")
    ws = parse_portfolio_item(ws_raw, "portfolio/fit-scorer.md")
    assert ws is not None
    assert ws.evidence_tier == "Working System"
    assert ws.live_demo_url is None

    bp_raw = _sample_markdown(
        title="Blueprint Idea",
        source_repo=None,
        source="SOP Automation Arch Reference",
    )
    bp = parse_portfolio_item(bp_raw, "portfolio/blueprint-idea.md")
    assert bp is not None
    assert bp.evidence_tier == "Architecture Blueprint"
    assert bp.source == "SOP Automation Arch Reference"


def test_parse_portfolio_item_explicit_summary_and_tier_override_and_truncation():
    long_challenge = (
        "Enterprise architecture documentation drifts across distributed repositories whenever delivery teams "
        "ship daily releases without deterministic verification loops or traceable decision governance records "
        "keeping intent synchronized."
    )
    raw = _sample_markdown(
        title="Long Challenge Item",
        source_repo="repo-a",
        evidence_tier="Architecture Blueprint",
        challenge_body=long_challenge,
    )
    item = parse_portfolio_item(raw, "portfolio/long-challenge.md")
    assert item is not None
    assert item.evidence_tier == "Architecture Blueprint"
    assert len(item.summary) <= 180
    assert item.summary.endswith("…")

    explicit = parse_portfolio_item(
        _sample_markdown(title="Explicit", summary="Short explicit summary."),
        "portfolio/explicit.md",
    )
    assert explicit is not None
    assert explicit.summary == "Short explicit summary."


def test_load_approved_portfolio_items_and_deterministic_sorting(docs_tree: Path):
    portfolio_dir = docs_tree / "portfolio"
    portfolio_dir.mkdir()
    (portfolio_dir / "index.md").write_text("# Portfolio\n", encoding="utf-8")

    # Draft item should be excluded
    (portfolio_dir / "draft-item.md").write_text(
        _sample_markdown(title="Draft Item", status="draft"),
        encoding="utf-8",
    )
    # Working System newer than Live Demo -> Live Demo must still pin first
    (portfolio_dir / "2026-12-16-working.md").write_text(
        _sample_markdown(title="Working Newer", date="2026-12-16", source_repo="repo-ws"),
        encoding="utf-8",
    )
    # Two Live Demos -> newest first
    (portfolio_dir / "2026-12-14-demo-old.md").write_text(
        _sample_markdown(
            title="Demo Older",
            date="2026-12-14",
            source_repo="repo-d1",
            demo_section="## Live Demonstration\n\n[Demo 1](https://d1.example.com)",
        ),
        encoding="utf-8",
    )
    (portfolio_dir / "2026-12-15-demo-new.md").write_text(
        _sample_markdown(
            title="Demo Newer",
            date="2026-12-15",
            source_repo="repo-d2",
            demo_section="## Live Demonstration\n\n[Demo 2](https://d2.example.com)",
        ),
        encoding="utf-8",
    )
    # Two Blueprints -> newest first, tie-break by slug
    (portfolio_dir / "2026-12-15-bp-b.md").write_text(
        _sample_markdown(title="Blueprint B", date="2026-12-15", source_repo=None, source="Chat B"),
        encoding="utf-8",
    )
    (portfolio_dir / "2026-12-15-bp-a.md").write_text(
        _sample_markdown(title="Blueprint A", date="2026-12-15", source_repo=None, source="Chat A"),
        encoding="utf-8",
    )

    items = load_approved_portfolio_items(str(docs_tree))
    assert [i.slug for i in items] == [
        "2026-12-15-demo-new",
        "2026-12-14-demo-old",
        "2026-12-16-working",
        "2026-12-15-bp-a",
        "2026-12-15-bp-b",
    ]
    assert [i.slug for i in sort_portfolio_items(list(reversed(items)))] == [i.slug for i in items]


def test_render_portfolio_index_sections_bands_ordering_and_links():
    demo = parse_portfolio_item(
        _sample_markdown(
            title="CAS Platform",
            date="2026-12-15",
            source_repo="ideas-to-life-cas",
            summary="Traceable architecture governance.",
            demo_section="## Live Demonstration\n\n[CAS Showcase](https://cas.example.workers.dev/)",
        ),
        "portfolio/2026-12-15-cas.md",
    )
    ws = parse_portfolio_item(
        _sample_markdown(
            title="Career Projection",
            date="2026-12-14",
            source_repo="interview-playbook-generator",
            summary="Evidence-bounded career playbooks.",
        ),
        "portfolio/2026-12-14-career.md",
    )
    bp = parse_portfolio_item(
        _sample_markdown(
            title="Delivery Automation Blueprint",
            date="2026-12-15",
            source_repo=None,
            source="SOP Arch",
            summary="Bounded route from friction to automation.",
        ),
        "portfolio/2026-12-15-blueprint.md",
    )
    assert demo and ws and bp

    rendered = render_portfolio_index_sections([bp, ws, demo])
    assert "## Built Systems & Architecture Case Studies" in rendered
    assert "### Live Demos & Built Systems" in rendered
    assert "### Architecture Blueprints" in rendered
    assert rendered.index("### Live Demos & Built Systems") < rendered.index("### Architecture Blueprints")
    assert rendered.index("CAS Platform") < rendered.index("Career Projection")
    assert "2026-12-15-cas.md" in rendered
    assert "https://cas.example.workers.dev/" in rendered
    assert "2026-12-14-career.md" in rendered
    assert "2026-12-15-blueprint.md" in rendered


def test_render_portfolio_index_sections_omits_empty_bands():
    demo_only = parse_portfolio_item(
        _sample_markdown(
            title="Only Demo",
            demo_section="## Live Demonstration\n\n[Demo](https://d.example.com)",
        ),
        "portfolio/only-demo.md",
    )
    assert demo_only
    rendered_built_only = render_portfolio_index_sections([demo_only])
    assert "### Live Demos & Built Systems" in rendered_built_only
    assert "### Architecture Blueprints" not in rendered_built_only

    bp_only = parse_portfolio_item(
        _sample_markdown(title="Only BP", source_repo=None, source="Chat"),
        "portfolio/only-bp.md",
    )
    assert bp_only
    rendered_bp_only = render_portfolio_index_sections([bp_only])
    assert "### Live Demos & Built Systems" not in rendered_bp_only
    assert "### Architecture Blueprints" in rendered_bp_only

    assert render_portfolio_index_sections([]) == ""


def test_project_portfolio_index_preserves_surrounding_prose():
    item = parse_portfolio_item(
        _sample_markdown(title="Item One", summary="Concise summary."),
        "portfolio/item-one.md",
    )
    assert item
    template = (
        "## Enterprise Transformation\n\n"
        "BAT and BBC Studios remain here.\n\n"
        f"{PORTFOLIO_AUTO_MARKER}\n\n"
        "---\n\n*© 2026 Alexandre Franco.*\n"
    )
    out = project_portfolio_index(template, [item])
    assert PORTFOLIO_AUTO_MARKER not in out
    assert "BAT and BBC Studios remain here." in out
    assert "Item One" in out
    assert "*© 2026 Alexandre Franco.*" in out

    # No marker -> unchanged
    assert project_portfolio_index("# Plain page\n", [item]) == "# Plain page\n"


def test_render_portfolio_item_page_with_live_demo_and_companions():
    raw = _sample_markdown(
        title="CAS Platform",
        source_repo="ideas-to-life-cas",
        related_links=[
            {"label": "CAS Long-Form Narrative", "path": "narratives/cas.md"},
            {"label": "Deterministic Delta Post", "path": "tech-blog/posts/delta.md"},
        ],
        demo_section="## Live Demonstration\n\n[CAS Showcase](https://cas.example.workers.dev/)",
    )
    item = parse_portfolio_item(raw, "portfolio/2026-12-15-cas.md")
    assert item is not None

    rendered = render_portfolio_item_page(item.body, item)

    # Proof strip precedes ## Challenge
    assert 'class="portfolio-proof-strip"' in rendered
    assert rendered.index('class="portfolio-proof-strip"') < rendered.index("## Challenge")
    assert "Live Demo" in rendered
    assert "ideas-to-life-cas" in rendered
    assert "https://cas.example.workers.dev/" in rendered
    assert "#system-architecture" in rendered

    # Upstream 4-section order preserved intact
    idx_ch = rendered.index("## Challenge")
    idx_app = rendered.index("## My Approach")
    idx_res = rendered.index("## Results & Impact")
    idx_vis = rendered.index("## Visual Assets")
    idx_demo = rendered.index("## Live Demonstration")
    assert idx_ch < idx_app < idx_res < idx_vis < idx_demo

    # Companion deep dives and closing CTA appear before copyright footer
    idx_comp = rendered.index("## Companion Deep Dives")
    idx_cta = rendered.index('class="portfolio-cta"')
    idx_copy = rendered.index("*© 2026 Alexandre Franco.")
    assert idx_demo < idx_comp < idx_cta < idx_copy
    assert "../narratives/cas.md" in rendered
    assert "../tech-blog/posts/delta.md" in rendered
    assert "../contact.md#advisory-brief" in rendered


def test_render_portfolio_item_page_without_demo_or_companions():
    raw = _sample_markdown(
        title="Working System Item",
        source_repo="interview-playbook-generator",
    )
    item = parse_portfolio_item(raw, "portfolio/working.md")
    assert item is not None

    rendered = render_portfolio_item_page(item.body, item)
    assert 'class="portfolio-proof-strip"' in rendered
    assert "Working System" in rendered
    assert "Open Live Demo" not in rendered
    assert "#system-architecture" in rendered
    assert "## Companion Deep Dives" not in rendered
    assert 'class="portfolio-cta"' in rendered
    assert rendered.index('class="portfolio-cta"') < rendered.index("*© 2026 Alexandre Franco.")


def test_render_portfolio_item_page_enhances_mermaid_diagrams():
    raw = _sample_markdown(
        title="Diagram Test",
        source_repo="repo-diag",
    )
    item = parse_portfolio_item(raw, "portfolio/diagram-test.md")
    assert item is not None

    rendered = render_portfolio_item_page(item.body, item)
    assert '<div class="portfolio-diagram-frame" markdown="1">' in rendered
    assert "```mermaid\nflowchart TB\n" in rendered
    assert "flowchart LR" not in rendered
    assert "A[In] --> B[Out]" in rendered

    # Non-LR diagrams stay unchanged in orientation while still framed
    seq_raw = raw.replace("flowchart LR\n  A[In] --> B[Out]", "sequenceDiagram\n  A->>B: Ping")
    seq_item = parse_portfolio_item(seq_raw, "portfolio/seq-test.md")
    assert seq_item is not None
    seq_rendered = render_portfolio_item_page(seq_item.body, seq_item)
    assert '<div class="portfolio-diagram-frame" markdown="1">' in seq_rendered
    assert "```mermaid\nsequenceDiagram\n" in seq_rendered


def test_validate_portfolio_items_draft_with_todos_is_non_blocking(docs_tree: Path, policy_clean: Path):
    portfolio_dir = docs_tree / "portfolio"
    portfolio_dir.mkdir()
    (portfolio_dir / "index.md").write_text("# Portfolio\n", encoding="utf-8")
    (portfolio_dir / "draft-item.md").write_text(
        _sample_markdown(
            title="Draft Item",
            status="draft",
            challenge_body="[TODO: finish draft]",
        ),
        encoding="utf-8",
    )
    findings = validate_portfolio_items(str(docs_tree), str(policy_clean))
    assert not any(f.blocking for f in findings)


def test_validate_portfolio_items_port_001_to_006(docs_tree: Path, policy_clean: Path):
    portfolio_dir = docs_tree / "portfolio"
    portfolio_dir.mkdir()
    narratives_dir = docs_tree / "narratives"
    narratives_dir.mkdir()
    (narratives_dir / "cas.md").write_text("# CAS\n", encoding="utf-8")
    blog_dir = docs_tree / "tech-blog" / "posts"
    blog_dir.mkdir(parents=True)
    (blog_dir / "draft-post.md").write_text("---\ntitle: Draft\nstatus: draft\n---\n# Draft\n", encoding="utf-8")
    (blog_dir / "approved-post.md").write_text("---\ntitle: Approved\nstatus: approved\n---\n# Approved\n", encoding="utf-8")

    # PORT-001: [TODO in approved item
    (portfolio_dir / "todo.md").write_text(
        _sample_markdown(title="Has TODO", source_repo="repo-todo", challenge_body="Need metrics [TODO: add X]."),
        encoding="utf-8",
    )
    # PORT-002: missing PUBLIC banner & footer
    (portfolio_dir / "no-ip.md").write_text(
        "---\ntitle: No IP\ndate: 2026-12-15\ntarget: portfolio\nstatus: approved\nsource_repo: repo-noip\n---\n\n"
        "# No IP\n\n## Challenge\n\nHi.\n\n## My Approach\n\nOk.\n\n## Results & Impact\n\nDone.\n\n"
        "## Visual Assets\n\n### System Architecture\n\n```mermaid\nflowchart LR\nA-->B\n```\n",
        encoding="utf-8",
    )
    # PORT-003: rejected terminology variant
    (portfolio_dir / "bad-term.md").write_text(
        _sample_markdown(title="Bad Term", source_repo="repo-term", challenge_body="Built an AI-native system."),
        encoding="utf-8",
    )
    # PORT-004: missing ## Results & Impact and Mermaid fence
    (portfolio_dir / "bad-struct.md").write_text(
        "---\ntitle: Bad Struct\ndate: 2026-12-15\ntarget: portfolio\nstatus: approved\nsource_repo: repo-struct\n---\n\n"
        "# Bad Struct\n\n> [!NOTE]\n> **Classification Level**: `PUBLIC` — Portfolio.\n\n"
        "## Challenge\n\nHi.\n\n## My Approach\n\nOk.\n\n---\n\n*© 2026 Alexandre Franco. Ideas-to-Life. All rights reserved.*\n",
        encoding="utf-8",
    )
    # PORT-005: duplicate source_repo across two approved items
    (portfolio_dir / "dup-a.md").write_text(
        _sample_markdown(title="Dup A", source_repo="shared-repo"),
        encoding="utf-8",
    )
    (portfolio_dir / "dup-b.md").write_text(
        _sample_markdown(title="Dup B", source_repo="shared-repo"),
        encoding="utf-8",
    )
    # PORT-006: invalid related_links (missing file + unapproved tech-blog post) and invalid evidence_tier
    (portfolio_dir / "bad-meta.md").write_text(
        _sample_markdown(
            title="Bad Meta",
            source_repo="repo-meta",
            evidence_tier="InvalidTier",
            related_links=[
                {"label": "Missing", "path": "narratives/missing.md"},
                {"label": "Draft Blog", "path": "tech-blog/posts/draft-post.md"},
                {"label": "Approved Blog", "path": "tech-blog/posts/approved-post.md"},
            ],
        ),
        encoding="utf-8",
    )

    findings = validate_portfolio_items(str(docs_tree), str(policy_clean))
    codes_by_file: dict[str, set[str]] = {}
    for f in findings:
        assert f.blocking is True
        codes_by_file.setdefault(f.file, set()).add(f.code)

    assert "PORT-001" in codes_by_file["portfolio/todo.md"]
    assert "PORT-002" in codes_by_file["portfolio/no-ip.md"]
    assert "PORT-003" in codes_by_file["portfolio/bad-term.md"]
    assert "PORT-004" in codes_by_file["portfolio/bad-struct.md"]
    assert "PORT-005" in codes_by_file.get("portfolio/dup-b.md", set())
    assert "PORT-006" in codes_by_file["portfolio/bad-meta.md"]
    # Approved blog link should not trigger PORT-006 by itself
    assert any("draft-post.md" in f.message for f in findings if f.file == "portfolio/bad-meta.md")
    assert any("missing.md" in f.message for f in findings if f.file == "portfolio/bad-meta.md")
    assert not any("approved-post.md" in f.message for f in findings if f.file == "portfolio/bad-meta.md")


def test_validate_governance_cli_exits_nonzero_on_blocking_portfolio_finding(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    docs_dir = tmp_path / "docs"
    portfolio_dir = docs_dir / "portfolio"
    portfolio_dir.mkdir(parents=True)
    gov_dir = tmp_path / "governance"
    gov_dir.mkdir()
    (gov_dir / "terminology.yaml").write_text(
        yaml.safe_dump({"canonical_terms": {"AI native": {"reject": ["AI-native"]}}}),
        encoding="utf-8",
    )

    clean_item = _sample_markdown(title="Clean Item", source_repo="clean-repo")
    item_path = portfolio_dir / "clean.md"
    item_path.write_text(clean_item, encoding="utf-8")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("sys.argv", ["validate_governance.py"])
    # Clean tree exits normally (0 / returns None)
    validate_governance.main()

    # Introducing [TODO in approved item causes SystemExit(1)
    item_path.write_text(
        _sample_markdown(title="Dirty Item", source_repo="clean-repo", challenge_body="[TODO: fix]"),
        encoding="utf-8",
    )
    with pytest.raises(SystemExit) as exc_info:
        validate_governance.main()
    assert exc_info.value.code == 1

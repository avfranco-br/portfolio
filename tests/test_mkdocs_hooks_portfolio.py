"""Hook integration tests for Portfolio approval filtering, NOT_IN_NAV, and projection."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from mkdocs.structure.files import File, Files, InclusionLevel

import mkdocs_hooks


def _make_file(rel_path: str, docs_dir: Path, site_dir: Path) -> File:
    return File(rel_path, str(docs_dir), str(site_dir), use_directory_urls=True)


def test_on_files_filters_unapproved_portfolio_items_and_marks_approved_not_in_nav(tmp_path: Path):
    docs_dir = tmp_path / "docs"
    site_dir = tmp_path / "site"
    portfolio_dir = docs_dir / "portfolio"
    portfolio_dir.mkdir(parents=True)
    site_dir.mkdir()

    (portfolio_dir / "index.md").write_text("# Portfolio\n", encoding="utf-8")
    (portfolio_dir / "approved-item.md").write_text(
        "---\ntitle: Approved\ndate: 2026-12-15\ntarget: portfolio\nstatus: approved\nsource_repo: repo-a\n---\n# Approved\n",
        encoding="utf-8",
    )
    (portfolio_dir / "draft-item.md").write_text(
        "---\ntitle: Draft\ndate: 2026-12-15\ntarget: portfolio\nstatus: draft\nsource_repo: repo-b\n---\n# Draft\n",
        encoding="utf-8",
    )
    (portfolio_dir / "missing-status.md").write_text(
        "---\ntitle: No Status\ndate: 2026-12-15\ntarget: portfolio\n---\n# No Status\n",
        encoding="utf-8",
    )
    (docs_dir / "index.md").write_text("# Home\n", encoding="utf-8")

    files = Files(
        [
            _make_file("index.md", docs_dir, site_dir),
            _make_file("portfolio/index.md", docs_dir, site_dir),
            _make_file("portfolio/approved-item.md", docs_dir, site_dir),
            _make_file("portfolio/draft-item.md", docs_dir, site_dir),
            _make_file("portfolio/missing-status.md", docs_dir, site_dir),
        ]
    )

    result = mkdocs_hooks.on_files(files, {"docs_dir": str(docs_dir)})
    paths = [f.src_path for f in result]
    assert "index.md" in paths
    assert "portfolio/index.md" in paths
    assert "portfolio/approved-item.md" in paths
    assert "portfolio/draft-item.md" not in paths
    assert "portfolio/missing-status.md" not in paths

    approved_file = next(f for f in result if f.src_path == "portfolio/approved-item.md")
    assert approved_file.inclusion == InclusionLevel.NOT_IN_NAV


def test_on_page_markdown_projects_portfolio_index(tmp_path: Path):
    docs_dir = tmp_path / "docs"
    portfolio_dir = docs_dir / "portfolio"
    portfolio_dir.mkdir(parents=True)

    (portfolio_dir / "2026-12-15-cas.md").write_text(
        "---\ntitle: CAS Platform\ndate: 2026-12-15\ntarget: portfolio\nstatus: approved\nsource_repo: ideas-to-life-cas\nsummary: Traceable architecture governance.\n---\n"
        "# CAS Platform\n\n## Challenge\n\nDrift happens.\n\n## Live Demonstration\n\n[CAS Showcase](https://cas.example.workers.dev/)\n",
        encoding="utf-8",
    )
    index_md = "# Portfolio\n\n## Enterprise Transformation\n\nBAT card.\n\n<!-- PORTFOLIO_ITEMS:AUTO -->\n"
    (portfolio_dir / "index.md").write_text(index_md, encoding="utf-8")

    page = SimpleNamespace(file=SimpleNamespace(src_path="portfolio/index.md"))
    rendered = mkdocs_hooks.on_page_markdown(
        index_md,
        page=page,
        config={"docs_dir": str(docs_dir)},
        files=Files([]),
    )
    assert rendered is not None
    assert "<!-- PORTFOLIO_ITEMS:AUTO -->" not in rendered
    assert "CAS Platform" in rendered
    assert "2026-12-15-cas.md" in rendered
    assert "https://cas.example.workers.dev/" in rendered


def test_on_page_markdown_injects_proof_strip_and_cta_on_portfolio_item(tmp_path: Path):
    docs_dir = tmp_path / "docs"
    portfolio_dir = docs_dir / "portfolio"
    portfolio_dir.mkdir(parents=True)

    full_md = (
        "---\n"
        'title: "CAS Platform"\n'
        "date: 2026-12-15\n"
        "target: portfolio\n"
        "status: approved\n"
        "source_repo: ideas-to-life-cas\n"
        "---\n\n"
        "# CAS Platform\n\n"
        "> [!NOTE]\n"
        "> **Classification Level**: `PUBLIC` — Alexandre Franco Enterprise Architecture Portfolio.\n\n"
        "## Challenge\n\nArchitecture packs drift.\n\n"
        "## My Approach\n\nBuilt CAS.\n\n"
        "## Results & Impact\n\n- Traceable decisions.\n\n"
        "## Visual Assets\n\n### System Architecture\n\n```mermaid\nflowchart LR\n  A --> B\n```\n\n"
        "## Live Demonstration\n\n[CAS Showcase](https://cas.example.workers.dev/)\n\n"
        "---\n\n*© 2026 Alexandre Franco. Ideas-to-Life. All rights reserved.*\n"
    )
    item_path = portfolio_dir / "2026-12-15-cas.md"
    item_path.write_text(full_md, encoding="utf-8")

    # MkDocs passes body markdown (without frontmatter) into on_page_markdown
    body_markdown = full_md.split("---\n\n", 1)[1]
    page = SimpleNamespace(file=SimpleNamespace(src_path="portfolio/2026-12-15-cas.md"))

    rendered = mkdocs_hooks.on_page_markdown(
        body_markdown,
        page=page,
        config={"docs_dir": str(docs_dir)},
        files=Files([]),
    )
    assert rendered is not None
    assert not rendered.lstrip().startswith("---")
    assert 'class="portfolio-proof-strip"' in rendered
    assert rendered.index('class="portfolio-proof-strip"') < rendered.index("## Challenge")
    assert 'class="portfolio-cta"' in rendered
    assert rendered.index('class="portfolio-cta"') < rendered.index("*© 2026 Alexandre Franco.")


def test_on_files_marks_selected_work_redirect_not_in_nav(tmp_path: Path):
    docs_dir = tmp_path / "docs"
    site_dir = tmp_path / "site"
    docs_dir.mkdir()
    site_dir.mkdir()
    (docs_dir / "selected-work.md").write_text("# Redirecting\n", encoding="utf-8")

    files = Files([_make_file("selected-work.md", docs_dir, site_dir)])
    result = mkdocs_hooks.on_files(files, {"docs_dir": str(docs_dir)})
    paths = [f.src_path for f in result]
    assert "selected-work.md" in paths
    sw_file = next(f for f in result if f.src_path == "selected-work.md")
    assert sw_file.inclusion == InclusionLevel.NOT_IN_NAV

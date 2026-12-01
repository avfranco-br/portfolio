"""Tests for src/scripts/deploy_skills.py.

All unit tests run hermetically under tmp_path; the final regression guard
validates the real repository src/skills/ directory.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from deploy_skills import REPO_ROOT, deploy_all, discover_skills, main


def _write_skill(root: Path, name: str, body: str = "Step 1: do work.\n", extra: dict[str, str] | None = None) -> Path:
    """Create a valid skill directory under root/<name>."""
    skill_dir = root / name
    skill_dir.mkdir(parents=True, exist_ok=True)
    skill_md = (
        f"---\n"
        f"name: {name}\n"
        f"description: Use this skill for {name} tasks.\n"
        f"---\n\n"
        f"# {name}\n\n"
        f"{body}"
    )
    (skill_dir / "SKILL.md").write_text(skill_md, encoding="utf-8")
    if extra:
        for rel, content in extra.items():
            p = skill_dir / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
    return skill_dir


def test_deploy_new_skill_copies_files_and_subdirs(tmp_path: Path):
    """Deploying a new skill copies SKILL.md and nested subdirectories."""
    src = tmp_path / "src_skills"
    dst = tmp_path / "target_skills"
    _write_skill(
        src,
        "my-skill",
        extra={
            "references/guide.md": "# Guide\n",
            "scripts/helper.py": "print('ok')\n",
        },
    )

    rc, results = deploy_all(src, dst)
    assert rc == 0
    assert results == [
        {"skill": "my-skill", "status": "deployed", "target": str(dst / "my-skill")}
    ]
    assert (dst / "my-skill" / "SKILL.md").is_file()
    assert (dst / "my-skill" / "references" / "guide.md").read_text(encoding="utf-8") == "# Guide\n"
    assert (dst / "my-skill" / "scripts" / "helper.py").read_text(encoding="utf-8") == "print('ok')\n"


def test_deploy_updates_managed_skill_and_removes_stale_files(tmp_path: Path):
    """Updating a managed skill replaces changed content and deletes stale target files."""
    src = tmp_path / "src_skills"
    dst = tmp_path / "target_skills"
    _write_skill(src, "alpha", body="v1\n", extra={"references/old.md": "old\n"})
    rc, _ = deploy_all(src, dst)
    assert rc == 0
    assert (dst / "alpha" / "references" / "old.md").exists()

    # Update source: change body and remove references/old.md
    (src / "alpha" / "references" / "old.md").unlink()
    (src / "alpha" / "references").rmdir()
    _write_skill(src, "alpha", body="v2\n")

    rc, results = deploy_all(src, dst)
    assert rc == 0
    assert results[0]["status"] == "updated"
    assert "v2" in (dst / "alpha" / "SKILL.md").read_text(encoding="utf-8")
    assert not (dst / "alpha" / "references" / "old.md").exists()


def test_deploy_preserves_unmanaged_skills(tmp_path: Path):
    """Deploying managed skills must leave unmanaged target skills (e.g. speckit-*) untouched."""
    src = tmp_path / "src_skills"
    dst = tmp_path / "target_skills"
    _write_skill(src, "custom-skill")
    _write_skill(dst, "speckit-plan", body="Upstream speckit content\n")

    rc, results = deploy_all(src, dst)
    assert rc == 0
    assert results[0]["status"] == "deployed"
    assert (dst / "speckit-plan" / "SKILL.md").is_file()
    assert "Upstream speckit content" in (dst / "speckit-plan" / "SKILL.md").read_text(encoding="utf-8")


def test_dry_run_makes_no_changes(tmp_path: Path):
    """Dry-run reports planned changes without writing or modifying target files."""
    src = tmp_path / "src_skills"
    dst = tmp_path / "target_skills"
    _write_skill(src, "alpha", body="v1\n")

    rc, results = deploy_all(src, dst, dry_run=True)
    assert rc == 0
    assert results[0]["status"] == "would-deploy"
    assert not dst.exists()

    # Deploy for real, then modify source and dry-run again
    deploy_all(src, dst)
    _write_skill(src, "alpha", body="v2\n")
    rc, results = deploy_all(src, dst, dry_run=True)
    assert rc == 0
    assert results[0]["status"] == "would-update"
    assert "v1" in (dst / "alpha" / "SKILL.md").read_text(encoding="utf-8")


def test_check_mode_detects_missing_and_drifted_skills(tmp_path: Path):
    """--check exits 1 when target is missing or drifted, and 0 when in sync."""
    src = tmp_path / "src_skills"
    dst = tmp_path / "target_skills"
    _write_skill(src, "alpha", body="v1\n")

    # Missing target
    rc, results = deploy_all(src, dst, check=True)
    assert rc == 1
    assert results[0]["status"] == "out-of-sync"

    # Deploy -> in sync
    deploy_all(src, dst)
    rc, results = deploy_all(src, dst, check=True)
    assert rc == 0
    assert results[0]["status"] == "in-sync"

    # Drift in target -> out of sync
    (dst / "alpha" / "SKILL.md").write_text("tampered", encoding="utf-8")
    rc, results = deploy_all(src, dst, check=True)
    assert rc == 1
    assert results[0]["status"] == "out-of-sync"


def test_selected_skill_filter_and_unknown_skill_error(tmp_path: Path):
    """--skill deploys only selected skills and fails with exit 1 for unknown names."""
    src = tmp_path / "src_skills"
    dst = tmp_path / "target_skills"
    _write_skill(src, "alpha")
    _write_skill(src, "beta")

    rc = main(["--source", str(src), "--target", str(dst), "--skill", "beta"])
    assert rc == 0
    assert not (dst / "alpha").exists()
    assert (dst / "beta" / "SKILL.md").is_file()

    rc_err = main(["--source", str(src), "--target", str(dst), "--skill", "nonexistent"])
    assert rc_err == 1


def test_invalid_skill_fails_fast_without_modifying_target(tmp_path: Path):
    """An invalid skill anywhere in source fails validation before any target writes."""
    src = tmp_path / "src_skills"
    dst = tmp_path / "target_skills"
    _write_skill(src, "good-skill")

    # Skill missing description
    bad_dir = src / "bad-skill"
    bad_dir.mkdir(parents=True)
    (bad_dir / "SKILL.md").write_text("---\nname: bad-skill\n---\n\n# Bad\n", encoding="utf-8")

    rc, results = deploy_all(src, dst)
    assert rc == 1
    assert results[0]["status"] == "error"
    assert not dst.exists()

    # Skill missing SKILL.md completely
    (bad_dir / "SKILL.md").unlink()
    rc2, results2 = deploy_all(src, dst)
    assert rc2 == 1
    assert "missing required SKILL.md" in results2[0]["message"]
    assert not dst.exists()


def test_idempotent_second_run_reports_unchanged(tmp_path: Path):
    """Running deploy a second time with no source changes reports unchanged."""
    src = tmp_path / "src_skills"
    dst = tmp_path / "target_skills"
    _write_skill(src, "alpha")

    rc1, res1 = deploy_all(src, dst)
    assert rc1 == 0
    assert res1[0]["status"] == "deployed"

    rc2, res2 = deploy_all(src, dst)
    assert rc2 == 0
    assert res2[0]["status"] == "unchanged"


def test_real_repo_src_skills_valid():
    """The real repository src/skills/ directory contains valid skills including publish-tech-blog."""
    src_skills = REPO_ROOT / "src" / "skills"
    assert src_skills.is_dir(), f"Expected src/skills directory at {src_skills}"
    discovered = discover_skills(src_skills)
    names = [p.name for p in discovered]
    assert "publish-tech-blog" in names

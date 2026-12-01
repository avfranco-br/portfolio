"""Deploy version-controlled custom skills from src/skills/ to .agents/skills/.

Run via:
    python src/scripts/deploy_skills.py
    python src/scripts/deploy_skills.py --check
    python src/scripts/deploy_skills.py --dry-run --skill publish-tech-blog

Deterministic and idempotent: validates all selected skill directories up front
(requiring SKILL.md with valid YAML frontmatter `name` and `description`), then
copies only managed skills into the target directory while preserving unmanaged
directories such as `speckit-*`.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent.parent
DEFAULT_SOURCE_DIR = REPO_ROOT / "src" / "skills"
DEFAULT_TARGET_DIR = REPO_ROOT / ".agents" / "skills"

IGNORED_NAMES = {".DS_Store", "__pycache__"}
FRONTMATTER_RE = re.compile(r"^---\s*\r?\n(.*?)\r?\n---(?:\r?\n|$)", re.DOTALL)


def _is_ignored(path: Path, root: Path) -> bool:
    """Return True if any path segment below root is ignored or a .pyc file."""
    rel_parts = path.relative_to(root).parts
    if any(part in IGNORED_NAMES for part in rel_parts):
        return True
    return path.is_file() and path.suffix == ".pyc"


def _collect_tree(root: Path) -> tuple[set[str], dict[str, bytes]]:
    """Collect relative directory paths and file byte contents under root."""
    dirs: set[str] = set()
    files: dict[str, bytes] = {}
    for entry in sorted(root.rglob("*")):
        if _is_ignored(entry, root):
            continue
        rel = entry.relative_to(root).as_posix()
        if entry.is_dir():
            dirs.add(rel)
        elif entry.is_file():
            files[rel] = entry.read_bytes()
    return dirs, files


def validate_skill_dir(skill_dir: Path) -> dict:
    """Validate SKILL.md presence and YAML frontmatter contract for a skill directory."""
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        raise ValueError(f"Skill '{skill_dir.name}' is missing required SKILL.md")

    content = skill_md.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(content)
    if not match:
        raise ValueError(f"Skill '{skill_dir.name}' SKILL.md is missing YAML frontmatter")

    try:
        frontmatter = yaml.safe_load(match.group(1))
    except yaml.YAMLError as exc:
        raise ValueError(f"Skill '{skill_dir.name}' has invalid YAML frontmatter: {exc}") from exc

    if not isinstance(frontmatter, dict):
        raise ValueError(f"Skill '{skill_dir.name}' frontmatter must be a YAML mapping")

    for required_field in ("name", "description"):
        val = frontmatter.get(required_field)
        if not isinstance(val, str) or not val.strip():
            raise ValueError(
                f"Skill '{skill_dir.name}' frontmatter must define a non-empty '{required_field}'"
            )

    return frontmatter


def discover_skills(source_dir: Path, selected: list[str] | None = None) -> list[Path]:
    """Discover and validate managed skill directories under source_dir."""
    if not source_dir.is_dir():
        raise ValueError(f"Source skills directory does not exist: {source_dir}")

    if selected:
        candidates: list[Path] = []
        for name in sorted(set(selected)):
            skill_dir = source_dir / name
            if not skill_dir.is_dir():
                raise ValueError(f"Requested skill '{name}' not found in {source_dir}")
            candidates.append(skill_dir)
    else:
        candidates = sorted(
            p for p in source_dir.iterdir() if p.is_dir() and not p.name.startswith(".")
        )

    for skill_dir in candidates:
        validate_skill_dir(skill_dir)

    return candidates


def dirs_match(src: Path, dst: Path) -> bool:
    """Return True if dst is a real directory matching src's non-ignored tree and bytes."""
    if not dst.exists() or dst.is_symlink() or not dst.is_dir():
        return False
    return _collect_tree(src) == _collect_tree(dst)


def deploy_skill(src: Path, target_dir: Path, dry_run: bool = False) -> str:
    """Deploy a single validated skill directory into target_dir."""
    dst = target_dir / src.name
    if dst.exists() and not dst.is_symlink() and dirs_match(src, dst):
        return "unchanged"

    exists_or_link = dst.exists() or dst.is_symlink()
    if dry_run:
        return "would-update" if exists_or_link else "would-deploy"

    target_dir.mkdir(parents=True, exist_ok=True)
    if dst.is_symlink() or dst.is_file():
        dst.unlink()
    elif dst.exists():
        shutil.rmtree(dst)

    shutil.copytree(
        src,
        dst,
        ignore=shutil.ignore_patterns(*IGNORED_NAMES, "*.pyc"),
    )
    return "updated" if exists_or_link else "deployed"


def deploy_all(
    source_dir: Path,
    target_dir: Path,
    selected: list[str] | None = None,
    dry_run: bool = False,
    check: bool = False,
) -> tuple[int, list[dict]]:
    """Validate and deploy or check all selected skills."""
    try:
        skills = discover_skills(source_dir, selected=selected)
    except ValueError as exc:
        return 1, [{"skill": "*", "status": "error", "message": str(exc)}]

    results: list[dict] = []
    if check:
        all_in_sync = True
        for src in skills:
            dst = target_dir / src.name
            in_sync = dirs_match(src, dst)
            if not in_sync:
                all_in_sync = False
            results.append(
                {
                    "skill": src.name,
                    "status": "in-sync" if in_sync else "out-of-sync",
                    "target": str(dst),
                }
            )
        return (0 if all_in_sync else 1), results

    for src in skills:
        status = deploy_skill(src, target_dir, dry_run=dry_run)
        results.append(
            {
                "skill": src.name,
                "status": status,
                "target": str(target_dir / src.name),
            }
        )

    return 0, results


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Deploy managed custom skills from src/skills/ to .agents/skills/."
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=DEFAULT_SOURCE_DIR,
        help=f"Source skills directory (default: {DEFAULT_SOURCE_DIR})",
    )
    parser.add_argument(
        "--target",
        type=Path,
        default=DEFAULT_TARGET_DIR,
        help=f"Target skills directory (default: {DEFAULT_TARGET_DIR})",
    )
    parser.add_argument(
        "--skill",
        action="append",
        dest="skills",
        help="Deploy or check only the named skill (repeatable).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate skills and print planned actions without modifying target.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check whether target skills match source; exit 1 if missing or drifted.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    rc, results = deploy_all(
        source_dir=args.source,
        target_dir=args.target,
        selected=args.skills,
        dry_run=args.dry_run,
        check=args.check,
    )

    if not results:
        print(f"No skills found in {args.source}")
        return rc

    for entry in results:
        if entry["status"] == "error":
            print(f"[ERROR] {entry['message']}", file=sys.stderr)
        else:
            print(f"[{entry['status'].upper()}] {entry['skill']} -> {entry['target']}")

    return rc


if __name__ == "__main__":
    raise SystemExit(main())

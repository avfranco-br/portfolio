---
name: publish-tech-blog
description: >-
  Use this skill when the user asks how to publish a new Tech Blog post,
  or asks to prepare, validate, and publish Markdown articles under
  docs/tech-blog/posts/ in this MkDocs portfolio repository.
---

# Publish Tech Blog Post

End-to-end runbook for preparing, validating, and publishing technical blog
articles in this MkDocs Material portfolio repository.

## Steps

1. **Verify file path and frontmatter**
   - Location and filename: `docs/tech-blog/posts/YYYY-MM-DD-<slug>.md`
   - Required YAML frontmatter fields:
     - `title`, `description`, `author`, `tags`, `slug` (controls URL `/tech-blog/<slug>/`)
     - `pubDate: YYYY-MM-DD` (or `date`; `src/scripts/mkdocs_hooks.py` maps `pubDate` to `date` automatically)
     - `status: approved` (posts with `draft`, `review`, or missing `status` are excluded by `src/scripts/mkdocs_hooks.py`)

2. **Add IP metadata and excerpt delimiter**
   - Insert the IP classification banner **directly after the `# H1` title** (not before it — avoid running `python src/scripts/validate_governance.py --fix-ip` blindly, as it prepends the banner before `# H1` and breaks consistency with existing posts):
     ```markdown
     > [!NOTE]
     > **Classification Level**: `PUBLIC - THOUGHT LEADERSHIP` — Alexandre Franco Enterprise Architecture Portfolio.
     ```
   - Insert `<!-- more -->` after the opening intro paragraph(s) (before the first `## ` heading) so the blog landing page renders an excerpt instead of the full post.
   - Append the canonical IP copyright footer at the end of the file:
     ```markdown
     ---

     *© 2026 Alexandre Franco. Ideas-to-Life. All rights reserved.*
     ```

3. **Update the Tech Blog directory table**
   - Add a row at the top of the `## Articles at a Glance` table in `docs/tech-blog/index.md` (reverse chronological order):
     `| Mon YYYY | [Article Title](posts/YYYY-MM-DD-<slug>.md) | Topic | X min |`
     (estimate read time at ~200–220 words per minute).
   - Do **not** edit `mkdocs.yml`; the Material `blog` plugin discovers approved posts automatically.

4. **Validate locally**
   - Run full governance validation:
     ```bash
     bash src/scripts/run_governance.sh
     ```
     Confirm `mkdocs build --strict` exits 0 and `validate_governance.py` reports 0 terminology inconsistencies, valid frontmatter status, and 0 IP warnings.
   - Verify rendered output exists for each new slug:
     `site/tech-blog/<slug>/index.html`
   - Run the validator test suite:
     ```bash
     .venv/bin/pytest tests/ || pytest tests/
     ```

5. **Commit and push**
   - Inspect `git status` and `git diff` before staging (`src/scripts/run_governance.sh` runs `src/scripts/build_favicons.py`, so avoid staging unrelated files).
   - Stage only `docs/tech-blog/index.md` and the new post file(s) under `docs/tech-blog/posts/`.
   - Commit using a conventional message, e.g. `feat(tech-blog): publish <topic> article`.
   - **Direct push to `main`**: triggers `.github/workflows/portfolio-governance.yml` and `.github/workflows/deploy.yml` (GitHub Pages).
   - **Via Pull Request**: `.github/workflows/cas-validate-sdd.yml` flags any PR touching `docs/*` without a `specs/` change; include `[skip-governance]` in the last commit message for prose-only blog posts.

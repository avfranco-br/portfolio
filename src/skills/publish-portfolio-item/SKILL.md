---
name: publish-portfolio-item
description: >-
  Use this skill when curating, validating, and publishing a new portfolio case
  study from tmp/portfolio-items/ into docs/portfolio/ in under 3 minutes.
---

# Publish Portfolio Case Study

End-to-end runbook for promoting curated portfolio candidates into `docs/portfolio/` while preserving the upstream 4-section editorial body and passing all `PORT-001`–`PORT-006` governance gates.

## Steps

1. **Place the candidate file**
   - Destination: `docs/portfolio/YYYY-MM-DD-<slug>.md` (URL will resolve to `/portfolio/YYYY-MM-DD-<slug>/`, hidden from left sidebar navigation).
   - Check `docs/portfolio/` first so you do not duplicate an already-approved `source_repo` (`PORT-005`).

2. **Normalize YAML frontmatter**
   - Required fields:
     - `title`, `date` (`YYYY-MM-DD`), `target: portfolio`, `status: approved` (items with `draft`, `review`, or missing `status` are excluded automatically).
     - `source_repo` (for built/live systems) or `source` (for conceptual blueprints).
   - Optional fields (defaults derived automatically if omitted):
     - `summary`: concise 1-sentence card description (`<= 180` chars).
     - `evidence_tier`: `Live Demo` | `Working System` | `Architecture Blueprint` (auto-derived from `## Live Demonstration` link and `source_repo`).
     - `related_links`: list of `{label, path}` items relative to `docs/` (targets under `tech-blog/` must be `status: approved`).

3. **Clean placeholders and add IP metadata**
   - Remove any `[TODO` lines or suffixes (`PORT-001`), keeping honest prose noting unmeasured baselines.
   - Preserve the upstream 4-section editorial body order untouched (`# H1`, `## Challenge`, `## My Approach`, `## Results & Impact`, `## Visual Assets` + `### System Architecture` with ```` ```mermaid ````, optional `## Live Demonstration`). The Executive Proof Summary and closing CTA are injected dynamically at build time.
   - Insert the canonical `PUBLIC` IP banner directly after `# H1`:
     ```markdown
     > [!NOTE]
     > **Classification Level**: `PUBLIC` — Alexandre Franco Enterprise Architecture Portfolio.
     ```
   - Append the canonical IP copyright footer at the end of the file:
     ```markdown
     ---

     *© 2026 Alexandre Franco. Ideas-to-Life. All rights reserved.*
     ```
   - Do **not** edit `mkdocs.yml` or `docs/portfolio/index.md`; `<!-- PORTFOLIO_ITEMS:AUTO -->` projects cards automatically.

4. **Validate locally**
   - Run the unit and governance tests:
     ```bash
     .venv/bin/pytest tests/ -v
     bash src/scripts/run_governance.sh
     ```
   - Confirm `mkdocs build --strict` exits `0` and `validate_governance.py` passes with zero `PORT-001`–`PORT-006` findings.

5. **Commit and push**
   - Stage only the curated `docs/portfolio/<slug>.md` file(s) and verify `git status`.
   - Commit with a conventional message, e.g. `feat(portfolio): publish <slug> case study`.

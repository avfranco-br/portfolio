---
title: "Structured Fit Scoring Without Generative Drift or Runaway Token Spend"
date: 2026-12-14
target: portfolio
status: approved
source_repo: jev-cv-jd-evaluator
summary: "Schema-bound CV, proposal, and sprint scoring on Cloudflare Workers AI with deterministic spreadsheet metrics and tiered rate limits."
---

# Structured Fit Scoring Without Generative Drift or Runaway Token Spend

> [!NOTE]
> **Classification Level**: `PUBLIC` — Alexandre Franco Enterprise Architecture Portfolio.

## Challenge

Scoring CVs against job descriptions and freelance proposals against client briefs hit a wall in both directions. Keyword filters missed semantic fit. General-purpose frontier models took several seconds per run, drifted away from fixed JSON schemas, and burned tokens on verbose prose.

Reviewers and candidates in a cohort-based freelancing programme needed fast rubric scores and one clear bottleneck, not long generative rewrites. Long rewrites also invite invented claims when a model tries to sound helpful.

Weekly outreach tracking added a second trap. Sprint spreadsheets arrive with Excel serial dates, mixed date formats, and varied checkmarks across twelve monthly tabs. Handing raw sheets straight to a model mixes maths mistakes into qualitative judgement. Hosting on Cloudflare Workers AI's 10,000-Neuron daily free tier also meant an open endpoint could exhaust the daily allowance in minutes.

## My Approach

I built `jev-evaluator-worker`, a single TypeScript Cloudflare Worker in `src/index.ts`, around the specialised `typesafe/jev` model via the `env.AI.run` Workers AI binding. Rather than prompting for open-ended prose, `src/types.ts` defines a strict `JevResponse` contract with three question types: numeric `score`, discrete `choice`, and binary `noul` decisions. Each evaluation returns typed JSON in one call.

An embedded single-page dashboard (`GET /` and `GET /dashboard` in `src/ui.ts`) serves three task tabs, one-click sample presets, and file uploads for `.md`, `.txt`, `.docx`, `.xlsx`, and `.csv` inputs. Behind it sit three domain routes. `POST /cv-jd` scores `overall_alignment`, `skills_match`, `experience_match`, and `education_match`, picks `biggest_gap`, and returns `recommend_interview`. `POST /upwork-proposal` scores six conversion factors (`hook_strength`, `problem_understanding`, `technical_credibility`, `brevity_and_tone`, `call_to_action`, `scope_budget_fit`), selects `primary_weakness`, and returns `recommend_submission`.

For the cohort's 30-day sprint tracker, I kept raw spreadsheet maths out of the language model. `POST /30-day-attack` runs `normalizeDate` and `computeAttackMetrics` in `src/attack-engine.ts` first. That module parses inconsistent date strings, extracts the trailing 30-day window across Upwork, sales CRM, and social selling tabs, and calculates weekly cohorts and conversion rates in TypeScript. Only those computed totals pass through `buildJevAttackPrompt` to `typesafe/jev` for four rubric scores, `primary_bottleneck`, and an on-track decision.

To protect the free-tier allowance, `getCreditStatus`, `deductCredit`, and `GET /api/credits` enforce daily limits across three tiers. Public callers get 3 runs per day by IP. Passcode holders (`VIP_PASSCODE`) get 15 runs per day and unlock `/30-day-attack`, which returns HTTP 403 to public callers. An `ADMIN_KEY` grants unlimited access, while a global cap of 250 runs resets at 00:00 UTC. Workers logs and traces are enabled in `wrangler.toml` (`head_sampling_rate = 1`, `persist = true`), and GitHub Actions workflows (`.github/workflows/ci.yml` and `deploy.yml`) run `npx tsc --noEmit` before deploying via `cloudflare/wrangler-action@v3`.

Three implementation choices still need revisiting before wider use. First, `USAGE_KV` (86,400-second TTL) is optional and unbound in `wrangler.toml`, so counters fall back to `memoryUsageMap` and reset when a Worker isolate recycles. Second, `VIP_PASSCODE` sits in plaintext `[vars]` inside `wrangler.toml`. Three legacy starter routes (`/classify`, `/risk`, `/evaluate`) in `src/index.ts` also bypass `getCreditStatus`. Third, CI checks TypeScript types only, with no automated unit or integration tests yet.

## Results & Impact

- **Single-call typed evaluations implemented**: Three domain endpoints (`/cv-jd`, `/upwork-proposal`, `/30-day-attack`) and an embedded three-tab dashboard (`src/ui.ts`) ship in one Worker (`jev-evaluator-worker`), returning structured `score`, `choice`, and `noul` outputs defined in `src/types.ts`.
- **Deterministic sprint parsing separated from AI judgement**: `src/attack-engine.ts` computes trailing 30-day windows, weekly cohorts, and conversion rates before `typesafe/jev` scores bottlenecks, keeping spreadsheet arithmetic out of the model.
- **Tiered budget controls active in code**: Per-IP public limits (3/day), passcode limits (15/day), HTTP 403 gating on `/30-day-attack`, and a 250/day global cap are implemented in `src/index.ts`, with persistent `USAGE_KV` binding and legacy-route gating still open.
- **Type-checked CI and deployment pipeline live**: GitHub Actions runs `npx tsc --noEmit` and deploys via `cloudflare/wrangler-action@v3`, with Workers logs and traces enabled at a `1` sample rate.
- **Unmeasured latency and token spend**: This repo has no timing tests or token logs yet.
- **Unmeasured user outcomes**: This repo tracks no usage data or win rates. We do not yet know how scores changed review speed or hiring results.

This setup runs schema-bound rubric scoring inside one Cloudflare Worker without drifting prose. Several practical gaps remain open. We still need to bind `USAGE_KV` and move `VIP_PASSCODE` into Worker secrets. The legacy starter routes also need credit checks via `getCreditStatus`. Next steps include automated tests plus live latency and token logs.

## Visual Assets

### System Architecture

```mermaid
flowchart LR
    Client["Browser or API Client"] --> Worker["Cloudflare Worker (src/index.ts)"]
    Worker --> UI["Embedded UI: GET / and /dashboard (src/ui.ts)"]
    Worker --> Gate["Credit and Tier Gate (getCreditStatus)"]
    Gate -.-> Store["USAGE_KV or memoryUsageMap Fallback"]
    Gate --> CvJd["POST /cv-jd"]
    Gate --> Upwork["POST /upwork-proposal"]
    Gate --> Attack["POST /30-day-attack"]
    Attack --> Engine["Deterministic Metrics (src/attack-engine.ts)"]
    CvJd --> AI["Workers AI Binding (typesafe/jev)"]
    Upwork --> AI
    Engine --> AI
    Worker -->|"Legacy bypass: /classify, /risk, /evaluate"| AI
    AI --> Response["Typed JSON Response (JevResponse)"]
```

*System architecture of `jev-evaluator-worker` as implemented in `src/index.ts`, showing direct UI serving from `src/ui.ts`, credit-gated domain routes (with `src/attack-engine.ts` ahead of `/30-day-attack`), the legacy route bypass, and the Workers AI binding to `typesafe/jev`.*

## Live Demonstration

[Ideas-to-Life JEV AI Evaluator Showcase](https://jev.ideas-to-life.ai/)

---

*© 2026 Alexandre Franco. Ideas-to-Life. All rights reserved.*

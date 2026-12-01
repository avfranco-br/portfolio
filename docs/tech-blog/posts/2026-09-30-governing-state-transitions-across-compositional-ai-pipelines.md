---
title: "Governing State Transitions Across Compositional AI Pipelines"
description: "Why local step completion in multi-stage AI workflows masks silent boundary failures, and how deterministic contracts for target scope, 1-to-1 provenance, flow-scoped publication, and dual manifest-plus-disk verification keep state transitions trustworthy."
pubDate: 2026-09-30
tags:
  - "ai-agents"
  - "software-architecture"
  - "governance"
  - "continuous-architecture"
author: "Alexandre Franco"
slug: "governing-state-transitions-across-compositional-ai-pipelines"
target: tech-blog
status: approved
content_type: technical-problem-solution
claim_calibration:
  status: pass
  claims_reviewed: 5
  direct_claims: 3
  derived_claims: 1
  observed_outcomes: 1
  unsupported_claims_removed_or_reframed: 1
---

# Governing State Transitions Across Compositional AI Pipelines

> [!NOTE]
> **Classification Level**: `PUBLIC - THOUGHT LEADERSHIP` — Alexandre Franco Enterprise Architecture Portfolio.

As engineering teams move beyond single-prompt agent demos, they increasingly chain isolated AI flows into multi-stage governance and extraction pipelines. In these composed workflows, a green CLI log or a passing mocked unit test often hides silent boundary failures. Compositional AI pipelines fail at integration seams when local step completion is treated as end-to-end state progression; governing multi-stage workflows requires pairing semantic LLM steps with deterministic boundary contracts that enforce explicit target scope, flow-scoped publication preconditions, and dual manifest-plus-disk persistence checks.

<!-- more -->

## The Challenge

When an agentic workflow spans repository analysis, structured extraction, remote review synchronisation, and downstream artefact generation, individual stages rarely crash outright. Instead, each step returns exit code `0` and emits reassuring log messages while leaving the broader system in an inconsistent state. During forensic debugging across the Continuous Architecture System (CAS) and the Antigravity (AGY) conversation triage pipeline, four recurring boundary failures surfaced:

- **Cross-target context contamination**: Reliance on ambient `Path.cwd()` defaults allowed flows to treat the CAS host repository as the target project root or run silently against empty directories.
- **Silent record drops in LLM batches**: Probabilistic triage batches dropped `conversation_id` entries, introduced duplicate identifiers, or returned out-of-bounds confidence values despite strict prompt instructions.
- **Unscoped publication regressions**: Running `cas run --publish-external` on flows that produced no Reference Architectures triggered a directory scan that republished and regressed 28 previously approved Reference Architectures back to `in_review`.
- **Unmaterialised downstream artefacts**: Multi-stage approval chaining trusted a boolean flag (`downstream_chained: true`) in the sync manifest even when an interrupted run or test mock left the physical Architecture Decision Record (ADR) or pattern file missing on disk.

The underlying issue was not simply that an LLM hallucinated. Rather, the pipeline architecture allowed ambiguous or unverified state to cross integration seams between steps.

## Architectural Approach

Addressing integration seam failures requires separating probabilistic semantic work from deterministic operational governance. LLMs are well suited for interpreting unstructured engineering notes and drafting architectural artefacts. However, scope resolution, identifier parity, state transitions, and persistence verification belong in deterministic code contracts.

```mermaid
flowchart LR
    A["CLI Entrypoint"] --> B{"Boundary 1: Target Scope\n(TargetProjectContext + Repo Check)"}
    B --> C["LLM Stage 1:\nTriage & Extraction"]
    C --> D{"Boundary 2: 1-to-1 Parity\n(Batch ID & Conversation IDs)"}
    D --> E["LLM Stage 2:\nArchitecture Synthesis"]
    E --> F{"Boundary 3: Flow-Scoped Sync\n(Active Context + File Exists)"}
    F --> G["Governance Approval"]
    G --> H{"Boundary 4: Dual Verification\n(Manifest Flag + Disk File)"}
    H --> I["Downstream ADR / Pattern"]
```

In this four-boundary governance model, no stage trusts the return code of the preceding step alone. Every transition across an execution, publication, or approval seam must pass an explicit deterministic check before downstream work proceeds.

## Implementation Details

We implemented four concrete boundary mechanisms in Python across the CAS runner (`ideas-to-life-cas`) and the AGY triage validator (`triage-output-from-agy`).

### 1. Explicit Target Scope Resolution

To stop flows from defaulting to the host working directory, `cas_runner/io.py` replaces ambient path assumptions with an explicit `TargetProjectContext` dataclass and a host-repository guard. Before `FlowRunner` initializes on diagnostic or discovery flows, `validate_target_repository()` verifies that the target contains source files or manifests, failing fast with exit code `1` on empty directories.

```python
@dataclass
class TargetProjectContext:
    project_id: str
    project_root: Path
    evidence_root: Path
    knowledge_base_path: Path
    config_path: Path | None = None

# Host-repo guard inside resolve_target_project_context():
is_cas_host_repo = (proj_dir / "pyproject.toml").exists() and (proj_dir / "src" / "cas_runner").exists()
if project and not target_dir and is_cas_host_repo:
    project_k_dir = k_base / "projects" / resolved_project
    if project_k_dir.exists() and resolved_project != "ideas-to-life-cas":
        proj_dir = project_k_dir
```

Propagating an explicit `TargetProjectContext` with a host-repository guard and pre-flight repository validation blocks flows from silently defaulting to `Path.cwd()` or executing against empty target directories.

### 2. Deterministic 1-to-1 Provenance Gates Around LLM Triage

In the AGY triage pipeline, prompt rules alone did not stop batch outputs from dropping or duplicating records. We wrapped the LLM triage and extraction steps inside deterministic validators (`validate_triage_results.py` and `extractor.py`) that cross-check every output batch against the uncompacted source export.

```python
got = [r.get("conversation_id") for r in result.get("results", [])]
if result.get("batch_id") != data.get("batch_id"):
    errors.append(f"{out.name}: batch_id mismatch")
if len(got) != len(set(got)):
    errors.append(f"{out.name}: duplicate conversation IDs")
missing = set(expected) - set(got)
unknown = set(got) - set(expected)
```

Sandwiching LLM triage and extraction steps between deterministic ID-coverage validators and 1-to-1 source export checks catches silent record drops and schema drift at the stage boundary.

### 3. Flow-Scoped External Publication Preconditions

Originally, passing `--publish-external` caused the CLI to scan the project output directory and push every Reference Architecture file it found. When an unrelated flow ran with that flag, it overwrote remote statuses for existing files. Under the revised contract in `cas_runner/cli.py`, external publication inspects `runner.context.get("reference_architectures")` from the active run and verifies physical file existence before calling `GovernanceActionService`.

```python
runner.run(args.target)
if getattr(args, "publish_external", False):
    ref_archs = runner.context.get("reference_architectures") or []
    if not ref_archs:
        print(f"[CAS][INFO] Flow '{args.target}' did not produce any reference architectures; skipping publication.")
    else:
        for ra in ref_archs:
            pid = ra.get("pattern_id") if isinstance(ra, dict) else str(ra)
            fpath = (
                target_project_ctx.knowledge_base_path
                / "projects" / target_project_ctx.project_id
                / "reference-architectures" / f"reference-architecture-{pid}.md"
            )
            if not fpath.exists():
                continue
            service.publish_governance_artifact(artifact_path=fpath, artifact_type="reference_arch", ...)
```

Binding `--publish-external` to artefacts recorded in the active `FlowRunner.context` rather than scanning the output directory guards against unrelated flows republishing and regressing 28 previously approved Reference Architectures back to `in_review`.

### 4. Dual Manifest-Plus-Disk Verification for Multi-Stage Chaining

In CAS, approving a Reference Architecture chains into ADR generation, and approving an ADR chains into global pattern extraction. Previously, `cas governance approve` checked only the `downstream_chained` boolean in the sync manifest. Now, the CLI checks both the manifest record and the physical file on disk (`adr_file.exists()` and `pat_file.exists()`).

```python
manifest = load_archgov_sync_manifest(args.project)
record = manifest.get("records", {}).get(pattern_id, {})
adr_file = service.workspace_root / "projects" / args.project / "adrs" / f"adr-{pattern_id}.md"

if not (record.get("downstream_chained", False) and adr_file.exists()):
    service.trigger_downstream_adr_chaining(
        pattern_id, rationale=args.rationale, provider=provider
    )
```

Requiring both the manifest state flag and physical file existence on disk (`adr_file.exists()` / `pat_file.exists()`) before skipping downstream chaining catches partial transitions where metadata updated without materialising the file.

## Key Decisions & Trade-offs

- **Explicit `TargetProjectContext` over Implicit Working Directory (ADR-067 / Spec 069)**: Threading an immutable context object across CLI entrypoints, `FlowRunner`, and I/O providers adds boilerplate compared to reading `Path.cwd()`, but blocks cross-repository file contamination.
- **Flow-Scoped Publication over Directory Scanning (Spec 094)**: Coupling `--publish-external` to the in-memory `FlowRunner.context` stops unintended mass republication, with the trade-off that out-of-band manual edits require an explicit sync command rather than piggybacking on unrelated flow runs.
- **Dual Manifest-Plus-Disk Checks over Manifest-Only State (Spec 085)**: Checking physical file existence alongside JSON manifest state adds filesystem I/O during approval transitions, but allows the CLI to self-heal when a prior chained step was interrupted.
- **Strict Batch Parity over Best-Effort Extraction**: Rejecting an entire triage batch when a single `conversation_id` is missing or duplicated introduces retry overhead, yet stops silent data loss from compounding across downstream synthesis stages.

## Results & Lessons Learned

Our evaluation grounds outcomes in specific forensic failure scenarios and test-verified mechanisms (`test_target_validation.py`, `test_cli_publish_external.py`, and `test_extractor.py`) rather than longitudinal production telemetry:

- **Observed Outcome**: Flow-scoped publication preconditions stopped unrelated `--publish-external` runs from scanning the project directory and regressing 28 approved Reference Architectures back to `in_review`.
- **Observed Outcome**: Pre-flight repository validation replaced silent empty-directory execution in diagnostic and discovery flows with fail-fast exit code `1` termination before `FlowRunner` initialization.
- **Implementation Fact**: Dual manifest-plus-disk checks in `cas governance approve` enabled self-healing re-execution whenever a chained ADR or pattern file was absent on disk despite a `downstream_chained` manifest flag.
- **Derived Architectural Benefit**: Separating semantic LLM interpretation from deterministic boundary controls—across target resolution, publication scoping, and persistence verification—makes multi-stage AI workflows easier to inspect, recover, and trust.

The core lesson for engineering leaders is that approval and completion are not single labels. Local execution, disk persistence, remote synchronisation, and downstream chaining are distinct state transitions, and each transition requires an observable verification check.

## Conclusion

When compositional AI workflows fail in production, the culprit is rarely a single bad prompt; it is usually an unguarded seam where local step completion was mistaken for verified state progression. By wrapping probabilistic LLM stages in deterministic contracts for target scope, 1-to-1 provenance, flow-scoped publication, and dual manifest-plus-disk persistence, architects can keep multi-stage automation auditable and recoverable.

If you are building multi-step agentic workflows or architecture-as-code pipelines, examine the integration seams between your stages: where is your system still trusting a step return code or ambient directory state over a deterministic boundary check?

---

*© 2026 Alexandre Franco. Ideas-to-Life. All rights reserved.*

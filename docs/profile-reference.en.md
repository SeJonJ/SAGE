<!-- sage-doc-source: profile-reference.md sha256:8c98769b6340b7ef1209d4f212bd0d88bd5af1ef6a9804a25e970d06525625fc -->
# SAGE Profile Reference

[한국어](profile-reference.md) | [Documentation index](README.en.md)

## Shared policy and local capabilities

- `sage/project-profile.yaml`: team policy committed to the repository
- `sage/project-profile.local.yaml`: capabilities for the current machine, excluded from Git
- `sage/project-profile.json`: merged and normalized output created by generate

The local profile owns only machine-specific capabilities such as host, model, and vault paths. It
cannot override shared policy that could weaken gates, including risk, PDCA, and review policy.

Generate converges the compiled profile to mode `0600`. A `0644` file produced by an older release
becomes owner-only on the next generation. In CI or containers where hooks run under another UID,
run them under the same UID or arrange an explicit profile handoff; widening the file mode for
cross-user sharing is not part of the supported contract.

The local profile also owns the interface language.

```yaml
interface:
  language: en      # absent means ko; only ko | en are accepted
```

It never reaches the shared profile, the compiled `project-profile.json`, a manifest, or the profile
hash — a language preference behaves like a machine capability and stays local. For a single run,
put the global `--lang` before the subcommand (`sage --lang en validate`). Resolution order is
`--lang` → local profile → `ko`; hooks take no `--lang` and follow the local profile and the default
only.

An invalid value falls back to `ko` and `sage validate` reports it as a configuration failure,
but no gate verdict or exit code changes.

## Minimal workflow

Use `sage-init` for initial authoring and `sage-init-local` when joining an already configured
project.

```bash
# Select claude, codex, or both to match runtime.installed_hosts
sage generate --kind hook --write --target codex
sage validate --kind all
sage doctor --profile sage/project-profile.yaml
```

## Main sections

### Project and version

```yaml
sage:
  required_version: "1.3.5"

project:
  name: "weatherapp"
  prefix: "weatherapp"
```

`required_version` is the exact SAGE version that must interpret the project's assets. Doctor,
validate, and SessionStart report a mismatch with the installed, generated, or runtime version.

### Runtime and cross-model review

```yaml
runtime:
  active_host: auto
  installed_hosts: [claude, codex]

options:
  cross_model: true

cross_model:
  reviewer: { host: codex, model: gpt-5.6-terra }
  effort: xhigh
```

`active_host: auto` detects the host from the current execution environment. Phase 05 cross-model
review selects a runtime other than the actual active host. When cross review is effectively
enabled and the peer CLI is unavailable, the result is BLOCKED under both `required` and
`recommended` policies.

Resolving shared policy and local settings produces the effective `options.cross_model` value.

| `cross_model.policy` | Enablement |
|---|---|
| `required` | Always enabled; a local `cross_model.enabled: false` cannot relax it |
| `recommended` | Enabled by default; a local `cross_model.enabled: false` can opt out |
| `off` | Always disabled |
| Absent | Local `cross_model.enabled` takes precedence, otherwise shared `options.cross_model` |

Thus the template's `options.cross_model: false` still enables cross review when its policy is
`recommended` and no local opt-out exists. `team.core.reviewer.cross_model` is an inert field
accepted for compatibility with existing profiles; it does not configure review mode or fallback.
This block can be removed from existing profiles.

Top-level `cross_model.on_unavailable` governs peer unavailability and only allows `block`, so a
committed policy file never declares a standing relaxation. Under a policy other than `required`,
explicitly choose `sage cross-check --packet-file <packet> --on-peer-failure same-runtime` for an
invocation to attempt a same-runtime replacement for eligible peer failures. The command calls the
peer again first, then attempts at most one fallback per invocation.

Even a successful fallback is
recorded as degraded; policy `required` never allows it. `effort` is the reasoning effort passed to
the peer CLI and defaults to `high`. Eligible failure reasons and execution and measurement details
are in [Cross review](cross-review.en.md).

### Risk

```yaml
risk:
  l0_pass_globs: ["docs/**"]
  l1_path_globs: ["frontend/**"]
  l2_path_globs: ["backend/**"]
  l3_filename_globs: ["*payment*", "*auth*"]
  l2_content_keywords: ["transaction"]
  l3_content_keywords: ["PrivateKey", "chargeCard"]
  plan_glob: "plan_docs/**/*.md"
  l3_review_strategy: "claude_grep_first"
```

Effective risk is the highest tier identified by path, filename, content, or user declaration. A
governed cycle requires exactly one `Risk Level: L1`, `L2`, or `L3` declaration in the Phase 00
document with the same stem. If that declaration is lower than the current change, raise Phase 00
before continuing.

`l3_review_strategy` is **required for L3 to be reviewable at all** (`claude_grep_first` |
`codex_feature_signal` | a project-custom module name). When it is empty, independent L3 review
fails safely closed (BLOCK) — an L3 change that never gets past review is usually missing this
value, not a review-loop problem.

### Phase 00 Done Criteria

```yaml
pdca:
  base_plan:
    done_criteria_gate: advisory  # off | advisory | enforce
```

A missing key or `off` preserves existing behavior. `advisory` reports malformed completion
criteria, invalid revisions, stale affected phases, and stale Phase 05 approval without blocking.
`enforce` blocks those conditions at phase transitions, APPROVED, and Phase 06. Normal unresolved
`[ ]` items remain allowed during Phases 01-04.

A new Phase 00 starts with
`Done-Criteria-Revision: 1`; changing criterion text or scope records a new revision, reason, and
affected phases. `sage-init` and `sage-profile-modify` collect this shared policy; `sage-init-local`
does not modify it.

### Optional plan-context review

This optional feature is included in 1.3.9.

```yaml
pdca:
  plan_review:
    enabled: false
    levels: [L2, L3]
```

Shared policy, OFF when absent. `enabled` is boolean; `levels` is a nonempty unique
subset of L2/L3 (defaults to `[L2, L3]` when omitted). Unknown keys are errors and
local profiles cannot override it. After existing checks and before implementation
approval, standard/Fast planning skills invoke it once for the actual selected risk.
Phase05, approvals and gates remain unchanged. Timeout/input limits are
[`sage plan-review` options](cli-reference.en.md#preimplementation-plan-context-review),
not profile keys.

### Review loop (Phase 05)

```yaml
pdca:
  review_loop:
    enabled: false
    lenses: { L2: [correctness, security], L3: [correctness, security, concurrency] }
    refuters: 2
    refute_threshold: majority
    max_iterations: { L2: 1, L3: 3 }
    max_cycle_rounds: { L2: 3, L3: 5 }
    dry_rounds: 1
    budget_tokens: { L2: 150000, L3: 400000 }
    severity_block: ["P0", "P1"]
    converge_on: all
    termination_enforce: advisory
    report_gate_enforce: advisory
    early_completion:
      enabled: false
      minimum_completed_rounds: 1
```

Phase 05 proceeds through finding, refutation, triage, and rework. The review loop is off by default.

#### Round settings

| Setting | Behavior |
| --- | --- |
| `lenses` | Perspectives used to look for findings in each round. |
| `refuters` | Number of refuters per round. Each judges the full batch. A finding is dropped only if a strict majority refutes it. A tie keeps it active. |
| `max_iterations` | Round cap for a single review run. |
| `dry_rounds` | For close paths that support `DRY`, the required consecutive rounds with zero new findings. Policy 2 uses the approval reason returned by `next`. |
| `max_cycle_rounds` | Combined round cap across all runs in a cycle. Defaults to 5 for L3 and 3 for L2. When `sage review-loop next` returns `ASK CYCLE_CAP`, follow the [cycle cap options](troubleshooting.en.md#a-review-loop-does-not-open-or-a-round-is-refused-cycle-binding-and-cap). |

#### Convergence

- **`all` (default).** The loop converges when no findings remain.
- **`blocking` (experimental opt-in).** Approval with residuals requires zero open P0/P1 findings, zero open findings at other `severity_block` severities, and no Critical P2 awaiting a decision or repair verification. All configured lenses and refutations must be complete. Convergence with residual findings is approved as `CONVERGED_RESIDUAL` with assurance `REDUCED_BY_POLICY`.

Keep `blocking` opt-in until real L3 cycles establish whether it misses defects.
A run uses the values of `converge_on` and `critical_p2` from when it opened.
Set `critical_p2` to a list of lowercase category IDs to replace these defaults.

- `unauthenticated_crash`, `exposure_or_traversal`, `wrong_content_served`
- `deploy_breakage`, `security_setting_regression`, `silent_data_corruption`

#### When Critical P2 needs a decision

New `blocking` CLI runs use internal policy 2 without a separate public setting. The steps below apply when `severity_block` does not block all P2 findings.

1. Resolve P0/P1 and other blockers that require automatic rework first. Keep Critical P2 findings active for final user judgment. Never fix them automatically.
2. **Run a confirmation round.** Start one when a complete round clears every automatic rework blocker and active Critical P2 findings remain. Cover all configured lenses and settle unexplored areas and pending refutations.
   - Return to rework for any new automatic rework blocker.
   - Add newly discovered Critical P2 findings to the final list without restarting confirmation for that discovery alone.
   - Review active findings separately and carry all five origin fields forward. Deduplicate new discoveries.
3. Meet the Fast round minimum where applicable. At final `ASK CRITICAL_P2`, copy the displayed `--claim <claimprefix>@<finalroundhashprefix>` into `decide --finding` for each item. The displayed format is 12@12, and the round hash prefix must contain at least 12 characters. Partial decisions leave the remaining ASK open and hold approval and further rounds.
4. Independently verify any change authorized by `fix`. An `accept` decision applies only to the same origin, claim, and impact.

If the run reaches a cap before confirmation, report the unresolved items and unverified scope.
Close as `BLOCKED/BUDGET_ITER` if `next` returns `STOP BUDGET_ITER`. At `ASK CYCLE_CAP`,
use `BLOCKED/CYCLE_CAP` if the user decides to stop.

Fast minimums, budgets, and caps remain in force. Any extension permitted by the policy requires an explicit decision. Legacy runs without a policy version keep immediate ASK and plain claim prefixes. Existing audit runs retain their original policy.

#### Evidence of a verified repair

Only a carried Critical P2 repair in policy 2 uses `status: fixed` and `critical_review.resolution`.
It requires all three of the following.

- The user's exact fix authorization for the finding
- Evidence of the actual change
- Verified votes exceeding half of the larger of the configured refuter count and the number of distinct verifiers who voted

A fix selection or incidental-repair description without this evidence leaves the finding active
for user judgment. Ordinary findings and legacy runs follow their existing procedures. Audit-only
approval also rechecks the common verdict before close. See the
[repair input and validation contract](cli-reference.en.md#verify-a-carried-critical-p2-repair).

#### Phase 06 and early completion

`termination_enforce` and `report_gate_enforce` accept `off`, `advisory`, or `enforce`.
The `enforce` mode blocks writing Phase 06 when the check fails. These are the standard review rules.
Explicitly permitted L2/L3 work can use the shorter [Fast Cycle](#fast-cycle).

`early_completion` lets the user authorize closing a run before convergence. It is off by default
and when the block is absent.

- `minimum_completed_rounds` is at least 1. A project can raise it.
- The verdict remains `APPROVED`, with `Review-Assurance: REDUCED_BY_USER_AUTHORIZATION` recorded in Phase 05.
- Enabling the setting opens an early-approval path. Approval for a specific run still requires the user to supply the reason, approver, and confirmation token at close time.

### Fast Cycle

```yaml
pdca:
  fast_cycle:
    enabled: false
    reason_required: true
    minimum_rounds: { L2: 1, L3: 1 }
    minimum_lenses: { L2: 2, L3: 2 }
    lenses:
      L2: [correctness, error_handling, convention]
      L3: [correctness, security, data_integrity, concurrency]
    standard_transition:
      enabled: false
```

Fast Cycle is a separate compressed L2/L3 protocol, not a generic override. `enabled` is shared
policy and defaults to false. `reason_required` is fixed at true. Minimum rounds must be at least
one, minimum lenses at least two, and each candidate list must satisfy its floor. The operator
enters Fast level, lens count, and a one-line reason through `sage-cycle-fast`.

Actual Risk Level
remains in the composite Phase 00 and cannot be lowered by Fast level. `sage-init` and
`sage-profile-modify` collect this shared policy conversationally.

`standard_transition` is a separate opt-in that lets a Standard Cycle already in progress move to
the Fast contract through `sage fast-cycle convert`; it is off by default, and an absent block reads
as off. With it on, a run can reach the Fast review minimums without a composite plan, so the audit
record rather than a document becomes the only evidence of how that run entered Fast.

The conversion
writes no document, and a converted run waives only the pre-implementation phases the recorded phase
list can show. **Enabling the setting is not the confirmation for any individual conversion** —
`--confirm FAST-CONVERTED`, the reason, and the approver come from the user at conversion time.

### Components

```yaml
components:
  - id: backend
    paths: ["backend/**"]
    runtime_models: { claude: opus, codex: gpt-5.6-terra }
  - id: frontend
    paths: ["frontend/**"]
```

Components drive the implementer roster and ownership routing. `sage generate --kind roster` creates
an `implementer-<component>` spec for each component.

### Phase 04 checklist scanning

```yaml
checklist_scan_targets:
  - label: "03 implementation"
    glob: "plan_docs/03-implementation/**/*.md"
    is_impl: true
  - label: "backend plan"
    glob: "backend/plan_docs/*.md"
```

Each item requires a `label` and a project-relative `glob`; `is_impl` is an optional boolean.
Absolute, UNC/rooted, Windows drive-relative (`C:private/*.md`), `..` segment, and control-character
paths are rejected. Runtime also checks every match by realpath, so a symlink cannot read a document
outside the repository. If an older release silently ignored a malformed item, the new
`sage generate` preserves existing outputs and fails. Correct the profile and generate again.

### Team runtime

```yaml
team:
  core:
    leader:
      enabled: true
      runtime: { model: opus, effort: xhigh }
    reviewer:
      enabled: true
      runtime: { model: opus }
```

After a change, `sage install --force` redeploys model and effort fields into Claude CORE agent
frontmatter. Codex agent files do not interpret those fields as execution settings, so validate
warns when they have no effect.

### Governance documents

```yaml
governance_docs:
  - { doc: "docs/architecture.md", label: "System architecture" }
  - { doc: ".github/SECURITY.md", label: "Security policy" }
```

Each entry contains a project-relative path and a single-line label of at most 80 characters. Only
the path pointer is rendered into the managed block in `AGENT_GUIDE.md`; it does not create risk
triggers. Run `sage sync-overlays` after changing this section.

### Knowledge capture

```yaml
knowledge_capture:
  vault_path: "/path/to/obsidian/vault"
  provider: obsidian
  scan_before_dev: true
  update_after_dev: true
  fast_cycle_dashboard: false
  note_convention:
    folder: "wiki"
    required_structure: {}
```

Vault features are disabled when `vault_path` is empty. Write-back depth follows the Phase 00 risk
tier. L2 and L3 require a detailed note covering background, design decisions, changes,
verification, and recurrence prevention. With `fast_cycle_dashboard: true`, terminal Fast runs
update a project dashboard in the vault. The source of truth remains `.sage/fast_cycle.jsonl`;
dashboard failure does not roll back an audit event that was already recorded.

### Feedback

```yaml
feedback:
  enabled: false
  block_release: false
  record: false
  record_target: auto
```

When enabled, SAGE tracks `sage-feedback ::` markers in source files. `block_release` blocks a
release on unresolved blocking markers when CI invokes `sage feedback --release-gate`.

### Verification

```yaml
verification:
  commands:
    build: "npm run build"
    test: "npm test"
    lint: "npm run lint"
  acceptance:
    enabled: true
    require_for_risk: [L2, L3]
    statuses: [PASS, FAIL, "NOT TESTED", N/A]
    unresolved_statuses: [FAIL, "NOT TESTED"]
    report_gate_by_risk: { L2: advisory, L3: enforce }
    waiver: { enabled: true }
```

The project owns its verification commands. SAGE connects commands and evidence declared in the
profile and phase documents, but does not guess the project's build system.

`acceptance` records whether each requested behavior works. Even when the build and test suite pass, record evidence that each requested behavior works.

- **Phase 04 records.** The default is `enabled: true`. For each risk tier in `require_for_risk`, record one of `PASS`, `FAIL`, `NOT TESTED`, or `N/A` for every requirement. With acceptance enabled, L3 is required even if the list omits it.
- **Phase 06 gate.** `report_gate_by_risk` controls whether the report is blocked by an entry in `unresolved_statuses` (by default, `FAIL` or `NOT TESTED`). **The profile alone cannot lower L3 to `advisory`.**
- **Waivers.** An exception for a required `NOT TESTED` requires an explicit, user-confirmed `sage acceptance-waiver grant` for the exact cycle and requirement ID. A waiver never covers `FAIL`.

Projects using `waiver` can [grant a waiver](cli-reference.en.md#granting-an-acceptance-waiver) for a Korean `Cycle-Stem` and a required ID in a Fast composite as of 1.3.13.

### Other gate toggles

| Key | Default | Meaning |
|---|---|---|
| `pdca.cycle_binding_visibility` | `gated` | How far gate **pass** lines disclose the bound cycle stem. `gated` shows it only where a verdict line already exists (L2/L3 pass, WARN). `all` also emits a line on L1/L0 passes — turn it on to catch mis-binding by eye on long-lived branches, at the cost of one line per edit. The binding evidence itself is recorded in `.sage/override.jsonl` regardless of this setting |
| `pdca.retro.report_gate_enforce` | `off` | Stop hook confirms after the fact that `sage retro --check` ran. `enforce` can BLOCK at most once per session |
| `pdca.writeback.depth_review_gate` | `off` | Stop hook confirms an L2/L3 write-back note self-declared a host self-review (`Depth-Self-Review: performed`) |
| `conventions` | `[]` | Pointers to stack-specific convention docs: `[{ scope, stack, doc, file_globs }]` |
| `context_management.compaction` | `enabled: true` | What to preserve on session compaction (`architectural_decisions`, `open_bugs`, etc.) and the max snapshot size |
| `hooks.register` | `[claude]` | Which hosts register hooks. Cross-model projects use `[claude, codex]` |

`context_management.compaction.enabled` controls phase snapshot preservation. It does not require manual `/compact` or a `continue` message at Phase04→05. The host runtime controls compaction; recovery checks the active workflow, current documents and verified snapshot. Stale/corrupt data and existing ASK/BLOCKED conditions still stop progress.


## Runner outcomes and ownership

Runner PASS means that checks which ran succeeded, not that every requirement passed. Zero executions or a missing profile yield `NO_EVIDENCE`; a failed command remains FAIL. Existing exits remain 0 for success/skip, 1 for command failure, and 2 for an invalid level when a profile exists. Map missing required evidence to the affected ID's `NOT TESTED`, retaining raw observations in evidence/notes.

When `verification.project_local_script` declares `sage_harness/verify-changes.sh` or legacy `scripts/verify-changes.sh` and the target exists, even force installation preserves it. Use `/` in shared YAML. Windows also recognizes native spelling of these two supported paths; arbitrary paths are not normalized.

See the [recovery procedure](context-recovery.en.md) for recovery conditions, standalone planning confirmation and Windows shell limits.

## Termination policy and user stops (1.3.12)

Effective policy-2 `blocking` runs, excluding all-P2 blocking, use their open-time cfg/risk for verdicts and early-completion eligibility. Editing iteration/token caps or `early_completion` during a run cannot split `next` from `close`. `termination_enforce` and Done Criteria still consult current settings/evidence. Existing threshold semantics for legacy, `all` and all-P2 blocking remain.

`USER_STOPPED` is the nonapproval termination reason for `review-loop abort`, not a new setting or early-approval option. It requires the user reason and confirmation and supports zero-round, CONTINUE, ASK and STOP-pending states. It never resets or extends findings, cumulative rounds/tokens or cycle caps. Fast minimum rounds and explicit lenses bind to the open record. Follow the [commands and compatibility upgrade](cli-reference.en.md).

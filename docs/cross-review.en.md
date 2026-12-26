<!-- sage-doc-source: cross-review.md sha256:ac1b07992b048bfa99a7477a6989fa7a486d4699bdeadba840a557925af8ddc5 -->
# Phase 05 Review: Single Review and Cross Review

[한국어](cross-review.md) | [Documentation index](README.en.md)

Phase 05 shows the implementation to **a reviewer separated from its author**. SAGE does not ask the
working session to review itself; it starts the reviewer as a fresh headless process. Which reviewer
that is gives two modes.

| | Single review | Cross review (dual review) |
|---|---|---|
| Command | `sage review --packet-file F --host <active_host>` | `sage cross-check --packet-file F` |
| Reviewer | A **fresh session** of the runtime you are using (`claude -p` or `codex exec`) | **The opposite runtime** (claude host → `codex exec`, codex host → `claude -p`) |
| Enabled by | Effective `options.cross_model: false` | Effective `options.cross_model: true` |
| What it filters out | The writing session's context and self-confidence | All of that, plus **biases a single model shares with itself** |
| Recorded mode | `REVIEWER_ACTUAL: same_runtime` | `REVIEWER_ACTUAL: cross_model` |

These are effective values after shared policy and local settings are resolved. `required` always
enables cross review; `recommended` enables it by default but allows a local
`cross_model.enabled: false` opt-out; `off` always disables it. Without a policy, local
`cross_model.enabled` takes precedence, falling back to shared `options.cross_model` when absent.
The template's `options.cross_model: false` alone therefore does not disable cross review: its
policy is `recommended`.

Cross review is also called "dual review" because in the review loop (Loop A) **the host's per-lens
reviewers and the opposite-runtime peer look for defects in the same round**. Single review has only
the host side.

## Pinning the Claude model for cross review

To use Opus 5.6 when Codex implements and Claude reviews, set `cross_model.reviewer` in the
project's shared `sage/project-profile.yaml`.

```yaml
cross_model:
  reviewer:
    host: claude
    model: claude-opus-5-6
```

SAGE passes this model ID when Claude is the opposite-runtime reviewer. When Claude implements
and Codex reviews, Codex follows its own model selection rules. For a direct headless review,
use `claude -p --model claude-opus-5-6`. When model version matters, record both the requested
model ID and the model confirmed by the response metadata.

## One round

```mermaid
flowchart LR
  P[Write packet] --> F{FIND}
  F --> L[Host lens reviewers<br/>one per lens]
  F --> X[Peer reviewer<br/>sage cross-check]
  L --> R[REFUTE<br/>N refuters, one batch]
  X --> R
  R --> T[TRIAGE]
  T --> W[REWORK]
  W --> N[review-loop round / next]
```

- **FIND** — the host starts one reviewer per lens in `pdca.review_loop.lenses`. In cross review,
  `sage cross-check` starts the opposite-runtime peer once in the same round. In single review a
  fresh session of the same runtime (`sage review`) takes the peer's place.
- **REFUTE** — `refuters` reviewers judge **all** of the round's findings in one batch. A finding is
  dropped only when a strict majority refutes it; **a tie survives**. With `refuters: 2`, one refuter
  alone cannot drop a finding.
- **Peer-only P0/P1** — in cross review, a P0/P1 raised only by the peer is not dropped by host
  refuters alone. The refutation evidence goes into the next round's packet for the peer to re-judge;
  in the last round a human approves the drop.
- **Termination** — `sage review-loop next` recommends continue or stop deterministically from the
  recorded rounds and settings. A run that converges at the cycle cap can close with approval.
  At `max_cycle_rounds`, an unconverged run returns `ASK CYCLE_CAP` when no higher-priority outcome applies.
- **Blocking convergence (opt-in).** For new `converge_on: blocking` runs whose `severity_block` excludes P2, handle Critical P2 in this order.

  1. Clear P0/P1 and other automatic rework blockers first. Carry Critical P2 forward for final user decisions. Never fix it automatically.
  2. If a complete round clears those blockers and active Critical P2 findings remain, run one complete confirmation round. Return to rework for any new automatic rework blocker. Cover all configured lenses and settle unexplored areas and pending refutations.
  3. Meet the Fast round minimum where applicable. Present the unresolved list together at final `ASK CRITICAL_P2`. Record an individual `fix` or `accept` decision for each item.

  Carry active findings with their origins and evidence, and preserve the evidence for refutations and reclassifications to ordinary P2.
  The same budgets, caps, Fast minimums, and approval conditions apply. After Critical findings are resolved or accepted,
  record non-blocking residuals with `CONVERGED_RESIDUAL` and `REDUCED_BY_POLICY`.

  Existing runs follow the policy they opened with. `all` and a P2-wide `severity_block` keep their original meanings.
  Limit non-blocking fixes to local changes. Record untouched existing defects in the ledger.
- **Round record** — each round leaves a sidecar (`round --findings-file`) with the verbatim
  findings, sources, refutation reasons and dispositions, and the packet's "Decisions and
  residuals" section is generated from the ledger by `sage review-loop ledger render`, never retyped.

## How the reviewer process starts

Both commands start the reviewer in **an empty working directory outside the repository** and let it
read the repository by absolute path. Project instructions that are injected from the working
directory (`CLAUDE.md`, `AGENTS.md`) and SAGE hooks therefore never reach the reviewer. The reviewer
receives only the packet and the **reviewer contract** SAGE prepends to it.

The reviewer contract is the same for every project.

- **Exploration budget** — draft a verdict from the packet first, then read only what a specific
  claim needs. At most 12 lookups; when the limit is reached, list what was not checked under
  `UNEXPLORED` and conclude. No re-reading rule documents, no running tests or builds, no sub-agents,
  no git history.
- **Output contract** — emit each finding as soon as it is confirmed, as its own `FINDING:` message.
  The final message carries the proposition verdicts, the full finding list, coverage, and the
  verdict line.

The controls applied at the process boundary differ by runtime. The two CLIs' enforcement options
point in opposite directions, so the goal is **the same limit**, not the same flags.

| | claude reviewer | codex reviewer |
|---|---|---|
| Shell and tests | `--restricted` removes the Bash family of tools entirely | The shell is its only tool and cannot be removed → test and build commands are classified afterwards and warned about |
| Sub-agents | Removed with `--disallowedTools Agent Task` | Cannot be disabled by configuration → found through session records, warned about, and added to usage |
| Settings and MCP | `--setting-sources=`, `--strict-mcp-config` | `-c mcp_servers={}`; configuration keys validated with `--strict-config` |
| Instruction injection | Empty working directory + `--add-dir` | `-c project_doc_max_bytes=0` + empty working directory |
| Web search | No tool | `-c web_search="disabled"` |
| Review model | `cross_model.reviewer.model` or the CLI default | Same; the user's `config.toml` is kept so the model does not change |

The control flags are applied from the verified minimum versions (claude 2.1.275, codex 0.155.1). When
a CLI is confirmed to be older, the reviewer runs without controls and reports
`REVIEWER_CONTROLS: none`. When the review ends by time limit, failure, or interruption, processes the
reviewer started are terminated with it.

When the reviewer exits normally while a command it started in
the background is still running, macOS and Linux clean it up from the descendant list gathered during the
run; Windows has no such list, so the command can remain.

## The packet

The packet is what the reviewer judges from. It does not carry rule or plan documents verbatim; it
carries the items below. The full convention is the **Review packet** section of the installed
`docs/agent/review-protocol.md`.

- A summary of the review contract (verdict vocabulary, severity definitions)
- Phase 01 requirements and Phase 02 invariants rewritten as **true/false propositions**
- A **verification summary** of what Phase 03/04 already ran (so the reviewer does not rerun tests)
- The diff and the full body of every changed function
- A **context map** one hop out from the change (callers, callees, models and storage signatures as
  `file:line`)

Within a cycle, keep the packet body fixed and append each round's changes at the end. An unchanged
prefix keeps the reviewer's prompt cache warm.

## Output lines

Machine-readable `REVIEWER_*` lines follow the review body. Read the outcome **only from
`REVIEWER_STATUS`**; the other lines are detail.

| Line | Values |
|---|---|
| `REVIEWER_STATUS` | `COMPLETE` · `COMPLETE_DEGRADED` (fallback or control violation) · `PARTIAL` (cut off, findings kept) · `BLOCKED` |
| `REVIEWER_ACTUAL` | `cross_model` · `same_runtime` · `*_degraded`. Pass it to `review-loop close --reviewer-actual` |
| `REVIEWER_TOKENS` | Non-cached input `new_input`, cache reads `cached_input`, `output`, tool calls, wall clock. `measured=partial` when estimated for a cut-off run, `unknown` when not measured |
| `REVIEWER_CONTROLS` | `full` · `none` |
| `REVIEWER_AUDIT` | `ok` · `warn …` (a behavior that cannot be prevented was observed) · `violation …` (a behavior the controls should have prevented was observed → degraded) · `not_audited` |
| `REVIEWER_BLOCK_REASON` | Failure reason (table below) |

When `REVIEWER_ACTUAL` differs from the mode requested when the loop opened, the CI authority check
flags it as degraded. A fallback or a control violation therefore cannot pass as a cross review.

## When the reviewer fails

| `REVIEWER_BLOCK_REASON` | Meaning | Fallback allowed |
|---|---|---|
| `timeout` | Time limit exceeded; findings emitted so far are kept as `PARTIAL` | yes |
| `usage_limit` | The reviewer runtime's usage limit is exhausted | yes |
| `exit_nonzero` | Abnormal exit during the review | yes |
| `startup_failed` | Exited without emitting any event (authentication, configuration, …) | yes |
| `flags_rejected` | The CLI rejected SAGE's control flags (check the version) | no |
| `parse_failed` | The reviewer answered but the result could not be read (investigate) | no |
| `cli_missing` | The reviewer CLI is not installed | no |

The default is an incomplete review: **BLOCKED**, or **PARTIAL** when findings were preserved.
To attempt a same-runtime replacement for this invocation, a human explicitly chooses the option:

```bash
sage cross-check --packet-file <packet> --on-peer-failure same-runtime
```

- A rerun calls the peer again first. It does not resume just the fallback stage of a previous failure.
- Only the allowed reasons above permit **at most one fallback per command invocation**. There is no
  per-round retry counter. Its timeout is `max(1, timeout // 2)` seconds. No fallback runs under
  `cross_model.policy: required`.
- A **successful** fallback records `REVIEWER_ACTUAL: same_runtime` and
  `REVIEWER_STATUS: COMPLETE_DEGRADED`; it does not count as a cross review. If controls were also
  violated, the actual mode is `same_runtime_degraded`. A failed fallback is PARTIAL if the
  fallback preserved partial findings, otherwise BLOCKED; neither counts as a completed review.
  Any peer partial findings were printed separately before the fallback ran.
- A same-runtime review selected intentionally by policy is not a fallback and is not degraded
  merely because it uses the same runtime.
- The fallback is not a profile key because a committed policy file should not declare a standing
  relaxation. The CLI emits execution evidence such as the fallback source and reason; it does not
  validate a separate human-approval record.

## Usage and budget

Pass the reviewer's measured usage verbatim when recording a round.

```bash
sage review-loop round --run-id $RUN_ID --iteration 2 \
  --found 3 --survived 3 --accepted 3 --tokens 260000 \
  --peer-tokens "new_input=83327 cached_input=586240 output=7744 tool_calls=9 wall_s=158"
```

- `--tokens` is the host's own cumulative estimate; `--peer-tokens` is the reviewer's measurement.
- The budget total is **the host's cumulative tokens plus each round's reviewer non-cached input and
  output**. Cache reads are recorded but not added, because how a provider counts them against its
  limits is unknown (they can be recalculated later).
- A round without a measurement (`unknown`) is not counted as zero; `next` and `close` warn about it.

## Measurements

Four metrics describe review cost: **non-cached input**, **reported input total** (including cache
reads), **wall clock**, and **tool calls**. Most reported input is the same context re-sent every
turn as cache reads, so a single total distorts the picture.

### ChatForYou — a cycle without reviewer controls

Codex reviewer measurements from an L3 bug-fix cycle that ran `pdca.review_loop` (4 lenses,
2 refuters, up to 3 rounds, a 600K-token budget) with cross review. Values are the sum of per-call
usage in the codex session records.

| Round | Cross review | Turns | Reported input | Of which cached | Non-cached input |
|---|---|---:|---:|---:|---:|
| 1 | Not run (usage limit) | — | — | — | — |
| 2 | Completed · found one P1 and one P2 | 30 | 4,021,233 | 3,833,344 (95.3%) | 187,889 |
| 3 | Exceeded the 540 s limit (main + sub-reviewer) | 28 + 21 | 6,546,491 | 6,199,168 (94.7%) | 347,323 |

- Round 2 took 8 min 32 s of wall clock and 29 tool calls.
- The non-cached input total (187,889) was about the size of the last turn's context: 95% of the
  4M reported input was the same content carried 30 times. Cost is roughly **turns × average
  context**, so it accelerates as turns grow.
- Classifying round 2's tool output: re-reading rule and meta documents (32%), re-reading plan
  documents (13%) and re-running tests (1%) contributed no defects. Both defects came from **looking up
  source outside the diff (53%)**. The design therefore does not forbid exploration; it cuts
  exploration unrelated to defects.

### SAGE 1.2.0 development — reviewing this feature with controlled reviewers

Measurements from reviewing this feature's own change (a 1,000–1,500-line diff, 90–140 KB packets)
with controlled reviewers. Values are `REVIEWER_TOKENS`.

| Review | Reviewer | Reported input | Non-cached input | Output | Tool calls | Wall clock |
|---|---|---:|---:|---:|---:|---:|
| Single #1 | claude (fresh session) | 106,239 | 49,298 | 7,734 | 2 | 88 s |
| Single #2 | claude (fresh session) | 170,299 | 51,076 | 7,599 | 3 | 88 s |
| Single #3 | claude (fresh session) | 254,148 | 61,464 | 12,059 | 7 | 132 s |
| Cross #1 | codex | 743,223 | 86,327 | 8,008 | 10 | 169 s |
| Cross #2 | codex | 669,567 | 83,327 | 7,744 | 9 | 158 s |
| Cross #3 | codex | 656,871 | 85,735 | 9,821 | 8 | 198 s |
| Cross #4 | codex | 512,117 | 78,709 | 7,090 | 7 | 151 s |

- No review spawned a sub-agent or ran tests (`REVIEWER_AUDIT: ok`).
- End-to-end runs with a small packet (one function with one defect) took about 28K tokens and 8 s
  for claude, and about 34K tokens and 14 s for codex.
- The two sets of measurements **use different code and packets and are not a like-for-like
  comparison**. The before/after comparison on the same code is a separate measurement that re-reviews
  the ChatForYou code as it was before round 2. Its acceptance criteria: find both defects round 2
  found, with at most 12 tool calls, 80K non-cached input, 1.2M reported input, and 5 minutes of wall
  clock. Meeting the cost targets while missing a defect counts as a failure.

## Verification summaries and revalidation

Include each command, exit code, short observed output, executed/skipped scope, acceptance IDs, missing evidence and original result references. `NO_EVIDENCE`/exit 0 alone is neither command failure, an automatic rework retry reason, nor required-check PASS. Keep IDs missing required execution evidence as existing `NOT TESTED` and assess sufficiently evidenced IDs independently. Existing retries for actual command/validation failures and approval/waiver policy remain in force.

## Separate preimplementation aid (1.3.9)

sage plan-review optionally reviews explicit plans and sources in a fresh process of the same host before implementation. It defaults OFF and uses neither cross_model policy nor Phase05 reviewer overlays. It does not retry uncontrolled when required controls are unavailable. COMPLETE is process completion, not human plan approval or a Phase05 result.

See [CLI usage](cli-reference.en.md#preimplementation-plan-context-review) and [development evidence](plan_docs/06/egm-plan-review.md).

## Stopping reviews and recovering existing runs

When the user explicitly requests a stop, use:

```sh
sage review-loop abort --run-id <id> --reason 'the user supplied reason' --confirmed-by '<confirmer>' --confirm USER_STOPPED
```

`BLOCKED/USER_STOPPED` is not approval. It permits a zero-round, CONTINUE, ASK or pending STOP run, but refuses a damaged audit or an already closed run. It preserves rounds, tokens, unresolved Critical origins and cycle usage. The confirmer is a local self-assertion, not authenticated identity. Agents must not invent user intent or a confirmer.

[Critical P2 policy 2](profile-reference.en.md#when-critical-p2-needs-a-decision) uses the configuration captured at run open for both `next` and `close`. At the iteration limit, a run with valid evidence of incomplete lens coverage or unexplored areas can close as `BLOCKED/BUDGET_ITER`. Approval and cap extensions still require their own conditions.

For a Fast run:

1. Open the review with explicit `--lenses` matching the active Fast run.
2. If the user stops Fast and same-cycle reviews are open, explicitly stop each review first. For normal completion, close each review through its own outcome before closing Fast.
3. Run the Fast abort or close command after the reviews have ended. Fast refuses the operation while any of those reviews remain open.

Upgrade the package and project assets together: inspect `sage upgrade --check`, then use `sage upgrade --apply`. Both the CLI and public abort writer refuse old or partially installed active runtimes. USER_STOPPED histories are incompatible with older readers. Finish the affected stem with the new assets or restore those assets after rollback; never delete historical audit lines to satisfy an old reader.

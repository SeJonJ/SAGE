<!-- sage-doc-source: cli-reference.md sha256:75534818ebe88ad7463381d96fcb63bc6d609498f97fb09cc99b0c48faddd04b -->
# SAGE CLI Reference

[한국어](cli-reference.md) | [Documentation index](README.en.md) | Run `sage <command> --help` for
the exact options available in your environment

## Preimplementation plan-context review

This section describes the optional feature included in 1.3.9.

`sage plan-review` is an optional fresh-context planning aid inspired by EGM. It does
not install EGM or replace Phase05. Enable shared `pdca.plan_review.enabled: true`
and include the actual L2/L3 risk in `levels`; it is OFF by default.

```bash
sage plan-review --root . --host codex --stem webhooks \
  --plan plan_docs/00-base_plan/webhooks.md \
  --plan plan_docs/01-plan/webhooks.md \
  --plan plan_docs/02-design/webhooks.md --source docs/requirements.md --json
```

Specify the current host with `--host claude|codex`. Supply standard00/01/02 matching
the profile's phase globs, or one populated Fast composite00 (before Fast open is
allowed). The CLI checks stem, document language and actual Phase00 risk. It reads
only explicit regular UTF-8 files (BOM accepted). Select sources authorized for
transmission; omit `--source` if unavailable and source agreement stays unverified.

There is no URL/link discovery or automatic conversation inclusion. Plans must stay
inside the repository; explicitly selected sources may be external files.

Defaults are one fresh controlled process of the same host, 300 seconds, and 1MiB
of UTF-8 input including the final prompt. `--timeout` accepts 30..1800 seconds and
`--max-input-bytes` 4096..4194304. Oversize input is rejected, never truncated. Time
and bytes are not hard token/billing caps. No automatic retry, model fallback or
plan edits occur. The host CLI's default model is used; unavailable observed-model
or usage data is null.

The CLI saves raw results directly to a new JSON file under `.sage/plan-reviews/`
and returns its path. `--output` selects a new `.json` there; overwriting is refused.
Storage failure exits3 and retains the raw response on stdout. Results include input
paths/hashes/bytes, final/partial text, usage, controls/audit and input changes during
execution. They can contain private inputs/outputs; review before sharing publicly.

| Status | Exit | Meaning |
| --- | --- | --- |
| COMPLETE | 0 | Execution finished; not approval, a clean design or Phase05 completion |
| SKIPPED | 0 | Disabled/risk excluded; no model call |
| INVALID_INPUT | 2 | Invalid profile, plan, host, source, limit or storage path |
| UNSUPPORTED | 3 | Required controls unavailable; no uncontrolled fallback |
| PARTIAL / FAILED | 3 | Partial findings or failure; preserve results before retrying |
| STALE | 3 | Input changed/disappeared during execution; result covers the old hashes |

Read FINDINGS/REVIEWED/UNVERIFIED even with no findings. Humans apply, defer or rebut
issues and record reasons plus the result path in existing02 or Fast Phase02. Do
not reuse old results as review completion for edited plans. This adds no gate and
waives no implementation approval or Phase04/05/06. Installed
`docs/agent/plan-review-protocol.md` supplies the standard/Fast skill handoff.

## Personal overlays

Shared `sage/asset_overrides/{agents,skills}/<id>.md` files are project originals. Workers retain
shared render composition; the seven root skills deliver shared/personal guidance through context catalogs. Put developer habits and tool-environment guidance in Git-ignored
`sage/asset_overrides.local/{agents,skills}/<id>.md`. Personal guidance belongs to one checkout;
there is no HOME-wide personal layer.

```bash
sage overlay-local --kind agent --id reviewer --root <project-root>
sage overlay-local --kind skill --id sage-review --root <project-root>
```

This read-only command returns JSON with `kind`, `id`, relative `path`, `sha256`, and `content`.
A missing or whitespace-only selected file returns `null`, exit 0. SHA-256 covers the exact
LF-normalized UTF-8 content returned. JSON `kind` uses the internal plural `agents` or `skills`. Automatic discovery stops at Git boundaries; an explicit
`--root` never climbs into another project.

The four workers and seven root skills are eligible under the executable policy, using the same relaxation, reserved-token, and path checks. Blocked/unknown assets,
noncanonical filenames, symlinks, and unreadable files elsewhere in the known personal inventory
also fail. Errors return nonzero and body-free stderr. Fix inputs or upgrade an older CLI;
never bypass errors by reading raw personal files.

Personal bodies never enter shared/global CORE renders or manifests. The root-skill collector validates the entire shared/personal inventory together.
Worker shared physical composition never embeds personal bodies. When personal reviewer guidance exists, headless review
appends same-target shared additions then personal additions once each to the packet. The host's
personal `sage-review` skill is not reviewer persona text. `SAGE_LOCAL_OVERLAY_REF` emits a
body-free observation reference.

The seven root skills do not require `overlay-local` as their normal body delivery path. The
command above remains useful for manual diagnostics and existing worker role packets. See the
[context contract](ARCHITECTURE.en.md#target-specific-overlay-context-delivery) for target scope,
standard/Fast order, external repair, and host budgets. Common source/catalog ceilings are UTF-8
10,000/49,152 bytes.

Claude catalogs also fit 7,500 UTF-16 code units including wrapper/escaping,
and the final merged `additionalContext` fits 10,000 units. Emoji may occupy two units; these are
not token counts. Codex retains `additionalContextLimit=60000`. Input within the common ceiling
can exceed Claude's budget; `sage doctor` separates input validity from each host's support budget.

Verified owned legacy shared spans for the seven skills are removed while originals remain; worker shared spans remain.

Apply commands (`install`, `sync-overlays`, `upgrade`, `generate`) validate shared/personal inputs
and destination-host budgets before mutation. `--force` does not bypass input or size checks. When
both hosts are installed, hook regeneration and validation cover both independently of the Codex
CORE skill scope (global, project-local or disabled).

Heuristic lint from `validate` is WARN and
becomes a failure under `--strict`; source/delivery budgets and independent integrity checks remain
separate. A lint warning does not override an apply command's rejection.

Retro/authoring confirms `scope: personal|project` per proposal, defaulting to personal. Legacy
proposals without scope show the personal default candidate without moving applied files.
Invalid scope fails; unapproved proposals produce no candidates. Hook/profile routes are unchanged.
Phase 05 records only target, relative path, hash observed at the actual read/delivery, and delivery
route. Other scanned files are not active.

Never reconstruct past hashes by rescanning current
files. Confirmed absence is none; lost observations are UNRECORDED. Keep bodies, secrets, and user
absolute paths out of shared reports. Ordinary agent compliance and recording remain instruction
contracts; there is no cycle lock, full replay guarantee, or new approval gate.

Install/upgrade adds ignore rules and preserves personal originals. Uninstall preserves them too and retains the personal-path ignore rule outside its managed blocks.
Ignore does not untrack already committed files. Upgrade only advises manual moves when shared
overlays exist: no classification, migration, deletion, index mutation, or blocking for unmoved
content.

To move sections, a person removes personal guidance from shared originals, writes the
personal file, syncs shared renders, and validates personal guidance separately. There is no notice
acknowledgment state, so later upgrades can repeat the notice.

## Installation and generation

| Command | Purpose |
|---|---|
| `sage install --host claude` | Install the Claude Code framework, CORE hooks, agents, and skills |
| `sage install --host codex --skill-scope project-local` | Install Codex assets and repository-local CORE skills |
| `sage install --host codex --skill-scope global` | Install Codex assets and user-global CORE skills |
| `sage generate --kind hook --write --target HOST` | Generate host registration, adapters, and manifest stamps from hook specs |
| `sage generate --kind mcp --write --target HOST` | Generate host configuration from MCP specs |
| `sage generate --kind {agent,skill} --write` | Reverse-extract and reconcile specs and claims from both host renders |
| `sage generate --kind {agent,skill} --id ID --from-drafts --write` | Place the drafts at `sage/asset_drafts/<kind>s/<id>/{claude,codex}-render.md` into both host render paths, then extract and register. Replacing existing renders needs `--replace` |
| `sage generate --kind roster` | Generate implementer specs from `profile.components` |
| `sage generate --kind roster --from-existing ID` | Promote an existing implementer's composed render to a new component identity |

Without `--write`, `generate` only previews changes. For hooks and MCPs, select the host with
`--target claude|codex|both`. Agents and skills always require both host renders because they use a
render-first flow, so `--target` cannot narrow their scope.

For a new project hook, first author only `docs/sage_harness/hooks/<id>.md` and
`sage_harness/hooks/<id>_core.py`, then register it with:

```bash
sage generate --kind hook --id <id> --write --target both
```

The first registration validates both host bindings and `CONTRACT_VERSION`, then writes the
manifest, canonical adapters, host settings, and shims in one transaction. A new ID cannot be
registered for only one host.

Every registered project hook requires a current `sage/project-profile.json`, even when its core
does not inspect the profile. Missing or divergent YAML/compiled profiles block edits with exit 2;
run `sage generate --kind hook --write --target both` after registration or profile changes.

For `decide(event, profile, snapshot)`, `event` provides `hook_id`, `hook_event_name`
(`PreToolUse`), `runtime`, `session_id`, and `changes`. `changes` is a possibly empty list of
`{path, op}` objects extracted from the host input. `op` is `write` on claude and
`add`/`update`/`move` on codex, where `move` carries only the `apply_patch` move destination — the
origin path is not a place where a document materializes, so it is excluded. Deletions are also excluded.

Globs returned by optional `plan_reads()` read only regular files inside the project root.
`snapshot` always has the shape `{glob_results, files}` whether or not `plan_reads()` is declared —
both are empty when it is not. `plan_reads()` must return exactly `{'globs': [...]}`; a missing
`globs` key is a contract failure. Directories matched by recursive globs are skipped; root escapes
including symlink ancestors, symlink leaf matches, and other non-regular paths are contract
failures.

### `sage upgrade --check` / `sage upgrade --apply`

Update the package first, inspect the plan with `--check`, then apply it with `--apply`.
Valid legacy project hooks and review strategies stay in place while managed assets and versions
update. `migration.mode: deferred` means only layout migration was postponed. Missing or invalid
code and path conflicts still block the entire update.

Add `--force` only after checking a plan that explicitly requests confirmation of version drift.
It does not move user extensions or bypass validation failures. Global Codex skill changes also
roll back on late failures in the reversible stages; paths with detected external edits or damaged
backups are not overwritten. See [upgrade recovery](troubleshooting.en.md) for the boundaries.

### `sage uninstall [--global|--all]`

Reverses what SAGE installed. **It never removes the package itself** — uninstall the CLI separately
with `pipx uninstall sage-harness`.

| Scope | Target |
|---|---|
| `sage uninstall [--dest PATH]` | SAGE assets in the current (or given) project |
| `sage uninstall --global` | Codex global SAGE CORE skills under `$CODEX_HOME/skills/` |
| `sage uninstall --all [--dest PATH]` | Both, as one transaction |

The order is the contract: print an immutable plan (baseline captured) → confirm or `--yes` →
ordered lock → compare the fingerprint → re-check the boundary → back up → execute → verify → commit
→ cleanup → unlock. `--check` stops after the first step and changes nothing — it does not even take
the lock. Cancelling ends at `CANCELLED(0)` without a single byte changed.

**The baseline is from the moment the plan was shown to you.** If you edit a target file while the
confirmation prompt is open, nothing is removed and the run stops with `BLOCKED(2)` — the state you
agreed to and the disk no longer agree. Directories are compared down to the files inside them.

If another SAGE command is working on the same location, the run is blocked. It takes the **same
lock** as `install` and `generate`, so one side can never place files while the other removes them.
The lock is released when the process exits, so there is no lock file for you to clean up.

A cleanup failure is **still a success.** The requested removal already finished; we only report the
temporary backup paths we could not clear.

**Actual removal is supported on POSIX and on Windows 11 desktop workstation, x64, 64-bit Python,
local NTFS.** The safety of this command comes from opening and holding the target's parent
directory before the first change — after that, whatever happens to the ancestor path names, the
work still lands in the original directory.

Where that binding cannot be established (network/UNC
paths, non-NTFS volumes, missing native primitives, **32-bit Python**, **a non-x64 architecture**)
the command refuses with `uninstall.unsafe_platform` **before the first change**. Running anyway
could create files outside the project, and for an irreversible command that risk cannot be replaced
by a warning in the docs.

32-bit Python is on that list because this command's native struct layout is computed for the Win64
ABI alone. In a 32-bit process the layout differs, and **an unverified ABI layout means the native
call's result cannot be trusted.** If real demand appears it becomes follow-up work.

**A native ARM64 Python process is refused.** The pointer width, the SKU, and the build all satisfy
their gates, so a width-only check would let it straight through. But x64 is the only architecture
this command has ever actually run on, and for an irreversible command "it will probably work" is
not a reason to run. If real demand appears it is verified in separate follow-up work.

**Running under x64 emulation on ARM64 Windows may go either way.** What the architecture reports
there depends on the Python version and the execution environment, so we do not state it as a fact.
That configuration may pass the x64 process-ABI gate, but **passing does not mean ARM64 hardware is
supported.** It is in neither the supported scope nor the acceptance-evidence scope.

**There are two kinds of out-of-scope, and they look different.** Folding them into one leaves what
you can fix and what you cannot on the same screen.

**(1) Outside the support policy** — this judgement looks only at the SKU and build. Capability
(volume, native primitives) is **not evaluated at this stage.**

| Environment | Diagnostic |
|---|---|
| Windows 10 desktop | `uninstall.windows_10_manual_only` (automatic removal is deferred) |
| Windows Server / domain controller | `uninstall.windows_sku_not_supported` |

If anything is left to remove, both `--check` and `--yes` stop at `BLOCKED` (2) **before a single
file changes** — you are not even asked to confirm, because automatic removal will never happen here
and a plain plan would read as something about to run. That screen shows all four lists (delete,
partial removal, preserve, blocked) uncollapsed, together with the order to clean them up by hand;
following it reaches the same result as an automatic run.

**(2) Capability limits** — network/UNC paths, non-NTFS volumes, 32-bit Python, ARM64, missing
native primitives. That is `uninstall.unsafe_platform`, and here **`--check` still shows the plan.**
These are conditions that can become true by switching volumes or choosing a different root, so
blocking the plan too would present something fixable as unfixable. The refusal applies to an actual
mutation request only.

`COMPLETE` (0) is reserved for a **completely clean state — nothing to remove and no preserved
residue**. Once you have cleaned up by hand and only preserved entries remain (a damaged host
settings file, say), the next run is `PARTIAL` (1) and re-reports those paths and reasons: exiting 0
while something remains would erase that fact from the screen.

When the command refuses or fails, it also tells you **what to clean up by hand**. The order is
partial removal → delete → preserve, and a partial-removal entry is never a whole-file delete. If
rollback also failed and the remaining state could not be determined, no path is reported as safe to
delete. Destructive shell commands are never generated.

**Ownership is never assumed.** Only SAGE-owned directories and assets the manifest recorded are
removed. `AGENTS.md`, `CLAUDE.md`, `CODEX.md`, and `AGENT_GUIDE.md` cannot be proven to have been
absent before install, so they are **always preserved** and reported with their paths and reasons. A
global copy that differs from the project render was edited, so it is left alone. There is no
`--force` and no ownership override.

Shared files lose only their SAGE parts: the `.gitignore` managed blocks and the SAGE hook
registrations in host JSON. If the markers are not a well-formed pair, or the JSON cannot be read,
the **whole file is preserved** — repairing damage on a guess makes user content disappear quietly.

A host settings file resolves to one of three registration states: **present**, **absent**, or
**unknown**. Broken syntax, non-UTF-8 bytes, and a read that is denied are *unknown*, never absent —
folding what could not be read into "not there" turns absence into a pass, and a pass leads to
deletion. Even an unknown file is reported as preserved when the manifest's `installed_hosts` proves
SAGE installed into that host.

**While an untouched host settings file remains, the install record (`docs/sage_harness`) is kept
with it.** Discarding the receipt first would leave the next run with no way to prove why that file
is there. Every run in that state is a `PARTIAL(1)` that changes nothing and repeats the same paths.

Only once the user repairs the file — so the SAGE registration can actually be removed — is the
install record deleted, as the last asset. Removing the CLI package while residue remains makes the
host invoke a missing executable, so that ordering is called out too.

Damage is reported as **coordinates**, not as one flattened sentence: the JSON pointer with expected
and actual types, the line and column of a syntax error, the byte offset of a UTF-8 error, and the
errno name of a failed read.

Configuration values, command strings, surrounding JSON, and raw OS
exception text are never included — that content belongs to the user and flows into logs and CI
output. A JSON key that is not identifier-shaped is redacted from the pointer: losing the coordinate
costs less than leaking the value.

The default (project) scope **neither reads nor writes** `$CODEX_HOME`. It therefore makes no claim
about what remains globally; it states that the global scope was not inspected and points at
`--all`.

| Status | exit | Meaning |
|---|---:|---|
| `COMPLETE` | 0 | Everything planned was removed, nothing needs manual review |
| `PARTIAL` | 1 | Safe deletions committed, preserved paths remain |
| `BLOCKED` | 2 | No safe plan could be made, or a rollback was attempted after failure |
| `CANCELLED` | 0 | The user cancelled before any mutation |

`PARTIAL(1)` is **not a failure**. Preserving the top-level shared documents is the ordinary outcome
and lands here. If automation needs to read that distinction, use `--json` — there is deliberately
no `--allow-partial` style flag that changes exit codes. Returning `0` would make "only part of it
was removed" indistinguishable from success, and that distinction is the point of this command.

Host settings are read as standard JSON only. A duplicate key within one object, or
`NaN`/`Infinity`, is treated as damage — reading leniently would mean the document we read differs
from the one the host reads, and for a removal command that difference becomes "what we said we
removed is not what we removed".

Hook handlers have **a different contract per kind**. The `type` is resolved first, then `command`
requires `command`, `http` requires `url`, `mcp_tool` requires `server` and `tool`, and `prompt` and
`agent` require `prompt`.

**Which kinds an event accepts also differs**, and we follow the host's published contract: some
events accept all five kinds, some accept everything except `prompt` and `agent`, and `SessionStart`
and `Setup` accept only `command` and `mcp_tool`. A handler an event does not accept makes the
document one we do not understand, so the file is preserved rather than rewritten even when a SAGE
registration is visible.

For a host whose contract table we carry (currently Claude), an event
missing from that table is likewise not assumed to allow everything — saying we do not know is
better than guessing. Codex does not share Claude's table; it is tracked as a separate contract and
is not restricted by kind until its own table is carried.

SAGE ownership comparison and removal
apply **only to `command` handlers**, so a normal `prompt`, `agent`, `http`, or `mcp_tool` hook
sitting alongside ours is not reported as damage and stays untouched. Another kind that happens to
carry a `command` property equal to ours is still not ours. An unknown kind, or a missing field
required by its kind, preserves the file rather than rewriting it.

Global assets come in two families (the CORE id name and the `<prefix>-<aid>` render), so a given
configuration can make both point at **the same path**. When that happens neither one wins: the
whole plan ends as `BLOCKED(2)` with `uninstall.action_conflict`. Two pieces of evidence reaching
different conclusions about one file means we do not know what that file is, and we do not pick an
irreversible deletion from a state of not knowing.

Strings the user wrote — a damaged manifest's keys, a host name — are never carried into diagnostics
verbatim. Identifier-shaped names pass through; anything else is redacted and its position is given
as an `index` instead.

A manifest asset key must be exactly `<kind>s/<id>`. That value is appended to the global skill path
as **a path fragment**, so a single key like `skills/../../../x` would make the plan point outside
the project.

`--json` consumes the same plan as the human-readable screen, so the two can never disagree, and it
is byte-identical in either locale. Executing with `--json` requires `--yes`: the confirmation
prompt and JSON are never mixed into one stream.

Path display goes through **one function** shared by the screen and `--json`. Project assets appear
relative to the repository root, global assets as `$CODEX_HOME/skills/...`, and control characters
or newlines inside file names are escaped — printed raw, one list line becomes two, and a name
someone else chose gets to forge a line in our output.

A path pointing outside the write root is
shown only as `<outside-project>` — that string was chosen by whatever tried to escape, not by us.
That rendering is `path`; the old `project_path` field, which appended a relative path to an
absolute one, is gone. Every entry also carries the reason code (`reason`), the structured damage
facts (`detail`), and the registration state (`registration_state`).

The install record (manifest) is first checked for **whether it can serve as ownership evidence**.
Required fields, types, `installed_hosts`, `assets` entries, `core_renders` receipts, and skill
receipts are validated **all the way down** by the **same contract** install uses, and a violation
ends the run with `BLOCKED(2)` before any confirmation. An empty receipt means "we do not know what
was placed", and deleting from a state of not knowing is deleting someone else's file.

Reading an
empty manifest as normal means "the install is proven and nothing was placed", which erases the
evidence first and then reports nothing left to do. A destination that is the filesystem root or one
of its direct children (`/usr`, `/opt`, `/Users`) is likewise `BLOCKED(2)` at planning time, with
zero write targets. Even when planning hits input it cannot read, the result is a `BLOCKED(2)` JSON
envelope rather than a traceback — for any input, the outcome is one of the four states.

`--global` + `--all`, `--check` + `--yes`, and `--global` + `--dest` are usage errors (`2`).

## Validation and diagnostics

| Command | Purpose |
|---|---|
| `sage validate` | Check hashes, staleness, regressions, and profile semantics for the default `hook` scope |
| `sage validate --kind all` | Check all hook, agent, skill, and MCP assets |
| `sage validate --check` | Run a fast consistency check without executing regression commands |
| `sage validate --schema` | Validate the manifest and profile against their JSON Schemas |
| `sage validate --strict` | Promote selected advisory checks, including bootstrap, schema, overlay, and profile drift, to failures |
| `sage status` | Read-only summary, in one to two seconds, of whether SAGE is usable in this project |
| `sage status --json` | The same result as machine-readable schema v1 JSON (locale-independent) |
| `sage explain --path PATH` | Explain a path's risk floor, matched rule, bound cycle, and missing phase documents |
| `sage audit show` | Read all six audit sources on one screen, read-only (the four shared ones by default) |
| `sage audit show --include-local` | Also read the local sources (`retro`, `feedback`) |
| `sage audit show --json` | Print the same result as machine-readable schema v1 JSON (locale-independent) |
| `sage doctor` | Diagnose Python, hook entrypoints, hosts, reviewers, profiles, and optional capabilities |
| `sage models --host HOST` | Show locally discoverable model candidates and their validation level |
| `sage asset-check --gate` | Return CI exit codes for whether an asset change can be auto-approved |

## Asset maintenance

| Command | Purpose |
|---|---|
| `sage absorb --kind K --id ID` | Convert a direct-edit diff into a candidate spec patch |
| `sage sync-overlays` | Reconcile CORE overlays and managed governance-routing blocks |
| `sage change "description"` | Show the appropriate generate or absorb path for an intended change |
| `sage feedback` | Find `sage-feedback ::` markers |
| `sage feedback --release-gate` | Block a release when blocking feedback remains unresolved |
| `sage override --reason R --ttl T` | Create a time-limited bypass for an eligible gate and record its audit trail |
| `sage acceptance-waiver {grant,list,revoke}` | Manage exact L3 acceptance waivers |
| `sage cycle set STEM` | Declare a cycle that already has Phase 00 (required on long-lived branches) |
| `sage cycle set STEM --create --risk L1\|L2\|L3 [--path DIR]` | Create one Phase 00 skeleton, then declare it (`DIR` is project-root-relative) |
| `sage cycle show` | Show the current declaration and where it was read (env or `.sage/cycle.json`) |
| `sage cycle clear` | Release the file declaration after completion; an env declaration needs `unset` |
| `sage fast-cycle open --stem S --level L2\|L3 --lens-count N --reason R` | Validate composite Phase 00 and open a Fast audit run |
| `sage fast-cycle convert --stem S --current-phase 00\|01\|02\|03\|04 --level L2\|L3 --lens-count N --reason R --confirmed-by W --confirm FAST-CONVERTED` | Convert a Standard Cycle already in progress to the Fast contract (writes no document) |
| `sage fast-cycle review --run-id F --loop-run-id L` | Bind a clean APPROVED Loop Audit with matching stem, rounds, and lens receipts |
| `sage fast-cycle close --run-id F` | Verify the latest plan hash and Phase 05/06 bindings, then close |
| `sage fast-cycle abort --run-id F --reason R` | Abort an active Fast run with an audited reason |
| `sage fast-cycle show [--run-id F] [--vault [PATH]]` | Show audit state and optionally render the Obsidian dashboard |

### Granting an acceptance waiver

Pass the exact `Cycle-Stem` from the phase document to `--cycle-stem`. Starting in 1.3.13, it also accepts Korean names. Quote a name that contains spaces. Standard and converted Fast cycles use the separate Phase 01 document. A Fast composite uses the `Phase 01` matrix inside Phase 00.

```sh
sage acceptance-waiver grant --cycle-stem "알림 확인" --acceptance-id A1 --reason "Production-only check" --scope "One callback check" --remaining-evidence "Production callback result" --confirm-user "Confirmer name"
sage acceptance-waiver list
```

An eligible L3 item stays `NOT TESTED` and appears as a residual warning in the report. If SAGE prompts for an upgrade in a managed project, update the package first and run `sage upgrade --check` and `sage upgrade --apply` in that project.

### Cycle declarations and Fast runs

The `sage-cycle` umbrella does not run `set` or `clear` directly. `sage-plan` declares the verified
stem, while `sage-team` reconciles it with `show` on resume and clears it after write-back, retro,
snapshots, and closing gates. `BLOCKED` and `FAIL` retain the declaration. Use `sage cycle show` to
inspect the effective source and the shadowed file; when the environment wins, release it with
`unset SAGE_CYCLE_STEM`.

`set B` switches only the pointer and does not modify cycle A's phase documents, evidence, or
audits; `set A` restores A's evaluation. `--create` creates only Phase 00, so write any required
Phases 01-03 before governed source edits. For an urgent, waivable phase gap, use a short TTL such
as `sage override --reason R --ttl 1h`. Phase 00 risk declaration and reconciliation blocks are
never waivable by override.

`convert` additionally requires `pdca.fast_cycle.standard_transition.enabled: true`. It is the path
for a cycle already past Phase 00 to adopt the Fast contract without authoring a composite plan. The
conversion **writes no document**: existing Phases 00–04 are not deleted, moved, merged, or
rewritten, and no conversion metadata is inserted into them.

The record of authority is the single
`fast_convert` entry in `.sage/fast_cycle.jsonl`, which lists the phases that existed at conversion
time. A converted run waives **only the pre-implementation phases that list can show** — convert at
Phase 00 and 01–03 are still required before source edits. Without all of
`--confirm FAST-CONVERTED`, `--reason`, and `--confirmed-by`, the command exits without writing
anything. A converted run carries no `Fast-Audit-Run` line in its document and binds by stem
instead.

`show` and the dashboard label every run with a single `entry=` value, because which contract opened
the run is what later verdicts turn on.

| `entry` | Meaning | Where it comes from |
|---|---|---|
| `FAST` | A fresh Fast run opened with `open` | One composite Phase 00 is the plan of record |
| `FAST-CONVERTED` | A run that came across with `convert` | The existing Phases 00–04 stay the record; the document carries no `Fast-Audit-Run` |
| `UNKNOWN` | The opener record cannot be read | Audit damage, hand editing, or an old record. Do not use it as evidence; diagnose with `sage validate` |

`UNKNOWN` does not mean "not Fast" — it means **undecidable**. Do not push that run's evidence
through a gate; check audit integrity first.

Fast commands are available only for L2/L3 when `pdca.fast_cycle.enabled: true`. Actual risk remains
separate from `--level`, which selects the Fast review contract. `open` validates the complete input
set before writing either the plan or audit. An active Fast run blocks `sage cycle clear` and stem
switching. Close normally with `fast-cycle close` before `cycle clear`; abandon with
`fast-cycle abort` before `cycle clear`.

Stop all live same-stem reviews explicitly with `review-loop abort` before Fast termination; Fast close/abort refuses while any remain.

## Reviews and loops

| Command | Purpose |
|---|---|
| `sage review` | Start a fresh same-runtime headless reviewer |
| `sage cross-check --packet-file FILE [--on-peer-failure block\|same-runtime]` | Start a cross-model reviewer in the opposite runtime. `same-runtime` attempts at most one same-runtime fallback per invocation for eligible peer failures under a non-required policy (degraded even on success). A rerun calls the peer again first. [Conditions](cross-review.en.md#when-the-reviewer-fails) |
| `sage review-loop open [--cycle-stem S --lenses CSV]` | Start a review loop. A run is always bound to a cycle — without `--cycle-stem` the declared cycle (`SAGE_CYCLE_STEM` > `.sage/cycle.json`) is used, and the open is refused when none resolves. Fast binds exact stem and lenses |
| `sage review-loop round --findings-file FILE [--tokens N --peer-tokens "<REVIEWER_TOKENS value>"]` | Record the round sidecar (`sage.review-round/1`: verbatim findings, sources, refutation reasons, dispositions). Counts and the severity receipt are derived from it; its sha256 and the working-tree delta since the previous round are recorded too |
| `sage review-loop round [... --lens-receipts CSV] [--survived-by-severity P0=N,P1=N,P2=N,P3=N] [--peer-tokens "<REVIEWER_TOKENS value>"]` | Record counts by hand without a sidecar (`sidecar: absent`): findings, rebuttals, fixes, Fast lens receipts, the per-severity residual receipt, and the reviewer's measured usage. The working-tree id and the delta since the previous round are recorded with or without a sidecar |
| `sage review-loop next` | Recommend `CONTINUE`, `STOP`, or `ASK`. See [cross review](cross-review.en.md) for when the command asks about unresolved Critical P2 findings or the cycle cap. |
| `sage review-loop decide --run-id ID --cycle continue --extend N --reason R --decided-by W` | Record the user's "continue" at the cycle cap in the audit and raise the cap by N rounds |
| `sage review-loop decide --run-id ID --finding F --claim H --fix\|--accept --reason R --decided-by W` | Record the developer's decision on one critical P2 (fix or accept as residual), bound to that round's finding text (claim hash). Policy 2 `--claim` copies the displayed `<claimprefix>@<finalroundhashprefix>` (12@12; round minimum 12); stale final snapshots are refused. Legacy retains plain prefixes (8+) |
| `sage review-loop ledger add\|show\|render [--cycle-stem S]` | Cycle carry-over ledger. `add` records out-of-scope decisions and known pre-existing defects; `render` prints the packet's "Decisions and residuals" section |
| `sage review-loop abort --run-id ID --reason R --confirmed-by W --confirm USER_STOPPED` | Explicit user stop: records nonapproval `BLOCKED/USER_STOPPED` while preserving findings, usage and caps. Stop live reviews before Fast termination |
| `sage review-loop close` | Close the loop with `--result APPROVED\|BLOCKED`. Stopping at the cycle cap is `--result BLOCKED --reason CYCLE_CAP` |
| `sage review-loop close --run-id ID --result APPROVED --reason USER_AUTHORIZED_EARLY --iterations N --authorization-reason R --confirmed-by W --confirm USER_AUTHORIZED_EARLY` | Close before convergence on an explicit user authorization (reduced-assurance markers required) |
| `sage review-loop close --run-id ID --result APPROVED --reason CONVERGED_RESIDUAL --iterations N` | Approve a `converge_on: blocking` run once no blocking finding is left and only non-blocking residuals survive. Reduced assurance `REDUCED_BY_POLICY` (markers required) |
| `sage retro --feature STEM` | Generate a completed-cycle retrospective note and distillation input |
| `sage retro --check NOTE` | Verify that a retrospective note is not an untouched template |

### Verify a carried Critical P2 repair

Use `status: fixed` for a carried Critical P2 repaired in a policy-2 `blocking` run.
Runs that block all P2 findings follow the existing procedure.

1. **Match the user's fix authorization.** Origin, claim, and impact must match the recorded `fix` decision. Keep an item without exact authorization active for final user judgment.
2. **Record the actual change.** Add nonempty evidence to `critical_review.resolution.change` and include a `verification` array. A fix selection or a claim of incidental repair alone leaves the item active.
3. **Check the verification votes.** Each vote needs a unique `refuter`, a `verdict` of `verified`, `unverified`, or `uncertain`, and a nonempty `reason`. The number of verified votes must be a strict majority of the larger of the configured refuter count and the received unique verifier count. The item must have `refute_pending: false`.

The `fixed` transition retains the resolution, votes, and original decision. Only repair verification votes count toward repair evidence. Do not reuse refutation votes. Generic counts retain a fixed finding as surviving until the v2
validator accepts the transition. Ordinary findings and legacy runs continue through their existing procedures.
Audit-only consumers recheck the common verdict on the audit prefix immediately before close.
An `APPROVED` label and valid hash chain alone do not clear blockers.

### Reviewer results and early completion

The reviewer's `REVIEWER_*` output lines, handling per failure reason, and how to record usage are
in [Cross review](cross-review.en.md).

Early completion requires `pdca.review_loop.early_completion.enabled: true` and is available while
`sage review-loop next` recommends `CONTINUE` or has stopped at a ceiling the user decides
(`STOP BUDGET_ITER`, `ASK CYCLE_CAP`).

Early completion records the user's explicit acceptance of remaining non-blocking risk. Any of the following still blocks it.

- **Missing required review** — zero complete rounds, fewer than `minimum_completed_rounds`, unresolved Done Criteria, or a missing revision rerun.
- **Blocking findings or limits** — unresolved findings at a `severity_block` severity, architecture escalation or `BLOCKED_ARCH`, or a token budget overrun (`BUDGET_TOK`).
- **Unresolved acceptance** — acceptance `FAIL`, or a required `NOT TESTED` without an active waiver.
- **Audit errors** — audit damage, a failed chain or sequence check, or a binding mismatch.

The close disclosure lists the residual findings from the last round's sidecar.

The verdict token stays `APPROVED` for compatibility, so the Phase 05 document records how it was
reached. What decides a block is **the value, not the presence** of a marker. Writing either
`Review-Assurance: REDUCED_BY_USER_AUTHORIZATION` or `Review-Close-Reason: USER_AUTHORIZED_EARLY`
counts as claiming reduced assurance.

Once claimed — or once the audit itself closed early — all
four markers (`Review-Assurance`, `Review-Close-Reason`, `Review-Rounds`, `Residual-Findings`) must
appear exactly once each outside fenced code blocks, with values matching the audit record. A
normally closed run that claims reduced assurance is blocked, and so is an early-closed run that
omits the markers — the server authority applies the same rule to that second case.

A single neutral
line such as `Review-Rounds: 3` is not blocked. The `(configured max: <max>)` part of
`Review-Rounds` is matched too — it is the denominator that says how much review was skipped, so
inflating or lowering it changes how the document reads. A project with no ceiling configured writes
`unbounded`, the same word the audit records. The `--survived-by-severity` total must equal
`--survived` exactly — that is what stops a `P0=0`-only receipt from hiding a blocking finding.

The residual approval of blocking convergence (`converge_on: blocking`), `CONVERGED_RESIDUAL`, uses
the same four markers with different values — `Review-Assurance: REDUCED_BY_POLICY` and
`Review-Close-Reason: CONVERGED_RESIDUAL`. The value tells who accepted the residuals (the user on the
spot versus the project policy). Writing either token alone is a claim, and a value that differs from
the audit's close reason is blocked.

The server authority records this run's assurance as
`REDUCED_BY_POLICY`. A residual close goes through the same audit-integrity, Done Criteria and
acceptance checks as an early completion, and recomputes the verdict inside the lock — it is refused
if a round or decision was added in between. On a `blocking` run with surviving findings, a
`CONVERGED` or `DRY` approval is refused whatever the termination mode, so an approval that carries
residuals never stays on record as a standard one.

What an early completion accepts is residual review findings, not unverified requirements. If the
selected Phase 04 still carries an acceptance `FAIL`, or a required `NOT TESTED` without an active
exact waiver, the early close is refused and nothing is appended. That judgment uses **the same
policy and the same parser** as the Phase 06 report gate, so a project that does not use
`verification.acceptance` gains no new gate here.

Build/test/lint results, though, live only in
Phase 03 prose where no gate can read them: an early close over a failing required check is a state
the engine cannot stop, so a person has to.

## Knowledge and context

| Command | Purpose |
|---|---|
| `sage knowledge scan` | Record pre-development Obsidian vault search results in `.sage/knowledge_scan.md` |
| `sage knowledge write-back --append-log` | Write completed knowledge to a vault note and `wiki/log.md` |
| `sage context snapshot --cycle-stem STEM --phase ID` | Save a packet binding the completed phase to profile, manifest, and document hashes |
| `sage context restore --snapshot PATH` | Verify a snapshot against current sources and generate a resume briefing |
| `sage context restore --active-cycle=STEM` | Select and verify a recovery packet for the active cycle after compaction |

## CI authority

| Command | Purpose |
|---|---|
| `sage authority inspect` | Inspect base/head changes and their highest risk |
| `sage authority attest` | Generate an attestation for exact PDCA evidence |
| `sage authority gate` | Bind the attestation to current changes and evaluate it in protected CI |

## Interface language

The global `--lang` goes **before the subcommand**. Put it anywhere else and the command fails —
`sage doctor --lang en` is not a supported form.

```text
sage [--lang {ko,en}] <command> [command options]
```

```bash
sage --lang en doctor        # applies to this invocation only
```

To avoid repeating it, set it in `sage/project-profile.local.yaml`, which Git ignores.

```yaml
interface:
  language: en      # absent means ko
```

Resolution order is `--lang` → local profile → `ko`. Hooks take no `--lang`, so they follow the
local profile and the default only. This setting never appears in the shared profile,
`project-profile.json`, a manifest, or the profile hash — a language preference is a property of the
person at the keyboard, not of the project's governance. **Language never changes a verdict**: for
the same input, `ko` and `en` produce the same status, exit code, and `message_key`; only the
human-readable sentence differs.

The language Phase 00–06 documents are *written* in is a **separate** decision, fixed once per cycle
with `Document-Language:`. Full rules live in
`templates/core/framework/docs/agent/language-policy.md`.

## Which command answers which question

Two commands never answer the same question. Each owns exactly one.

| Question | Command |
|---|---|
| Can I use SAGE right now? | `sage status` |
| Why does this path carry these requirements? | `sage explain --path ...` |
| What happened — who bypassed, waived, or reviewed what? | `sage audit show` |
| Are the installed tools, peer models, and optional capabilities ready? | `sage doctor` |
| Are all assets, schemas, and hashes correct? | `sage validate --kind all --check --schema` |
| Can I move safely to another SAGE version? | `sage upgrade --check` |

When `sage status` finds a problem it **links** to the detailed command above; it never produces
that command's result on its behalf. `status` and `explain` are read-only: they change no files and
no `.sage` audit records, and they never run a recovery command for you. The audit is read without
taking a lock, so these commands neither wait for nor block an in-flight Fast transition.

`status` covers seven areas — project, version, runtime API, profile, host, cycle, and the readiness
of the pre-implementation phases. When the cycle mode cannot be determined (a damaged audit, or one
that grew while being read) it reports `UNKNOWN` rather than downgrading to `STANDARD`: folding the
unknown into a normal value makes a damaged audit look like an ordinary cycle.

Neither command describes a `--root` that does not exist as if it were a healthy project. Both
refuse with exit `2`.

The status tokens are `READY`, `ATTENTION`, `BLOCKED`, and `ERROR`. `BLOCKED` means the project
state really is blocked; `ERROR` means SAGE could not do its own job. They are kept apart because
only the former gives you something to fix.

`sage explain --path` looks only at the path and the current repository state. The real write may be
stricter depending on new content, the session risk declaration, and other files changed at the same
time, so this command never guarantees that a write is allowed — which is why its result contains no
`ALLOW`.

### `sage audit show` — the difference in guarantees is not hidden

The six sources carry different integrity guarantees. The screen reports that difference on two
axes, `method` and `status`.

| Source | `method` | Meaning |
|---|---|---|
| `review`, `fast` | `strict_chain` | An append-ordered hash chain is verified |
| `acceptance` | `semantic` | Only cross-record semantic rules are checked; there is no tamper resistance |
| `retro` | `structural` | Structural parsing only |
| `override`, `feedback` | `none` | No validation at all |

A source without validation is never shown as `valid` by any path. `.sage/override.jsonl` is a
**tracking copy**; the enforcing record lives in the local state home. Divergence between the two is
not detected by this command, and that fact is shown every time you read it.

Older records without integrity fields are `legacy` and exit `0`. That means those records carry no
guarantee, not that they are damaged — treating it as failure would turn every repository with past
runs red.

The command is read-only and **neither creates nor acquires a lock.** It can therefore observe a
file mid-append, and that state is surfaced as `audit.source.concurrent_change` rather than hidden —
there is no path that reports a partial result as normal.

Absolute paths, `HOME`, and vault paths never appear in any output. Path fields and free-text fields
such as `reason` are both checked by value, replaced with `<redacted-path>`, and the replacement is
recorded as a diagnostic.

`--json` has exactly twelve top-level keys: `schema_version`, `ok`, `status`, `exit_code`,
`ordering`, `selection`, `sources`, `events`, `returned`, `omitted`, `truncated`, `diagnostics`.
`ok` is `exit_code == 0`, `returned` is the number of events actually included, `omitted` is how
many `--limit` left out, and `truncated` is the boolean `omitted > 0`. `truncated` does not double
as a count because `0` would then mean both "false" and "nothing omitted".

`diagnostics` is the single home for diagnostics, and which source a diagnostic belongs to is
carried by `evidence.source`. `sources` holds no copy — when the same fact lives in two places there
is nothing to decide which one is right once they diverge.

`--limit` defaults to 100 and its range is 1-10000. Values outside the range are rejected with exit
`2` rather than quietly clamped — `0` does not mean unlimited. Clamping would make the value you
asked for differ from the value you got, with nothing on screen saying so.

A retro note path is never printed, even when it is a valid repository-relative path. The query
answers only whether a note existed (`vault_note_present`) and whether a digest was recorded
(`digest_present`) — this is a place where the reason to hide is not "the path escaped" but the
value itself.

Each source state carries both `policy` (`shared`/`local`) and `tracking` (the actual Git state).
Folding them into one value would make "should be committed but isn't" and "personal record by
design" read the same.

A source's `present` has **three** states. Beyond present and absent, there is the state where the
tool could not read the source and therefore **could not determine** it: text prints
`present=unknown` and JSON emits `null`. Folding it into two would make a tool failure read as "no
records".

There is exactly **one** gate to the local sources: `--include-local`. Passing `--source retro`
without it exits `2` rather than returning an empty result — an empty result reads as "there are no
records in that source".

Cross-source time ordering is **display order only**, not causal or authoritative order, and the
output says so. The result is never an input to any gate.

## Common exit codes

Command-specific `--help` and output take precedence. In general, `0` means PASS, `1` means
validation FAIL, `2` means a tool or gate error or BLOCK, and `3` means STALE. For hooks, `0` allows
the operation and `2` blocks it.

## Project-owned verification runner

`sage install --force` preserves an existing runner declared by `verification.project_local_script`. Supported declarations are `sage_harness/verify-changes.sh` and `scripts/verify-changes.sh`; `/` spelling works on Windows too and is recommended for shared profiles. This exception requires an existing target file and does not normalize other paths. Bundled-runner `NO_EVIDENCE` is not a new CLI exit code, and exit 0 is not acceptance PASS.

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

<!-- sage-doc-source: troubleshooting.md sha256:e755c8e487b208c4fd44f1d48b73600e1521ecec941d0c2d68c5fec7bdd8ffa7 -->
# SAGE Troubleshooting

[한국어](troubleshooting.md) | [Documentation index](README.en.md)

## Target-specific overlay context delivery

Claude Code and Codex automatically supply shared/personal bodies for seven root skills:
`sage-cycle`, `sage-plan`, `sage-team`, `sage-review`, `sage-cycle-fast`, `sage-plan-fast`, and
`sage-team-fast`, using a schema-2 catalog. Startup SessionStart defers bodies to the following
UserPromptSubmit; resume/fork/compact supplies the current catalog because continuation may
occur without a new user message. Verified hosts are Claude Code 2.1.318 and Codex CLI 0.166.0.
Isolated-consumer tests used the native hosts and local mock endpoints to check delivery of all
14 source bodies/hashes, manual compaction/resume paths, size/blocking behavior and external
repair recovery. Mock-directed Skill/read-tool entry tests native transport, not a real model's
spontaneous selection. Separate finite samples with actual `claude-opus-5-5`/`gpt-6.1-sol` models
observed standard two-source/Fast four-source application, current-view retention and subsequent
verification responses after manual/automatic compaction. These results do not guarantee all
host versions, future models/sessions, arbitrary long-term stability, or every worker's own
compaction/fork recovery.

Each `skills/<id>/shared|personal` source appears once; targets are ordered source references.
Standard uses shared standard → personal standard. Fast uses shared standard → shared Fast →
personal standard → personal Fast. Bodies for all seven targets are visible in the root context,
but each CORE applies only its fixed-id view. Mandatory CORE/project policy/independent gates
precede shared guidance, which precedes personal guidance. Catalog presence is no invocation,
Fast conversion, or human approval. Scope compliance was observed within the finite model
behavior samples described above.
The current boundary's empty catalog also replaces earlier guidance; personal files never
implicitly transfer between checkouts.

Four workers retain shared physical composition and role-specific body/ref packets. Do not
newly attach the root catalog to workers. A host's role-specific loader call and the headless
reviewer CLI's single automatic load are separate routes. Install/sync removes only verified,
owned legacy overlay spans for the seven skills and preserves originals. Damaged or unowned
spans conflict; CORE/user bytes remain intact. Personal bodies never enter global/local SKILL.md,
manifests, or permanent caches.

Invalid input and size excess never produce a partial normal catalog. Recoverable overlay
errors supply `SAGE_OVERLAY_UNAVAILABLE_V1`, invalidating earlier bodies for the current root/role.
Pause the affected SAGE workflow until valid input is supplied, while allowing ordinary prompts,
reading, diagnosis and user-directed source repair under the existing independent gates.
Generated-file protection, profile/runtime integrity and independent phase/risk gates remain.
The user adjusts the reported source after checking the cause, observed size, limit and unit;
SAGE never migrates, shortens or splits user content automatically. The next request rechecks it.
Integrity errors such as `profile_yaml_json_mismatch` remain distinct: if blocked, reconcile YAML
and compiled JSON in an external terminal with
`sage generate --kind hook --write --target <claude|codex|both>`, preserving the installed hosts.
Use existing `sage sync-overlays` for `render_sync_required`; generate first when the profile also
changed. `sage doctor` only diagnoses; its exit0 is not an application-readiness verdict.
Install/sync/upgrade and hook generation check shared/personal input, sizes and hosts before apply.
Validate explicitly checks delivery for installed hosts; Codex-only does not inherit Claude limits.

Common ceilings remain UTF-8 10,000 bytes per source and UTF-8 49,152 bytes per catalog,
including wrapper and JSON escaping. Claude additionally limits catalogs to 7,500 UTF-16 code
units, reserving 2,500 for reentry/declared-risk text; the final merged single `additionalContext`
string must fit 10,000 units. An astral emoji occupies two units. Codex retains the common
ceilings and `additionalContextLimit=60000`. Bytes, UTF-16 units and tokens are different measures.

Claude Code 2.1.318 replaced the former maximum catalog with a file/preview.
[The official reference](https://code.claude.com/docs/en/hooks#json-output) documents a 10,000-character
per-field cap with no setting to raise it. Even a single 10,000-byte source can exceed Claude's
serialized budget after wrapper and other sources: this is a new support restriction for existing
inputs. Distinguish `catalog_input=VALID` from `[claude|codex] catalog_budget=SUPPORTED|EXCEEDED`
in `sage doctor`, and check the active host's observed size, limit and unit. Let the user adjust inputs
to fit, then recheck. Never truncate, split or fall back to preview/model fetch. Installation,
configuration and budget checks do not prove actual delivery/application or accumulated compaction cost.

### Updating an existing project

Updating the package alone does not replace an installed project's hooks or CORE assets. Inspect
`sage upgrade --check`, apply `sage upgrade --apply`, then verify the next delivery boundary. If
preflight reports invalid or oversized existing source, edit that source yourself and retry. The
recovery does not increase limits or migrate content automatically. See the
[completion record](plan_docs/06/overlay-recovery-boundary.md) for actual-model and Windows coverage.

## Windows Phase 04 checklist does not block

Older installations could pass with a `03-implementation document not found` warning even when
an unfinished 03 document existed (`WIN-PHASE4-01`). Windows backslash paths and the gate's
slash-based paths were treated as different documents.

The follow-up fix normalizes comparison keys and reads files from their original paths.
Unfinished items block with exit 2; completed checklists pass. A genuinely missing 03 document
retains the existing warning policy. Different files colliding at one comparison key cause a
diagnostic block instead of overwriting content. Native/Git Bash and installed-wheel hook
entrypoints for Claude and Codex were checked on a Windows 11 device with Python 3.10, 3.11 and
3.12. This does not establish full Windows regression or live model-app session coverage.

Inspect unfinished items directly until both the package and project hooks contain the fix.
Other Windows regression failures and intermittent fixture-directory `WinError 5` are separate
issues. See the [platform evidence](plan_docs/04/platform-validation.md) for scope and before/after results.

## Personal guidance also affects a teammate

Personal sections left in shared `sage/asset_overrides/` still apply to the team. Upgrade does
not move them automatically. A person moves those sections to the same kind/id under
`sage/asset_overrides.local/`, removes them from the shared original, then runs
`sage sync-overlays`. Validate the personal file with
`sage overlay-local --kind agent|skill --id <id> --root <project-root>`. Do not bypass a loader
failure by reading raw files. See the [personal overlay contract](cli-reference.en.md#personal-overlays).

Use the lowercase spelling `sage/asset_overrides.local/` for the actual directory name. On a
case-insensitive filesystem, a differently cased name combined with Git's nondefault
`core.ignorecase=false` can bypass the default ignore rule. Check the actual file with
`git check-ignore -v -- <actual-personal-file-path>` and, if needed, add a matching user-owned
ignore rule yourself.

Before `upgrade --apply`, finish editing personal files, save them, and keep a backup. The existing
failure rollback restores the pre-upgrade snapshot, so personal edits, creations, or deletions made
while it runs can be reverted. Successful-upgrade preservation does not guarantee that concurrent
edits survive rollback after an upgrade failure.

## Codex global skills after an upgrade failure

A Codex global-scope upgrade retains its global SAGE skill journal and lock through installation,
hook generation, overlays, validation, and user-file restoration. A failure before that boundary
restores existing global `SKILL.md` bytes, permissions, and existence, plus retired skill trees
whose SAGE ownership was verified. Newly created files are removed; unrelated global skills and
same-name skills without proven ownership are preserved. An existing symlink at `CODEX_HOME` itself is supported; changing its target during the upgrade is
rejected. If the project and Codex global home overlap, upgrade stops before mutation. Choose a
separate global home or project-local scope. Failure to write a global skill or remove an owned
retired skill also fails the upgrade. Standalone `sage install` retains its existing
warning and non-fatal handling of optional global write errors.

If recovery detects an external edit or deletion, a modified backup, or a replaced parent directory,
it preserves that path instead of overwriting it. Exit 2 and the incomplete-recovery message identify
remaining backup locations. Keep the files and backups, compare their changes, and recover manually.
The lock excludes other SAGE installations using that global path; it does not lock ordinary editors.

Once all reversible steps succeed, global changes commit before layout activation and cleanup.
A later cleanup failure preserves updated assets; fix the cause and reapply. Backup cleanup failure
after a successful commit produces a warning and residue, never a project-only downgrade.
This does not provide automatic recovery after forced process termination or power loss, or general
protection for concurrent edits to the project snapshot.

## Install stops on a conflict with an existing `CLAUDE.md` or `AGENTS.md`

```
❌ Installation stopped — SAGE would overwrite a file that already exists in this project.
```

SAGE treats `CLAUDE.md`, `AGENTS.md`, `CODEX.md` and `AGENT_GUIDE.md` as files **it generates
wholly**. It does not merge with your content, so it stops before overwriting a file of the same
name. At that point no project file and no manifest anchor has been changed.

### When the conflict is a framework document

```bash
mkdir -p docs
mv CLAUDE.md docs/project-conventions.md   # move the rules you were using
sage install --host claude --dest .        # run the same command again
```

After installing, register that document as a **convention document** while filling in the profile
with `/sage-init` (`$sage-init` on Codex). Agents read it at the start of every session, so your
existing rules stay in force.

The `CLAUDE.md` that SAGE places is a thin router; project instructions belong in
`sage/project-profile.yaml` and convention documents. Framework documents do not support overlay
composition, so do not try to move them into `sage/asset_overrides/` — there is no slot for them.

### When the conflict is an agent or skill render

If a CORE agent or skill render such as `.claude/agents/leader.md` conflicts, the answer differs.

```bash
mv .claude/agents/leader.md .claude/agents/leader.md.bak
sage install --host claude --dest .
# move your instructions from the backup into sage/asset_overrides/agents/leader.md
```

A worker shared overlay is appended to its CORE render (the seven root skills use context delivery) and survives `sage install --force`. It cannot
weaken AGENT_GUIDE, phase, review or verification gates.

**The error message tells you which path applies** to the asset that conflicted, so follow what it
prints.

### When you edited a file SAGE had already installed

```
❌ Installation stopped — a SAGE-managed file was changed after it was installed.
```

SAGE generates and refreshes that file, so direct edits are overwritten on the next install. Use
`--force` if you do not need the change, or move it into a convention document or overlay first.

### When the package moved forward

```
❌ Installation stopped — the installed files differ from the current package release.
```

This is not a fault. Use `--force`, or run `sage upgrade`, which aligns assets, hooks and
validation as one unit.

If you are willing to discard the existing content, `--force` works in every case. It cannot be
undone.

## Projects installed with 1.0 — `sage upgrade` transitions them to the new layout

1.0 placed SAGE files under `scripts/sage_harness/`, `schema/`, and `scripts/verify-changes.sh`.
Later versions gather them into a single `sage_harness/` tree.

```bash
sage upgrade --check    # see what changes first (nothing is written)
sage upgrade --apply    # migrate
```

For an install with nothing blocking it, one run is enough. If migration starts and then stops
partway, run it again to finish the remaining cleanup.

### What is removed and what is kept

Files are **not moved.** SAGE assets are recreated at the new location, the new location is
verified to actually work, and only then are the old files whose **ownership can be proven**
removed.

| | |
|---|---|
| Files SAGE shipped | recreated at the new path, old copies removed |
| Files you put there yourself | **left alone.** You are told what stayed |
| An edited `verify-changes.sh` | left alone — we cannot tell an edit from an older install |
| `scripts/` and `schema/` | **may remain.** They are not removed automatically, even when empty; the result lists only the empty old directories it could check safely |

### User extensions defer only the layout migration

```
Layout migration is deferred for project extensions: hooks/my-guard
```

On a valid legacy installation with a project hook or custom review strategy, **only the
layout migration is deferred. Versions and managed assets are updated at the existing
`scripts/sage_harness/` path.** Authored code is neither moved nor disabled. Inspect the
plan and blockers with `sage upgrade --check`, then use `--apply`. If installed/generated
version drift requires `--force`, review the plan and run `sage upgrade --apply --force`.
The existing drift acknowledgement remains required; force does not bypass damage or path conflicts.

On success, `required_version`, the compiled profile, installed CORE, and generated hooks
match the running engine. The notice and JSON report's `migration.mode: deferred` distinguish
**version updates from layout migration**. No new tree is created and no old files are deleted.

Missing code, irregular files, damaged specs/adapters, invalid authored Python syntax, or
conflicting layouts still block the whole upgrade. Static strategy checks cover its file,
path, and syntax; they cannot guarantee arbitrary project code will execute successfully.
Resolve accompanying blockers before retrying.

If a project hook ID collides with a current bundled CORE name, upgrade blocks instead of
overwriting authored code. Previously protected project-owned files such as
`scripts/verify-changes.sh` retain their original bytes. “Managed assets updated” does not
mean these files or authored sources are overwritten. Python syntax checks use the **CLI
interpreter**; if hook execution uses a different `SAGE_PYTHON`, also verify that environment.

In JSON, `migration.blockers` contains layout-level reasons. Use `outcome` for the overall
result and `migration.mode` for migration execution. Deferral leaves `remove` empty and
records `deferred_reasons`. Because the old layout remains, `--check` may still report `ready`
on an up-to-date project; `--apply` reruns the managed update steps as before.

Automatic relocation of project extensions is not supported. Restore files to the old location
if you moved them manually. Editing only `required_version` first or regenerating hooks before
installing the new runtime can fail with YAML/JSON mismatch or missing runtime files; use the
complete upgrade command instead.

### Do not move the files yourself

Running `mv scripts/sage_harness sage_harness` by hand is **not recommended.** The hook directory
is not the only thing that has to move — the schema, the verify script, the paths your adapters
point at, and the install receipt all have to agree. Move only part of it and the old and new
layouts coexist; in that state no tool can tell which hooks are the real ones, so `sage install`
stops.

### Everything keeps working until you migrate

Leaving the files where they are is fine — hook execution and validation both work. Even if
migration starts and then stops partway, **the old code keeps serving as the gate** — until the new
location is verified, the old one stays authoritative.

## `sage generate` stops with "the project hook adapter is damaged or non-canonical"

```
[sage generate] TOOL ERROR: the project hook adapter is damaged or non-canonical: .../adapters/claude/<hook-id>.sh
```

**In 1.1.0, an install on the old layout (`scripts/sage_harness/`) with a project hook** stopped like this.
1.1.0 wrote the new-layout path into the adapter body regardless of the layout, and **1.1.1 fixes it.**
Adapters created by 1.0 are accepted as canonical again once you upgrade to 1.1.1.

In the following cases 1.1.0 already wrote a wrong adapter, so clean it up once by hand.

- You **newly** registered a project hook on an **old-layout** project with 1.1.0 — running the hook
  fails because it cannot find `run_hook.py`
- You installed 1.1.0 fresh on **Windows** and registered a project hook — 1.1.1 stops with this message

```bash
# Remove both adapters of that hook, then register it again (the hook tree depends on the install layout)
rm <hook tree>/adapters/claude/<hook-id>.sh <hook tree>/adapters/codex/<hook-id>.sh
sage generate --kind hook --write --target both
```

If you edited the adapter yourself, check it before removing it. Adapters are generated output, so
`sage generate` recreates them.

## `sage acceptance-waiver` ends with "Could not load the acceptance waiver runtime"

```
[sage acceptance-waiver] Could not load the acceptance waiver runtime, so waivers cannot be granted, listed, or revoked. ...: ModuleNotFoundError: ...
```

On **Windows** with 1.1.0 or earlier, the audit module imported the POSIX-only `fcntl` and always
ended like this (1.1.0 and earlier showed a traceback instead). **From 1.1.1, granting, listing and
revoking work on Windows.** If you see this message anywhere else the install is damaged; reinstall
with `sage install --force`. While the audit cannot be read, the acceptance gate keeps blocking — it
counts neither as "no waiver" nor as "waiver granted".

## `sage: command not found`

```bash
pipx install "sage-harness[schema]"
pipx ensurepath
```

Open a new terminal and check `sage --version`. If you installed with pip's user mode, run
`python3 -m sage --help`, or `py -m sage --help` on Windows.

## Hooks do not run on Windows

Installed hooks use `sage-hook.exe`, not bash.

```powershell
where sage-hook
sage doctor
```

If the entrypoint is missing, reinstall `sage-harness` into the same Python environment. Set
`SAGE_BASH` to an absolute Git Bash path only when running optional `.sh` developer regressions.
SAGE does not select the WSL launcher implicitly.


## `sage upgrade --apply` never finishes in a large repository, or a failure reverts files unrelated to SAGE

Up to 1.3.3, `upgrade --apply` held **the contents of every file in the project** in memory so it could restore them on
failure. Large build outputs, worktrees inside the project, or host caches kept it from finishing, and a failure could revert
or delete files that an IDE or another session created or edited during the apply.

From 1.3.4 it captures and restores **only paths SAGE manages** — `sage/`, `sage_harness/`, `docs/sage_harness/`,
`docs/agent/`, `plan_docs/`, the `agents/`, `skills/` and `hooks/` folders and host settings under `.claude/` and `.codex/`,
the root framework documents (`AGENT_GUIDE.md` and so on) and `.gitignore`, and the cycle declaration and audit files in
`.sage/`. Other files are left alone even on failure.

- Do not edit `plan_docs/` documents or `.sage/` audit records from another session during an apply. Both are restored, so a
  failure takes them back to the moment the apply started.
- A scope path whose own name or parent folder is a link (symlink or junction) is not captured. SAGE does not write through
  links.

## On Windows, install, upgrade, generate or uninstall fails on the lock folder's permissions

Up to 1.3.3, if a SAGE command first ran from an **administrator terminal**, the lock folder under the temp folder
(`%TEMP%\sage-install-locks`) was created for administrators only, and later commands from the same user's normal terminal
failed with `PermissionError`. From 1.3.4 SAGE creates a folder with a different name (`sage-install-locks-v2`) without an
explicit mode, so it works in that state. The old folder is no longer used and can be deleted with administrator rights.

When the lock folder cannot be prepared or opened, SAGE reports a permission or path problem — not another running command —
together with the folder path and the cause. Check that folder's owner and permissions.

## On Windows, `sage context snapshot` or `restore` is rejected

Up to 1.3.3 both commands were always rejected on Windows with `secure read failed ... Permission denied`. From 1.3.4 they work
on Windows. If one is still rejected, the error ends with a `[report: os=… python=… stage=… error=… path=…]` line. Include that
line when you open an issue — it carries only the project-relative path. The beginning of the error sentence contains an
absolute path, so remove it before posting publicly. To switch the feature off for now, set
`context_management.compaction.enabled: false` in the profile. Switching hosts (Claude↔Codex) continues through the phase
documents (Cycle-Stem).

## On Windows, `sage uninstall --yes` leaves `.sage-install-backup-*` behind and ends as PARTIAL

On Windows, after every requested removal is done, the temporary backups uninstall created (`.sage-install-backup-<token>-*`)
can remain in the project root and under `.claude\` and `.codex\`, and the result is `PARTIAL` with exit code 1 (known defect,
[#30](https://github.com/SeJonJ/SAGE/issues/30)). The paths in the on-screen "you may delete these" list are copies of the
removed files, so you can delete them yourself. Leaving them does not affect a later `sage install` or `upgrade`. If a script
judges uninstall by its exit code, account for this case.

## Missing `--host`, `--kind`, or `--skill-scope`

```bash
sage install --host claude
sage install --host codex --skill-scope project-local
sage generate --kind hook --write
```

Select the `sage install` host, Codex skill scope, and `sage generate` kind explicitly.

## `sage validate` reports STALE

STALE means that a spec, core, adapter, or runtime hash differs from its manifest stamp.

```bash
sage generate --kind hook --write
sage validate
```

Immediately after installation, CORE hooks may not yet be stamped, so run generate once. Do not edit
files directly just to force their hashes to match.

## The write guard blocks an edit

Generated `.claude/` and `.codex/` assets, `.mcp.json`, and CORE framework documents are not direct
edit targets.

```bash
sage absorb --kind agent --id my-agent
sage generate --kind agent --write
```

Use `sage-asset-override` for supported CORE asset customization. Put project policy in
`sage/project-profile.yaml` or project-owned governance documents.

## A session risk declaration was captured by mistake and blocks edits

When the gate demands a higher risk level than Phase 00 and that level came from **this session's
declaration**, do not raise Phase 00 — that records a higher risk than the work actually carries.
Clear the declaration instead.

```
risk 선언 취소
```

Send that as a prompt and the session declaration is deleted; later decisions use only path and
content classification. The block message states where the risk level came from, so the guidance
tells you which case you are in. When a block exists only because of the declaration, the message
adds "it was checked only because of this session's L3 declaration" — if this really is work at that
level, do not clear it; follow the guidance above (declare the cycle, write Phase 00).

A declaration is captured only from a plain statement naming a single level, and SAGE tells you when
a prompt was not captured. To state it exactly instead of in words, put this line at the top of the
message as is (before the first code block, the whole line). Clearing is the single line `SAGE-RISK: clear`.
Written after a code block, it is not applied and SAGE only tells you where to put it — that message
does not change the declaration.

```
SAGE-RISK: L3
```

Messages the host inserts, such as a report handed back by a subagent, are never treated as a
declaration or a clear. An unused declaration expires after two days.

A declaration is about this session's **work**, so it is not applied to the following writes — they
get the same decision as a session with no declaration:

- A file confirmed to be outside the project (a note in your home directory, for example). A path
  that could reach the project through an alias, a case variant or a link is treated as unconfirmed
  and still gets the declaration.
- The closing summary `.sage/knowledge_writeback_summary.md` that the skill writes after Phase 06.

## "Could not confirm the path is really outside" warning

The gate compares paths with the project root as text. A project file written through a link, a
different letter case or a Windows short name (`PROJEC~1`) therefore looks outside the project, and
path risk rules (`src/**` and so on) and cycle checks are not applied to it. The gate warns when it
meets such a path. It does not block the edit.

- If it is a project file, write it again with its path relative to the project root. The warning
  says the risk rules were not applied; ignore it and that edit passes unchecked.
- If every edit warns, the configured project path itself may be a link or a different spelling.
  Match it to the real path the tool uses.
- A path that really is outside but cannot be confirmed — a hard-linked file, a separate folder
  that differs only in case — is warned about too. You can go ahead in that case.

When it comes with another warning or a block, the path is added as one more line under that
message. A call that bypasses a block with an override gets the same warning.

## `sage validate` warns about the level order of `pre_implementation_required`

It warns when a higher level requires fewer phases than a lower one (for example L2=`[00, 01]`,
L3=`[00]`). An omitted level counts as an empty list. With such a profile, declaring a higher level
("proceed at L3") can let through a source edit that an L2 declaration blocks. Put every phase of a
lower level into the higher level's list (L1 ⊆ L2 ⊆ L3). Nothing is asked when `pdca.enabled: false`.

One difference remains even in an ordered profile, the default template included. The gate leaves a
write of a phase document that the level requires out of the missing-phase check (so writing 01 is
not deadlocked by a missing 02 or 03). Declaring a higher level therefore lets you write a **phase
document that becomes required at that level** in any order — a write that warns or blocks under the
lower declaration. Source edits are not affected, and neither case is looser than a session with no
declaration.

## Every document exists but the gate reports missing PDCA phases

When you edit a phase document the gate reads the cycle from its filename. Source edits have no such
anchor, so the gate infers the cycle from the **last segment of the git branch name**. That is right
when each cycle gets its own branch and permanently wrong when one branch carries many cycles —
every governed edit is blocked as "phase documents missing" while all of them exist.

Declare the cycle instead of renaming the branch.

```bash
sage cycle set <phase-document-basename>   # when Phase 00 already exists
sage cycle set <new-stem> --create --risk L2  # when Phase 00 does not exist
sage cycle show                            # what is declared, and where it was read
```

This does not weaken the gate. It supplies the cycle identity the gate could not infer, and every
phase, review, and acceptance requirement still applies to that stem. The first use in a session is
recorded in `.sage/override.jsonl`.

`sage cycle set` also prints the absolute path it wrote, whether git ignores it, and whether the
compiled profile the gate reads is present. If a declaration seems to have no effect, read that
output first. On a collision with an existing Phase 00, it overwrites nothing and prints every
collision plus three available stem candidates. Use root-relative `--path DIR` only when a custom
Phase 00 glob does not provide an unambiguous directory.

`--create` creates only Phase 00. If the profile requires Phases 01-03, governed source edits remain
blocked until those documents exist. For an urgent, waivable phase gap, grant a short override such
as `sage override --reason "hotfix" --ttl 1h`. Phase 00 risk declaration and reconciliation blocks
are never waivable by override.

The `sage-cycle` umbrella does not run `set` or `clear` itself. `sage-plan` declares after stem
validation, and `sage-team` reconciles with `show` on resume and clears only after write-back,
retro, snapshots, and closing gates. `BLOCKED` or `FAIL` retains the declaration for resume. `set B`
changes only the pointer, so cycle A's documents, evidence, and audits remain intact; `set A`
restores A's evaluation.

## Blocked by Done Criteria or a stale Phase 05 approval

Repair only the exact-stem Phase 00 first. Restore exactly one `## 5. Done Criteria`, a positive
`Done-Criteria-Revision`, and valid `[ ]`, `[x]`, or reasoned `[~]` items. If criterion text or
scope changed, increment the revision, record Changed-At, Reason, Affected-Phases, and Summary, then
rerun affected phases in order. Do not reuse the previous Phase 05 approval. Run a new review loop
with `--cycle-stem`, then record its `Loop-Run` and the APPROVED close's `Phase00-Hash` in Phase 05.
Write Phase 00 and later phases separately because one mixed write cannot prove post-write evidence.

## An example inside a code block is read as a declaration or an approval, or decisions change after an upgrade

`Cycle-Stem`, `Final Status`, Done Criteria and Fast evidence lines in a cycle document are read only
outside code blocks. A line that closes a code block may have only spaces or tabs after the fence
(```` ``` ```` or `~~~`), as in CommonMark. A ```` ```python ```` or ```` ``` end ```` line inside a block
does not close it and stays content.

Up to 1.3.2 such a line closed the block and the example after it was read as a real declaration — a
document was blocked for "two declarations" because of an example `Cycle-Stem`, or an example
`Final Status: APPROVED` was read as approval. From 1.3.3 SAGE treats as code whatever GitHub shows as
code, so a decision can change after upgrading. A 05 with only an example and no real approval line
now blocks writing 06, and a document blocked for a duplicate example now passes. If something is
blocked, write the real declaration line once outside the block.

## The cycle is finished but new work is blocked as an already-completed cycle

A declaration outlives the shell. If the finished cycle's declaration is still in place, new work
binds to it, and the gate blocks that.

```bash
sage cycle clear                     # release the file declaration
unset SAGE_CYCLE_STEM                # if you declared it through the environment
```

The block message states whether the binding was read as **declared** or **inferred from the
branch**, so the guidance tells you which one to clear.

## `sage install` fails with "SAGE source resources changed"

If the SAGE engine sources change while an install is running, the result would be a half-mixed
tree, so install stops itself and rolls back. The check is working as designed; the usual cause is
**a test or review tool editing repository files and reverting them**.

The message names the logical paths that differ.

```
❌ sage install apply 실패: InstallDriftError: SAGE source resources changed during install
   — 변경 2건: hooks/runtime/messages.py, engine/commands/install.py
```

Use the paths to identify what touched them, let that work finish, and install again. Do **not** run
mutation tests or an independent review at the same time as the full suite — both change repository
sources temporarily, so the install tests fail legitimately.

## `sage fast-cycle open` is rejected

```
⛔ [sage fast-cycle] open rejected: pdca.fast_cycle.enabled=true is required
⛔ [sage fast-cycle] open rejected: lens-count must be at least 2 for L2
⛔ [sage fast-cycle] open rejected: lens-count exceeds configured candidates (3)
```

Fast Cycle requires every minimum the shared policy sets to be satisfied before it starts. The
`enabled=true` error means `pdca.fast_cycle.enabled` is off in `sage/project-profile.yaml`. The
`lens-count` errors mean `--lens-count` is below that risk level's `minimum_lenses` or above the
number of configured `lenses` candidates. An empty or malformed `--reason` is rejected the same way.

```bash
sage fast-cycle open --stem <stem> --level L2 --lens-count 2 --reason "short reason"
```

`reason_required` cannot be relaxed from the profile, so filling in a valid value and retrying is
the only path — there is no bypass.

## `sage fast-cycle convert` is rejected

```
⛔ [sage fast-cycle] convert failed: pdca.fast_cycle.standard_transition.enabled=true is required
⛔ [sage fast-cycle] convert failed: --confirm must be exactly FAST-CONVERTED
⛔ [sage fast-cycle] convert failed: Fast audit integrity failed: ...
```

Conversion opens only when both opt-ins are on (`fast_cycle.enabled` and
`fast_cycle.standard_transition.enabled`). If the confirmation token, the reason, or the approver is
missing, the command exits **without writing anything** — neither audit nor document changes. An
integrity error means existing records in `.sage/fast_cycle.jsonl` are damaged; a new run is never
stacked on a damaged audit.

```bash
sage fast-cycle convert --stem <stem> --current-phase 04 --level L2 \
  --lens-count 2 --reason "short reason" --confirmed-by <approver> --confirm FAST-CONVERTED
```

If source edits are still blocked with `block_phase_incomplete` after converting, the phases that
existed at conversion time do not cover `pre_implementation_required` for that risk. A conversion
waives **only what it can show**, so converting at Phase 00 still requires 01–03 to be authored. A
converted run legitimately carries no `Fast-Audit-Run` line in its document; do not add one by hand.

## Early completion (`USER_AUTHORIZED_EARLY`) is rejected

```
[sage review-loop] early completion refused: pdca.review_loop.early_completion.enabled=true is required
[sage review-loop] --survived-by-severity invalid: severity total 2 does not equal survived 3
```

Early completion requires `pdca.review_loop.early_completion.enabled: true` and is available while
`sage review-loop next` recommends `CONTINUE` or has stopped at a ceiling the user decides
(`STOP BUDGET_ITER`, `ASK CYCLE_CAP`). A `CONVERGED` loop closes normally, and `BUDGET_TOK` or
`BLOCKED_ARCH` cannot be closed by an authorization. A receipt-total error means `--survived-by-severity` does not sum to that round's
`--survived` — the check exists to stop a `P0=0`-only receipt from hiding a blocking finding, so
there is no way around it.

Some things an authorization never carries past the engine gate: zero rounds, unresolved findings at
a `severity_block` severity, architecture escalation, unresolved Done Criteria, acceptance `FAIL`,
and audit damage. If one of those is blocking, it has to be genuinely resolved.

A failed required build, test, or lint check also must not be closed early, but those results live
only in Phase 03 prose and are not machine-readable by the engine. The agent must disclose that
failure to the user and refuse to close; this is an agent duty, not an engine-enforced receipt.

## A review loop does not open, or a round is refused (cycle binding and cap)

```
[sage review-loop] Cannot determine the cycle — declare it with `sage cycle set <stem>` or pass --cycle-stem. ...
[sage review-loop] decide refused: cycle demo has not reached its round cap (2/3); nothing to decide
```

A run is always bound to a cycle, because the round cap (`pdca.review_loop.max_cycle_rounds`,
default L3 5 · L2 3) counts every run of the same cycle together. Declare the cycle with
`sage cycle set <stem>` or pass `open --cycle-stem <stem>`. This refusal is new in 1.3.0.

- Use the `Cycle-Stem:` value of this cycle's Phase 00 document as `<stem>`, exactly. Do not guess it from
  a recent document or a similar name: the refusal goes away, but the run is bound to another cycle, the cap
  counts that cycle's rounds as well, and nothing warns about it. When there are several candidates or you
  are not sure, the agent asks the user instead of choosing.
- The `SAGE_CYCLE_STEM` environment variable wins over the declaration file. If it names another cycle,
  `unset SAGE_CYCLE_STEM` and declare again. `sage cycle show` tells you which value is in use.
- Upgrading only the package (`pipx upgrade`) without refreshing the project assets leaves the skills at the
  previous version, so the agent meets this refusal without knowing the rule. After upgrading, run
  `sage upgrade --apply` to refresh the assets too.

When `next` prints `NEXT: ASK kind=CYCLE_CAP`, the cycle has reached its cap and `round` is refused
until the user decides. To continue, `sage review-loop decide --run-id <id> --cycle continue
--extend <N> --reason <reason> --decided-by <name>`; to accept the remaining non-blocking findings,
the early completion close; to stop, `close --result BLOCKED --reason CYCLE_CAP`. `decide` is accepted
only once the cap is reached — raising it ahead of time would remove the "ask at the cap" contract.
Runs opened without a cycle before the upgrade are not capped retroactively; `show` lists them apart.

## Rounds and closes are refused before a final critical P2 decision (`converge_on: blocking`)

```
[sage review-loop] Final decision pending (run rl-…, round 2). ...
[sage review-loop] Decide refused: Policy 2 --claim requires the displayed <claim>@<final-round> token (round prefix minimum 12). Show the current final snapshot and ask again.
```

A run opened under `converge_on: blocking` never fixes a critical P2 on its own. Internal policy 2
in new CLI runs first resolves P0/P1 and other automatic-rework blockers without requiring interim
Critical user input. After a complete round with those blockers zero, perform one complete
confirmation round. New P0/P1 or other blockers during confirmation return to rework; new Critical
findings join the final list without automatically repeating confirmation. Carry and re-review all
five origin fields of prior active Critical separately from new-discovery dedup: omissions or an
empty list are not resolution evidence. Partial lenses, timeout, unexplored areas or pending
refutation cannot complete confirmation, and Fast minimums still apply.

When `next` prints `NEXT: ASK kind=CRITICAL_P2 findings=…`, report the final list to the developer
and record each answer with `sage review-loop decide --run-id <id> --finding <id>
--claim <claimprefix>@<finalroundhashprefix> --fix|--accept --reason <user words> --decided-by <name>`.
Copy the displayed 12@12 token; the final-round prefix must contain at least 12 characters.
Decisions bind the exact origin, claim and final round, so stale answers are refused. Partial
answers keep the remaining ASK open and do not permit arbitrary rounds or approval. Fix authority
is not resolution evidence and needs independent verification; accept applies only to the same
origin, claim and impact. While awaiting final decisions, keep the run open and do not write
`Final Status: APPROVED`. If the user stops the review itself, use `review-loop abort` for a nonapproval stop.

For an actual repair of a carried Critical in policy-2 blocking (excluding all-P2 severity
blocking), record `status: fixed` rather than `refuted`. The exact origin, claim and impact
metadata must match the recorded user fix decision. Add `critical_review.resolution` with
nonempty actual change evidence in `change` and a `verification` array. Each vote needs a unique
`refuter`, `verdict: verified|unverified|uncertain` and nonempty `reason`. `verified` votes must
be a strict majority of max(configured refuters, received unique verifiers), with that item's
`refute_pending: false`. Fix selection, empty evidence, ties or duplicate verifiers are not resolution.
Terminal `fixed` preserves resolution, verification evidence and the original decision; REFUTE
votes are not repair verification. Ordinary findings and legacy behavior remain unchanged;
generic counts conservatively count fixed as surviving until the v2 validator accepts the
transition. Audit-only approval consumers also recheck the common verdict from the audit prefix
immediately before close: an APPROVED label or valid hash chain alone cannot bypass blockers.
An incidental-repair claim alone cannot resolve it automatically. Without exact fix authority,
preserve the active item for final user judgment, then confirm it with the fixed evidence above.

If a cap is reached before confirmation, report the partial pending inventory and unverified scope,
then follow the current `next` recommendation's permitted `BLOCKED BUDGET_ITER`/`BLOCKED CYCLE_CAP`
path. Budgets/caps do not extend automatically. Version-absent legacy runs retain immediate ASK
and plain claim prefixes (8+ characters), without retroactive conversion. The default `all` and
all-P2 blocking paths retain their existing rules; no new public configuration is added.

If `round` is refused for breaking the `converge_on: blocking` rules, fix the sidecar — `critical` is
for P2 only, the category comes from the `critical_p2` list, and dropping a P0/P1/critical finding as
`out_of_scope_preexisting` needs `preexisting: true` and `exposure: unchanged` (a defect this change
touched or newly exposed cannot be dropped that way).

If `next` keeps saying `CONTINUE` when only residuals are left, read the reason line: the last round
was recorded without a sidecar (zero critical findings cannot be shown), a refutation is pending or a
lens is unexplored, or the loop has not reached the Fast run's minimum rounds yet.

## Phase 05 is blocked over reduced-assurance markers

```
잔여를 안고 닫히지 않은 run 인데 보증 저하를 자칭함: [...]
Review-Assurance 선언은 fence 밖에 정확히 1개여야 함(found 0)
```

The test is the **value**, not the presence of a marker. Writing `REDUCED_BY_USER_AUTHORIZATION` or
`REDUCED_BY_POLICY` in `Review-Assurance`, or `USER_AUTHORIZED_EARLY` or `CONVERGED_RESIDUAL` in
`Review-Close-Reason`, claims reduced assurance. Once claimed — or once the audit closed with one of
those reasons (early completion, residual approval) — record all four markers (`Review-Assurance`,
`Review-Close-Reason`, `Review-Rounds`, `Residual-Findings`) with values matching the audit record:
`REDUCED_BY_USER_AUTHORIZATION` for an early completion, `REDUCED_BY_POLICY` for a residual approval. If the loop converged normally, do not write those two values. A neutral
line such as `Review-Rounds: 3` on a converged run is not blocked. The `(configured max: <max>)`
part of `Review-Rounds` must match the audit too; a project with no ceiling configured writes
`unbounded`, the same word the audit records.

If the markers are written correctly but still report `found 0`, check whether they ended up inside
a fenced code block — lines inside a fence are not counted.

## An early completion is refused with `unresolved acceptance`

The selected Phase 04 still carries an acceptance `FAIL`, or a required `NOT TESTED` with no active
exact waiver. Early completion accepts residual review findings, not unverified requirements, so
this state does not pass on a user confirmation either. Fill the Phase 04 evidence with `PASS`, or
on an L3 cycle grant an explicit waiver for that ID with `sage acceptance-waiver grant`, then run
the close again. The judgment uses the same policy as the Phase 06 report gate, so letting it
through here would only move the block to 06 for the same reason.

## Grant fails for a Korean cycle name or Fast composite

Upgrade to SAGE 1.3.13 or later if 1.3.12 rejects a Korean `Cycle-Stem` or cannot find the required item in a Fast composite. Run `sage upgrade --check` in the project and follow its instructions to refresh project assets with `sage upgrade --apply`.

When retrying, quote the name from the document in `--cycle-stem` and choose a required `--acceptance-id` from the matrix. For a Fast composite, use the `Phase 01` matrix inside Phase 00. See the [command example](cli-reference.en.md#granting-an-acceptance-waiver).

## `sage cycle clear` is blocked by an active Fast run

Clearing the declaration while a Fast audit remains open could bind later evidence to another stem,
so SAGE fails closed.

```bash
sage fast-cycle show
# Normal completion
sage fast-cycle close --run-id <fc-id>
sage cycle clear
# Or intentional abandonment
# If reviews are live, explicitly review-loop abort each rl-id first
sage fast-cycle abort --run-id <fc-id> --reason "reason for stopping"
sage cycle clear
```

When `close` is rejected, check whether Phase 00 changed after the latest Fast review and whether
Phase 05/06 bind the same `Fast-Run`, `Loop-Run`, and `Final Status: APPROVED`. If the audit text is
damaged, do not delete it or overwrite it with a new run; inspect recoverable Git history together
with `.sage/fast_cycle.jsonl`.

## An edit is blocked in a cycle whose Fast run has ended (`cycle.fast_terminal`)

The run named by Phase 00's `Fast-Audit-Run` has already been closed or aborted. The audit is
intact; the edit tried to start new work in that cycle.

- In a completed cycle — closed as APPROVED, with an approved 05 and a 06 — corrections to phase
  documents and the write-back summary pass. Source edits are blocked with `block_cycle_closed`.
- An aborted cycle, a cycle without an approved 05, and non-document edits get this block. It is not
  overridable — an aborted cycle is not complete, so opening it would open source edits too.

```bash
sage cycle show
sage cycle clear
# start new work in a new cycle
```

A damaged audit, or a plan that points at a different run, is `cycle.fast_audit_missing`, not this
block.

## The write guard blocks an edit to the declaration file

`.sage/cycle.json` is where the gate reads which cycle an edit belongs to. Writing it directly can
point the gate at a completed cycle and switch it off, so the guard blocks that. Use
`sage cycle set|show|clear` instead — the CLI does not go through edit tools and is never guarded.

A `[사이클 선언 무시됨]` notice means the file exists but could not be read. The gate proceeds as if
no declaration were present; rewrite it with `sage cycle set <stem>` or remove it with
`sage cycle clear`.

## Missing arguments for `sage absorb` or `sage override`

```bash
sage absorb --kind agent --id my-agent
sage override --reason "hotfix" --ttl 30m
```

An override requires a reason and expiration time and is recorded in the audit log. Some integrity
and risk-contract blocks cannot be bypassed with a generic override.

## `sage override` rejects the permission-cache location

```
[sage override] The permission cache resolves inside the repository (...)
[sage override] The permission cache location cannot be determined (not an absolute path: ...)
```

Active bypass **permissions** live in a machine-local state directory outside the repository.
Keeping them inside would let them be committed, which activates the bypass in someone else's clone.
When the location cannot be trusted, no permission is created.

- Point `SAGE_STATE_HOME`, `XDG_STATE_HOME`, or `HOME` outside the repository.
- In a container without `HOME`, set `SAGE_STATE_HOME` to an absolute path.
- `sage override --list` prints the current location. Deleting `.sage/tmp/` does not reset it.

The message about an undeterminable repository boundary means a `.git` entry exists but cannot be
interpreted, such as a corrupted pointer file or a missing gitdir. Issuing without a confirmed
repository identity would mix permissions across repositories, so it is refused. Repair the `.git`
state and retry. See [Artifacts](ARTIFACTS.md) section 1.1 for the full location rules.

## `sage-hook` blocks on a runtime API mismatch

```text
⛔ BLOCK [runtime.api_too_old]
This project's hooks require SAGE runtime API 2, but this sage-hook provides API 1.
Next: sage upgrade --check
Next: pipx upgrade sage-harness
```

The hooks installed in a project were produced by the SAGE installed in that repository, while the
`sage-hook` that runs them comes from the package installed on the machine. When the two differ in
age, the newer hook imports a module that does not exist yet, and depending on the host that failure
is treated as nothing more than "the hook died" — a path where a gate that should enforce policy
silently drops out. So this check closes the mismatch with a single integer comparison **before the
project core is imported**.

Follow the `Next:` order on screen: upgrade the package, regenerate the installed assets, then
confirm with `sage status`.

If the block says the `runtime_api` marker is absent, the manifest is in 1.0 form but the marker
alone is missing. In that case **an absent marker is not accepted as a pre-1.0 installation** — if
it were, a downgrade that erases both the marker and the version would pass. Re-stamp it with
`sage install --host <host> --force --dest .`.

## A block message has no `Next:`

Every user-facing block SAGE emits carries at least one `Next:` line, and at least one of those is a
command you can paste and run. Work that a person has to do by hand appears as `Action:` rather than
`Next:` — putting an unpasteable sentence behind `Next:` would strip that token of its meaning.

The `Next:` and `Action:` tokens are identical in Korean and English, because they have to be
searchable on screen and collectable from logs. The diagnostic code in brackets
(`[gate.phase_incomplete]`) is left untranslated for the same reason.

If you meet a block with no `Next:` at all, that is a defect; report it together with the code. For
messages produced by a project hook you wrote yourself, SAGE does not guess a recovery command and
guarantees only `Next: sage status`.

## `sage uninstall` shows a list instead of removing anything

The environment is outside the supported scope. **There are two kinds of screen and they mean
different things.**

| Diagnostic code | Meaning | `--check` | `--yes` |
|---|---|---|---|
| `uninstall.windows_10_manual_only` | Windows 10 desktop — automatic removal deferred | `BLOCKED` (2) | `BLOCKED` (2) |
| `uninstall.windows_sku_not_supported` | Windows Server / domain controller | `BLOCKED` (2) | `BLOCKED` (2) |
| `uninstall.unsafe_platform` | 32-bit Python, native ARM64, non-NTFS, network/UNC | The plan's own status | `BLOCKED` (2) |

The first two come from the **support policy**, which looks only at the SKU and build, so the answer
is settled at planning time. That is why `--check` is also `BLOCKED`: automatic removal will never
happen here, and a plain plan would read as something about to run. This judgement does **not**
measure the volume or the native primitives, so it says nothing about whether the environment is
technically capable.

The last one is a **capability** measurement. It can become true by switching volumes or choosing a
different root, so the plan is still shown and the refusal applies to an actual mutation request
only.

Here `--check` does **not** measure capability at all. It builds the plan and reports that plan's
own status, so the exit code depends on how the plan came out — usually `COMPLETE` (0) or `PARTIAL`
(1), but a **plan-level blocker** such as a damaged manifest makes even `--check` return `BLOCKED`
(2) (for example `uninstall.plan_failed`). `unsafe_platform` is not the reason in that case.

Either way **not a single file changes.** Following the four lists on screen reaches the same result
as an automatic run.

```bash
sage uninstall --check --json
```

`STRIP` means remove only the SAGE registration from a shared file — deleting the whole file loses
your host settings. `DELETE` items can be removed outright. Do **not** delete `PRESERVE` and `BLOCK`
entries: those are items of unclear ownership or damaged content where SAGE deliberately withheld
judgement. The order is `STRIP` then `DELETE`, and the same value ships in `manual_cleanup.order`.

## `sage uninstall` ends with `PARTIAL` (1) and repeats the same list

That is correct. `COMPLETE` (0) is reserved for a **completely clean state — nothing to remove and
no preserved residue**.

Once you have cleaned up by hand and only preserved entries remain (a damaged host settings file,
say), the next run is `PARTIAL` (1) and re-reports those paths and reasons. Exiting 0 would make
that residue disappear from the screen. That run also changes nothing and creates no backups.

## `sage uninstall` stops with `BLOCKED` (2) after the confirmation prompt

The disk no longer matches the plan you were shown. The baseline is the state **at the moment the
plan was printed**, so editing a target file while the prompt is open makes the state you agreed to
and the state on disk disagree. Directories are compared down to the files inside them.

Run `sage uninstall --check` again to see the current plan, then execute. The run is also blocked
when another SAGE command is working on the same location — it takes the **same lock** as `install`
and `generate`, so one side can never place files while the other removes them. The lock is released
when the process exits; there is no lock file for you to clean up.

## Temporary backups are left behind after `sage uninstall`

**The command succeeded.** The requested removal already finished; we only report the
`.sage-install-backup-` paths we could not clear. That list comes from the same source in text and
`--json`. Delete only the paths it names.

## Cross-model review is BLOCKED

`REVIEWER_BLOCK_REASON` in the `sage cross-check` output names the cause.

| Reason | What to do |
|---|---|
| `cli_missing` | Use `sage doctor` to confirm the opposite runtime CLI is installed |
| `flags_rejected` | The reviewer CLI does not know SAGE's control flags. Update the CLI (claude 2.1.275, codex 0.155.1 or later) |
| `startup_failed` | The reviewer could not start. Check login and authentication in the opposite runtime |
| `usage_limit` | The opposite runtime's usage limit is exhausted. Rerun after the reset, or explicitly choose `--on-peer-failure same-runtime` for that invocation under a non-required policy (a rerun still calls the peer first) |
| `timeout` | The time limit was exceeded; findings emitted so far remain as `PARTIAL`. Shrink the packet (propositions and context map) or raise `--timeout` |
| `exit_nonzero` | The reviewer exited abnormally mid-review. Check the stderr summary and rerun |
| `parse_failed` | The reviewer answered but the result could not be read. Do not cover it with a fallback; check the output format |

Under a required policy, inability to reach the peer runtime is not downgraded to same-runtime
success, and no fallback runs. Behavior per reason is in [Cross review](cross-review.en.md).

## Schema validation reports WARN

```bash
pipx inject sage-harness jsonschema
# or
pipx install --force "sage-harness[schema]"
```

Without `jsonschema`, hash checks and built-in semantic checks continue, but JSON Schema validation
is skipped with a warning.

## Output stays Korean even with `--lang en`

The global `--lang` only works **before the subcommand**. `sage doctor --lang en` is not a supported
form.

```bash
sage --lang en doctor        # this is the right position
```

Hook output takes no `--lang` at all. To get English hook messages, configure the target project's
`sage/project-profile.local.yaml`.

```yaml
interface:
  language: en
```

If it is still Korean, check three things: that the local profile sits in **the project root the
hook is inspecting**, that the value is `ko` or `en` (anything else falls back to `ko` and
`sage validate` reports it as a configuration failure), and whether the remaining Korean is **quoted
source text** — a fragment read from a file and handed back as evidence is never translated. That is
evidence, not a defect.

Phase 00–06 documents being written in Korean is unrelated to this setting. Document language is
fixed per cycle with `Document-Language:`, and an active cycle does not change with `--lang`.

## Exit 0 without executed verification

`NO_EVIDENCE` means a missing profile or zero commands executed for the selected level. Check the profile and `verification.commands`, prepare required verification and rerun. For partial PASS, inspect executed/skipped scope against the actual requirement IDs. Missing required execution evidence remains `NOT TESTED`; exit 0 cannot replace it. Non-force installs may retain old runners/docs or refuse changed CORE trust, so inspect installed assets and follow the explicit update procedure. Project-owned runners stay preserved. Portable `/` ownership protection on Windows is included from 1.3.8. Old runner bytes at a legacy path may safely remain when ownership proof is insufficient; inspect them before manual cleanup.

## Stopping a review or closing legitimately BLOCKED (1.3.12)

In policy 2, partial lenses, unexplored scope or pending refutation may prevent convergence while reaching the iteration cap. Close with the actual `BLOCKED/BUDGET_ITER` recommendation and completed round count after upgrading both package and project assets. False approval, fabricated caps and damaged receipts remain refused.

When the user decides to stop now, use the explicit command rather than inventing another close reason:

```bash
sage review-loop show
sage review-loop abort --run-id <rl-id> --reason '<actual user stop reason>' --confirmed-by '<confirmer>' --confirm USER_STOPPED
```

This is nonapproval. Missing reason/confirmer/confirmation, terminal runs and damaged history are refused; findings, usage and cumulative caps remain. Do not use `close --reason USER_STOPPED`. When Fast close/abort reports live reviews, stop those runs first and retry Fast termination. A historical Fast that already ended can still have its remaining review explicitly stopped.

On a runtime compatibility refusal, check `sage upgrade --check` and refresh project assets with `sage upgrade --apply`. Follow existing upgrade recovery for conflicts; never delete the audit. Do not operate a stem containing `USER_STOPPED` with older readers. Restore the newer assets before continuing after rollback.

## Compaction recovery points to an old Phase05

Update the package to 1.3.14 or later, then run `sage upgrade --check` and `sage upgrade --apply` to refresh project assets. The updated hook gives a `sage context restore --active-cycle=STEM` command. If recovery stops on damaged packets or ambiguous review history, confirm the completed phase and use `--snapshot PATH` to verify the exact packet. See [recovery steps](context-recovery.en.md).

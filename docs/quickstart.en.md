<!-- sage-doc-source: quickstart.md sha256:79aed4bc61271fd90921be9d9bd4a18854199f17b1427f0f54563987cb77551c -->
# SAGE Quickstart

[한국어](quickstart.md) | [README](../README.en.md)

## 1. Install

SAGE requires Python 3.10+ and Git. The pipx installation with schema validation is recommended.

```bash
pipx install "sage-harness[schema]"
sage --version
```

On Windows, install pipx first with `py -m pip install --user pipx` and `py -m pipx ensurepath`.
Installed hooks run through `sage-hook.exe` and do not require bash.

## 2. Install into a project — pick the path that matches your AI tool

SAGE supports both Claude Code and Codex, but a given project only needs the one you actually use.
If you want both, run each path separately.

**If you use Codex:**

```bash
cd your-project
sage install --host codex --skill-scope project-local
```

`--skill-scope` must be explicit — `project-local` shares Codex CORE skills only within this
repository, `global` shares them across every project on this machine. `sage doctor` reports
duplicate copies.

**If you use Claude Code:**

```bash
cd your-project
sage install --host claude
```

## 3. Author the profile — fill in this project's configuration through conversation

Installing alone makes SAGE check nothing. Project-specific settings — risk tiers, verification
commands — have to be filled in (the profile) before anything actually runs. Run this **inside the
host you just installed for**.

- Claude Code: `/sage-init`
- Codex: `$sage-init`
- Team member joining an already configured repository: `sage-init-local`

The first init separates shared policy in `sage/project-profile.yaml` from Git-ignored machine
capabilities in `sage/project-profile.local.yaml`.

This is where you choose the language SAGE talks to you in. The init conversation asks, and you can
change it later by editing `sage/project-profile.local.yaml`, which Git ignores.

```yaml
interface:
  language: en      # absent means ko
```

For a single run in another language, put the global `--lang` **before** the subcommand:
`sage --lang en doctor`. Language never changes a verdict — the status and exit code stay the same
and only the sentence you read differs. The language Phase 00–06 documents are *written* in is a
separate decision, fixed once when the cycle starts. See the [CLI reference](cli-reference.en.md).

## 4. Generate and validate hooks — turn the profile into runtime files

Filling in the profile does not create hooks by itself. `generate` reads the profile and produces
the runtime files the AI actually reads; `validate` confirms they match.

```bash
# Codex
sage generate --kind hook --write --target codex
# Use --target claude for Claude Code or --target both for both hosts
sage validate --kind all
sage doctor
```

When validation reports STALE (the definition changed but the runtime file has not been regenerated
yet), regenerate the kind named in the output. FAIL indicates a real contract violation such as a
missing file, schema error, or failed execution smoke — resolve the cause first, then retry.

Where `sage doctor` diagnoses the environment in depth, `sage status` answers "can I start working
in this project right now" on a single screen. It is read-only and finishes in one to two seconds,
which makes it the first command to run whenever something blocks you.

```bash
sage status
```

If anything is blocking, each line is followed by `Next:` commands in the order to run them. To find
out why one particular file is blocked, run `sage explain --path <path>` to see that path's risk and
which documents are missing. Neither command changes files or audit records.

Where `status` answers "can I work right now", `sage audit show` answers "what happened". It reads
gate overrides, acceptance waivers, review loops, and Fast Cycle records on one screen.

```bash
sage audit show
```

Each source carries a different integrity guarantee and the screen reports that difference as it is
— some have a hash chain, some only semantic validation, some none at all. A source without
validation is never shown as `valid`. The personal working traces `retro` and `feedback` are
excluded by default and appear only with `--include-local`. This command is read-only too, and does
not even create a lock file.

## 5. Start a delivery cycle — when you actually start writing code

Once you reach this point, SAGE is active as a gate. Real development starts with one of these:

- Full PDCA (plan → deliver → review → completion report): `sage-cycle`
- Profile-enabled compressed L2/L3 delivery (for urgent work): `sage-cycle-fast`
- Author a composite Fast Phase 00: `sage-plan-fast`
- Implement, review, and close Fast delivery: `sage-team-fast`
- Planning only, Phases 00-02: `sage-plan`
- Delivery from Phase 03, Phases 03-06: `sage-team`
- Add or modify a hook/agent/skill/MCP asset: `sage-asset`
- Resolve developer feedback markers: `sage-feedback`

Governed changes require an exact Phase 00 declaration using `Risk Level: L1`, `Risk Level: L2`, or
`Risk Level: L3`, plus the required phase documents — meaning you cannot edit risky code without a
plan first. Phase 06 completion is blocked until Phase 05 review is APPROVED — meaning you cannot
report "done" without a review. Fast Cycle omits physical Phases 01-04 only after embedding their
content and checklists in a composite Phase 00. It writes no plan or audit until Fast level, lens
count, and reason are present.

A new Phase 00 declares `Done-Criteria-Revision: 1` and exactly one `## 5. Done Criteria`, with
concrete outcomes written as `- [ ] ...`. Mark `[x]` only when evidence exists, and use
`[~] ... (N/A: reason)` only for a reasoned exclusion. When criterion text or scope changes, record
the new revision, reason, and affected phases, then rerun those phases and Phase 05 review.

Starting with 1.3.10, valid Phase04 QA preserves state and enters review without another `continue` message. After host automatic compaction, verify saved documents and resume the active workflow. Existing ASK, blocking, approvals and standalone planning confirmation remain ([recovery procedure](context-recovery.en.md)).

## Next

- [CLI reference](cli-reference.md)
- [Profile reference](profile-reference.md)
- [Troubleshooting](troubleshooting.md)

## Planning, QA and verification evidence

Keep the source of each requirement—user instruction, approved contract, repository observation or assumption—through Phase 01 and QA. Derive expected results from approved requirements, rather than copying current output. `sage_harness/verify-changes.sh L2` distinguishes executed and skipped checks; zero executions yield `NO_EVIDENCE` (exit 0). Record an acceptance ID missing required execution evidence as `NOT TESTED`. See the [verification reference](profile-reference.en.md#verification).

If a required L3 check can only run in production or another external environment, see [how to grant an acceptance waiver](cli-reference.en.md#granting-an-acceptance-waiver). From 1.3.13, the command also accepts Korean cycle names and required IDs declared in Fast composites.

## Optional plan-context review (1.3.9)

This optional feature is included starting with 1.3.9. Enable plan_review.enabled under the existing shared profile's pdca mapping to opt actual L2/L3 plans in; the default is OFF. Select standard00/01/02 or Fast composite00 and sources authorized for transmission, then run one fresh process of the same host.

Read FINDINGS/REVIEWED/UNVERIFIED, record human disposition in existing02, and continue ordinary implementation, verification and Phase05. Follow the [CLI reference](cli-reference.en.md#preimplementation-plan-context-review) for exact options and examples.

## Stopping a review (1.3.12)

When the user decides to stop, follow [explicit review cancellation](cross-review.en.md). Record the actual reason and confirmer. Stopping is neither approval nor Phase06 completion. For Fast, stop its live reviews first, then retry Fast cancellation. After upgrading the package, refresh project assets with `sage upgrade --check` and `sage upgrade --apply`.

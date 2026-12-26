<!-- sage-doc-source: context-recovery.md sha256:a580e6faaef90db411a4fa4405a76a3c249a0df7307b94a6917a50b2d8d05ab0 -->
# Cycle continuity and compaction recovery

[한국어](context-recovery.md) · [Documentation index](README.en.md)

Starting with 1.3.10, valid Phase04 QA is followed by state preservation and Phase05 independent
review. Running `/compact` or sending `continue` is no longer a prerequisite for that transition.

1.3.14 fixes checkpoint selection when a cycle retains snapshots from before and after rework. After upgrading the package, inspect each existing project with `sage upgrade --check`. If the only warnings are expected version differences in installed and generated assets, use `sage upgrade --apply --force` to update them. For other blockers, see [upgrade troubleshooting](troubleshooting.en.md).

## Normal flow

1. Start the authorized cycle with `/sage-cycle` or `$sage-cycle`.
2. Record completed results and decisions in phase documents; save boundary snapshots when enabled.
3. After valid QA, enter independent review without waiting for another user message.
4. If the host automatically compacts a long conversation, verify and restore the saved documents
   and resume the workflow that was active.

Claude Code or Codex controls compaction timing. SAGE does not call a compaction API at every
Phase04 boundary or change host automatic-compaction settings. Manual compaction uses the same
recovery conditions.

## Preservation setting and recovery conditions

`context_management.compaction.enabled` in `sage/project-profile.yaml` defaults to `true` and
controls phase snapshots. Turning it off to avoid a wait also affects snapshot support. No new
“disable wait” setting is needed ([profile reference](profile-reference.en.md)).

After compaction, check these sources:

- Identify the active workflow and cycle first. Standalone planning must not become implementation.
- If a snapshot exists, run the hook's `sage context restore --active-cycle=STEM` command and read
  the resulting briefing. The command selects a checkpoint using the current review audit and
  saved phase boundaries, then validates the document, profile and manifest bindings. Use
  `--snapshot PATH` to verify an explicitly selected packet.
- Reread current phase documents, the current overlay catalog and any open review run to decide
  what comes next. `Next-Phase` alone proves neither completion nor authorization.
- Use document-only recovery only when the cycle's snapshot is actually absent. Damage, stale
  content or a read error is not absence; do not delete a packet to bypass validation.

After bound inputs change or a review rework round ends, refresh the snapshot of the last actually
completed boundary before further work. Refreshing does not prove re-QA or review approval.
Compaction after a document edit but before snapshot refresh may stop on a stale check; do not bypass it.
In an already approved cycle, changing only the old review document before a successor review is
recorded can also stop automatic selection.

Confirm authorization to continue and the completed
boundary, then use `--snapshot PATH` to verify a packet bound to the current sources.
Conversation decisions that were never recorded may not be recoverable; write important decisions
to documents promptly.

## Conditions that still stop progress

Ambiguous workflows or cycles, damaged/stale snapshots, verification failures, current catalog
problems, existing `ASK`/`BLOCKED`, and review budget/round caps still require a stop. Preserve
necessary user judgment. Standalone `sage-plan` confirmation before implementation and Phase06
evidence, writeback, retro and completion requirements remain. Compaction grants neither approval
nor Fast conversion. A recovery notice must not start SAGE when the active task was unrelated.

Emitting guidance does not deterministically guarantee model compliance or uninterrupted execution
across all stages. Existing independent gates continue checking.

## Windows considerations

The general CLI and installed hooks retain their existing Windows support scope. The automatic
hint uses the cycle stem as its argument. When providing `--snapshot PATH` explicitly, quote paths
that contain spaces using your shell's rules.

PowerShell 5.1 can decode native output or redirect files as cp949/UTF16. A created file or parent
exit0 does not prove review completion: check the actual reviewer status and original response.
Passing tests in UTF8 mode also differs from passing the default environment's full suite.

See the [development and verification record](plan_docs/06/compact-continuity.md) for observed host
versions, real automatic-compaction counts, Windows fixture corrections and remaining limits.

## Recovery after an explicit review stop (1.3.12)

A valid `BLOCKED/USER_STOPPED` run is terminal history and is excluded from compact live-run candidates. Do not append rounds, decisions or closes to it. To review again, open a new run on the same stem while preserving prior findings, usage and cycle caps. Damaged cancellations are not treated as normal terminals; other live-run ambiguity remains. If Fast is still open, explicitly retry its cancellation after stopping reviews ([ordering](cross-review.en.md)).

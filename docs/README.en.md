<!-- sage-doc-source: README.md sha256:2d60a6a499c7e03e37e1a36226f5cc05506f8ac8267ffbe8ce2bdfbbbfb062b4 -->
# SAGE Documentation

[한국어](README.md) | [Project README](../README.en.md)

Start with the document that matches your task.

| Audience | Start here |
|---|---|
| First-time user | [English quickstart](quickstart.en.md) |
| Developer using the CLI daily | [CLI reference](cli-reference.en.md) |
| Developer separating shared and Git-ignored personal guidance | [Personal overlays and manual migration](cli-reference.en.md#personal-overlays) |
| Developer checking automatic Standard/Fast overlay delivery and limits | [Target-specific context delivery](ARCHITECTURE.en.md#target-specific-overlay-context-delivery) |
| Maintainer configuring project policy | [Profile reference](profile-reference.en.md) |
| Developer who wants to understand Phase 05 review modes and cost | [Cross review](cross-review.en.md) |
| Developer checking cycle continuity and recovery after compaction | [State preservation and recovery](context-recovery.en.md) |
| User resolving installation or runtime errors | [Troubleshooting](troubleshooting.en.md) |
| Contributor changing SAGE internals | [Architecture](ARCHITECTURE.en.md) |
| Developer locating generated artifacts and deciding what to commit | [Artifacts](ARTIFACTS.en.md) |
| Maintainer deciding whether a release is possible | [Release readiness](release-readiness.en.md) |

## Harness Specifications

`docs/sage_harness/` is the source of truth for installed hook, agent, skill, and MCP specs plus the
manifest. These files are consumed by the engine and generator. Structural changes must be followed
by `sage generate` and `sage validate`.

## Agent Framework

The engine sources these protocols from `templates/core/framework/docs/agent/`. `sage install`
deploys them to `docs/agent/` in the target repository. Put project policy in
`sage/project-profile.yaml` and project-owned governance documents instead of editing installed
framework renders.

## Development Evidence

The [planning and verification index](plan_docs/README.md) distinguishes approval of the overlay-only
candidate, the Issue #36 integration candidate and the follow-up recovery candidate. Platform tests, current-PR CI, independent review,
and release approval require separate evidence.

## 1.3.8 requirements and verification evidence

See the [cycle records](plan_docs/README.md) for the focused Q00 adoption, Windows runner ownership fix, verification scope and residuals. This adds no agent runtime, database or automatic repair loop.

## 1.3.9: plan-context review

An optional fresh-context comparison of plans with explicit sources before implementation. See [CLI usage](cli-reference.en.md#preimplementation-plan-context-review), [shared settings](profile-reference.en.md), and [completion evidence](plan_docs/06/egm-plan-review.md). It defaults OFF and does not replace independent Phase05 review. Available in 1.3.9.

## 1.3.10: continuity and compaction recovery

Normal Phase04→05 no longer waits for another message. After host compaction, verify existing documents and snapshots to resume the active workflow. Read [usage](context-recovery.en.md) separately from [platform evidence and remaining limits](plan_docs/06/compact-continuity.md).

## 1.3.11: final Critical P2 decisions

Keep Critical P2 automatic fixes forbidden while continuing P0/P1 rework, one complete confirmation round and a single final decision on unresolved findings. See [review flow](cross-review.en.md), [shared policy](profile-reference.en.md), [progress and final-decision CLI](cli-reference.en.md), and [completion evidence](plan_docs/06/critical-p2-final-review.md).

## 1.3.12: review closure and user stops

Close with a legitimate recommended `BLOCKED/BUDGET_ITER`, or explicitly stop without approval using `USER_STOPPED`. See [usage and Fast ordering](cross-review.en.md), [recovery](troubleshooting.en.md), and [platform evidence](plan_docs/06/review-termination-abort.md). Upgrade the package and project assets together.

## 1.3.14 checkpoint recovery after compaction and rework

When a cycle retains checkpoints from before and after rework, recovery selects a boundary supported by the current documents and review history. See [recovery and upgrade steps](context-recovery.en.md) and the [verification record](plan_docs/06/compact-reentry-snapshot-selection.md).

## 1.3.13 acceptance waivers for Korean cycle names and Fast composites

See the [CLI example](cli-reference.en.md#granting-an-acceptance-waiver), [grant troubleshooting](troubleshooting.en.md#grant-fails-for-a-korean-cycle-name-or-fast-composite), and [macOS and Windows test results](plan_docs/04/acceptance-waiver-grant.md).

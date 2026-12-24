<!-- sage-doc-source: release-readiness.md sha256:d4eb91f02095db775e6a8f98ff9b7ceeb774b8ea9b80af4768acc54f3f7e1fd8 -->
# Release readiness

This document records **how readiness is decided**, not what it currently is. The current answer
changes every cycle, and a value written into a document becomes false the moment it changes. Run
`python3 scripts/ci/publish_preflight.py` on POSIX or `py -3 scripts/ci/publish_preflight.py` on
Windows for the present state.

The Korean authoring source is [release-readiness.md](release-readiness.md).

## Readiness has exactly two values

| Status | Meaning |
|---|---|
| `NOT READY` | An unresolved P0/P1 exists, or the evidence disagrees with itself |
| `READY_FOR_USER_RELEASE_DECISION` | The evidence agrees and independent review is complete. **Whether to release is the user's call** |

`RELEASED` is deliberately absent. Tooling reports whether a release is possible; performing it is a
human decision. A checking tool that crosses that line removes the approval step entirely.

## Release-note authoring policy

All new release notes must be written in Korean. Product names, commands and configuration keys may retain their original spelling. The 1.3.9 EGM notes covered only preimplementation plan-context review and excluded the operational change that split regular CI from manual pre-release macOS checks. Determine subsequent release-note scope from each change's user impact. This omission does not remove code or verification. Historical entries are not translated retroactively.

Before pushing a tag, finalize the Korean body from CHANGELOG and place it in a GitHub Release draft so English PR titles and CI entries do not enter through generated notes. The current publishing workflow preserves an existing body but does not publish a draft automatically. After confirming successful PyPI publication, explicitly publish that draft and verify its body matches the approved Korean notes. Do not publish automatically generated notes unchanged; preparing notes does not authorize a release.

## What blocks a release

Every check in `publish_preflight.py` is independent and all of them run. Stopping at the first
failure means the second problem is only discovered on the next run, so preparation advances one
item at a time.

| Check | Why it blocks |
|---|---|
| `tag-version` | If the tag and `__version__` disagree, what the user installs is not what the tag points at |
| `version` | Publishing a placeholder such as `0.0.0` cannot be undone |
| `pyproject-version` | If `pyproject.toml` and `__version__` disagree, the version on PyPI is not what `sage --version` reports |
| `catalog` | A key present on only one side falls through to a runtime fallback, so users discover the gap instead of the build |
| `localization-debt` | Even at inventory zero, remaining leaks are counted separately. Having recorded the debt on a list is not grounds to ship |
| `docs-pair` | Releasing with only one language updated lets the two documents drift apart |
| `inventory` | The inventory must match the code and contain zero user-visible literals pending catalog migration. A current list is not completion |
| `upgrade` | A real v0.9.84 consumer must receive each new managed CORE file and its receipt together. Command and test registration alone are insufficient |
| `mutation` | Uncommitted tracked changes invalidate the evidence subject; user authorization is checked separately |
| Windows desktop evidence | `publish_preflight` does not count this for you. Without a record of a real run on that SKU, automatic removal is unverified and the documented support scope diverges from the verified scope |

`publish` cannot be undone. PyPI will not accept the same version twice, and a tag has already
spread to other clones. So this check asks not "does it build" but **"does the artifact claim the
same thing the repository claims"**.


## Verification scope for the 1.3.11 Critical P2 change

New blocking runs continue P0/P1 rework and one complete confirmation round before asking for final Critical P2 decisions. Automatic fixes remain forbidden; active origins, evidence, final-snapshot binding, legacy behavior and caps are preserved. The [completion record](plan_docs/06/critical-p2-final-review.md) distinguishes product regressions, focused Windows checks, the Windows Claude P1 flow and the Codex critical-only live-model observation. Keep prior evidence for unchanged payloads separate from CI and package-supply checks of the release commit; release preparation does not require repeating completed model scenarios or the full Windows regression.

## Platform contract

A successful PR CI run proves that commit passed its automated checks; it does not replace
independent L3 review or release approval. The engine checkout's own `validate` is not approval
authority. Build a separate wheel and install it in a fresh consumer to check bundle integrity and
CLI product behavior. See the [verification index](plan_docs/README.md) for the overlay/Issue #36
integration and follow-up recovery candidates' platform evidence and limits, and compare CI against the PR's current commit.

`scripts/ci/platform_smoke.py` verifies the same items on Linux, macOS and Windows 11 desktop. The
two POSIX platforms run in the hosted matrix on every PR; Windows runs in the **self-hosted job**
described below.

- Installation
- Korean and English help produce different screens
- The local profile's language setting actually changes the screen
- The cycle document language is declared and the marker is written into Phase 00
- `validate` reaches a decision with a documented exit code
- The hook entry point is reported
- `PYTHONIOENCODING=ascii` does not raise `UnicodeEncodeError`
- A project hook adapter registered on the new or old layout points at the real hook tree with `/` separators

The script **does not use bash**. Whether things work without bash is precisely what is under test,
so a checking tool that requires bash would leave that environment permanently unverified.

A failing platform stays a failure, never a skip. A silent skip counts as a pass and ships a release
with one platform unverified.

## Regular CI and pre-release macOS checks

Regular PR/main uninstall CI covers four combinations: Ubuntu Python3.10/3.11/3.12 and macOS Python3.12. The macOS3.10/3.11 tests remain in the two manual combinations in `.github/workflows/macos-compat.yml`. Hook regressions, packaging, platform smoke, publish preflight and Windows approval conditions remain. Fewer runner requests do not guarantee GitHub macOS capacity.

After the workflow reaches main, open Actions → **macOS compatibility (release precheck)** → **Run workflow** and supply the release candidate's full 40-character lowercase commit SHA. Both Python versions sequentially run the existing uninstall smoke/race/core checks, after input validation and checkout identity verification. Branch/tag names and short SHAs are rejected. A maintainer with repository write access runs it; the workflow token has only `contents: read`.

Before release, verify regular CI and both manual checks succeeded for the same candidate commit, then tag that commit. This workflow does not publish, and the existing publish workflow does not automatically inspect these results as a new blocking gate. The new button is unavailable until the workflow reaches main. Local script verification is not a successful GitHub-hosted execution.

## Hosted runners cannot produce the Windows evidence

GitHub-hosted `windows-latest` is really **Windows Server 2025**. Green there is valid backend
regression evidence but **not desktop SKU evidence.**

**The logs now do tell them apart.** The capability report, smoke, race smoke, and core checks each
print edition, build, product type, filesystem, and process bitness. Windows was still removed from
the hosted matrix, for a different reason: reading those values stays a **human step**. The green
itself looks identical on both SKUs, and the distinction only holds if someone goes back to the
summary line. In this cycle a Server runner's green was nearly read as desktop evidence, and what
prevented it was a comment.

So rather than requiring people to read correctly every time, **the place where an out-of-scope
runner could be read as desktop evidence was removed outright.** Inside CI, the one place that
produces this evidence is the `windows11_uninstall` self-hosted job.

| Item | Value |
|---|---|
| Runner | `[self-hosted, windows, x64, win11, sage-uninstall]` |
| Runs when | a `run-win11-uninstall` label is **added** (`labeled`) to a same-repository PR |
| Never runs on | fork PRs, `synchronize`, `opened`, `reopened`, push |
| Gate before anything native | `windows_capability_report.py --require-product-support` |
| Steps | rename probe, capability report, platform smoke (3.12), uninstall smoke, race smoke, core checks (py 3.10, 3.11, 3.12) |

The label is an **approval event, not a state**. A standing label does not carry approval to a new
commit, so verifying the next commit means removing the label and adding it again. Checkout is
pinned to `head.sha` and the evidence step compares the actual tree against it, so **evidence and
commit are bound one to one**.

The removal checks run under `SAGE_UNINSTALL_REQUIRE_PRODUCT_SUPPORT=1`. One policy refusal, zero
real removals, or any of the three scopes not actually running is a non-zero exit — substituting
refusal-contract assertions for real removal is **itself a failure**. If that substitution were
allowed, the job could report evidence without ever having removed anything.

**The evidence is a record of a real run on that SKU.** The required items are edition, build,
product type, filesystem, process bitness, real removal count, policy refusal count, and the commit
under verification; this job is the place that makes such a record **repeatable**. A directly
recorded run on a Windows 11 desktop counts as the same evidence when it records the same items and
the same commit — what cannot be substituted is the SKU, not the way it was run. Without a record of
either kind, automatic removal on that platform is unverified.

> **Current state (as of 1.3.4).** This job has **never run** because no runner is registered for the
> repository — every PR shows it as `skipped`, which makes the whole CI look green. **That green means
> "Windows was not run", not "passed on Windows".** The Windows evidence for 1.0.0 and 1.1.1 is a
> record of running the same scripts directly on a Windows 11 desktop over SSH. 1.2.0 ran the Phase 05
> reviewer process paths the same way (child termination on timeout, timeout for a reviewer that does
> not read its input, UTF-8 I/O, and the real claude/codex control flags). 1.3.0 ran the new suites for
> review round sidecar storage, path confinement (including symlinks), the compaction re-entry context and
> blocking convergence the same way on 3.10, 3.11 and 3.12. Some existing suites run alongside them
> (`test_vault`, `test_generate`, `test_ci_authority`, `test_pre_implementation_gate` and others, 23 tests)
> fail with the same lines on the commit before the change; they are pre-existing Windows failures left as
> follow-up work. 1.3.1 ran 14 suites — including the Fast composite residual approval and lens receipts,
> and `generate --from-drafts` (no-clobber publish, rollback, lock) — on 3.10, 3.11 and 3.12 side by side
> with the 1.3.0 source; no test failed only on 1.3.1 (the 22 failures per version also fail on 1.3.0 and
> are pre-existing Windows failures). Tests that create links are skipped on Windows. 1.3.2 (session risk declaration
> scope) shipped **without a Windows run**; that run was made in 1.3.3. 1.3.3 fed claude and codex input
> straight into the installed `sage-hook` and confirmed the confirmed-outside exemption on another drive (the 1.3.2 part)
> and the path warning for a short-name root, and ran the new tests on 3.10, 3.11 and 3.12. At the same time the full set
> of regression test files (110) was run on Windows for the first time. The first count, 933 of 3,699, was inflated by
> mixing an administrator SSH run with forced output encoding; under real-use conditions (normal rights, a fresh temp
> folder, no forced encoding) main fails 592 — mostly portability problems where tests assume bash, symlink privilege
> or UTF-8 output. The two product defects found there (install lock folder permissions, Windows context snapshot) are
> fixed in 1.3.4; test portability is tracked in a separate issue (#28). 1.3.4 ran install, generate, upgrade and
> uninstall plus context snapshot and restore side by side with 1.3.3 through the Task Scheduler — normal rights, no forced
> encoding, with the administrator-created 1.3.3 lock folder still present — and no test in the five related files failed
> only on 1.3.4. The uninstall backup residue seen there (also in 1.3.3) is tracked as #30. **Windows is verified by a manual run over SSH** (the Windows PC is not always on,
> so no self-hosted runner is registered). Before a release that touches paths, file I/O, encoding, subprocesses, the hook
> entry point or install/upgrade/uninstall, someone has to make that run.

## Building a release candidate

Change experimental versions only in a temporary source copy. For an actual release, after user authorization,
update and commit `pyproject.toml`, `sage/__init__.py` and `templates/project-profile.yaml` together.
Leaving an experimental stamp in the repository makes later checks treat it as the real version.

```bash
# Build a candidate without touching the repository
git archive HEAD | (mkdir -p /tmp/sage-candidate && tar -x -C /tmp/sage-candidate)
# Change the version and build only inside /tmp/sage-candidate
```

The `mutation` check in `publish_preflight.py` blocks uncommitted changes. It does not decide whether the user authorized the release.

## Downgrade

There is no automatic downgrade. Restore from the backup left by `sage upgrade --apply`. The report
is at `.sage/upgrades/<run-id>.json` and Git does not track it.

The reverting procedure is deliberately not built into the tool: safely rolling back sometimes
requires reverting files that upgrade does not own. Deciding what to revert belongs to whoever knows
that project's state.

## Interpreting 1.3.8 evidence

The [Q00 completion record](plan_docs/06/q00-evidence-adoption.md) separates full macOS regression from targeted Windows 11 checks. Runner, installation and ownership checks on Python 3.10/3.11/3.12 are not full Windows regression or a new comprehensive uninstall certification. A skipped Windows self-hosted PR job is not device PASS. Verify release and PyPI publication separately through the tag workflow and public artifacts.

## 1.3.9 EGM publication history

The optional plan-context review [development cycle](plan_docs/06/egm-plan-review.md) is closed with E01-E12 and independent Phase05 evidence. It was not included in 1.3.8 and was [published in 1.3.9](https://github.com/SeJonJ/SAGE/releases/tag/v1.3.9). Keep development review inputs separate from the release commit. Before tagging, reconcile documentation, package, CI and manual macOS evidence for that commit; confirm actual publication separately on GitHub Release and PyPI.

## 1.3.10 continuity and compaction recovery candidate

The [verification record](plan_docs/06/compact-continuity.md) separates development evidence for normal Phase04→05 without a wait and recovery of the active workflow after compaction. Real macOS/Windows model observations cover bounded fixtures, not full00–06/Fast or full Windows regression. A Windows toy review APPROVED is not engine/release approval. Reconcile regular CI and manual macOS checks for the final commit, independent wheel consumers and user release authorization before tagging and publication.

## Verification scope for 1.3.12 termination and cancellation

The [completion record](plan_docs/06/review-termination-abort.md) separates full macOS regression, selected Linux tests, and Windows 11 Python3.10/3.11/3.12 process-lock, CLI and both-host installed-candidate checks. This is neither the full Windows suite nor a deliberately failed live-model review. Bind release version/documentation changes separately from the implementation candidate, then check final-commit CI, manual macOS compatibility, a fresh wheel and public artifacts. Do not report old runtime model scenarios as newly executed.

## Verification scope for 1.3.13 acceptance waiver grants

[Phase 04](plan_docs/04/acceptance-waiver-grant.md) records grant, list, and installed hook checks for isolated candidates on macOS and Windows 11, along with a pre-existing Windows limitation in the Fast conversion tests. The host hooks received test inputs. Verify the final package using the published files' hashes and a fresh installation.

## Verification scope for 1.3.14 compaction recovery

Installed candidates on macOS and Windows 11 covered rework, open reviews, recently closed reviews, and valid later checkpoints for [#54](https://github.com/SeJonJ/SAGE/issues/54). [Phase 04](plan_docs/04/compact-reentry-snapshot-selection.md) distinguishes native compaction, synthetic hook input, and regression coverage. See the [completion record](plan_docs/06/compact-reentry-snapshot-selection.md) for independent code review and release verification references.

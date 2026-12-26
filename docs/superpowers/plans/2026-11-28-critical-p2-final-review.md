# Phase05 Critical P2 최종 일괄 판단 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. 사용자 승인으로 구현 실행을 시작한다.

**Goal:** Critical P2 자동 수정 금지를 유지하고 중간 대기 대신 P0/P1 해결 후 확인 검토와 최종 미해결 일괄 판단을 제공한다.

**Architecture:** 기존 loop_audit의 공통 판정과 review_rounds의 sidecar·audit receipt를 보완한다. 새 blocking run만 내부 정책 version 2를 사용하고 legacy/all/전 P2 차단 의미는 유지한다. CLI·잠금 안 쓰기·복구·승인 소비자가 동일 활성 목록과 판정을 읽는다.

**Tech Stack:** 기존 Python 3.10+ 코드, unittest, PyYAML, audit JSONL, 기존 CORE Markdown. 새 라이브러리/DB/데몬 없음.

**Spec:** `docs/superpowers/specs/2026-11-28-critical-p2-final-review-design.md` (위키 정본의 인계 snapshot). 영구 정본은 `SAGE - Phase05 Critical P2 최종 일괄 판단 설계 (26.11.28)`이다. 구현 전에 최신 위키와 지문을 비교한다.

**Issue:** https://github.com/SeJonJ/SAGE/issues/48

## 전체 제약

- 기준 SHA: `51259cb7bd57f0d3ee7f5b950c4e355db53ceb6e`. branch: `fix/critical-p2-final-review`.
- Critical P2 자동 수정 금지. 최종 결정 전 APPROVED·Phase06·merge/release 금지.
- Critical-only 후속 확인 1회·최종 일괄 판단은 사용자 개발 시작 지시로 확정됐다. 정본 revision 5를 따른다.
- 토큰·run/cycle 상한·Fast 하한·Done Criteria·acceptance·severity_block 유지.
- 엔진 자체 SAGE profile/hook/review-loop를 이 변경의 통과·승인 권위로 사용하지 않는다. fixture의 SAGE CLI 실행은 제품 동작 시험으로만 허용한다.
- 기존 신규 finding의 REFUTE 일반 정책을 전체 변경하지 않는다. Critical 이력의 기각/재분류만 명시 근거·엄격 과반을 요구한다.
- 사용자 전역 설치본과 다른 worktree는 편집하지 않는다. 제품 fixture·환경·증거는 지정 worktree 부모 아래에 둔다.
- 제품 코드 구현·테스트·QA·독립 검토는 승인됐다. commit/push/PR/merge/release는 별도 사용자 지시를 따른다.

## Review Focus

1. 빈 최신 round/counts-only가 이전 Critical을 숨기는 입력: Task 2의 누락 검증이 0건 조기 수렴보다 먼저 실행돼야 한다.
2. 같은 iteration/F1·다른 run·변경된 claim: Task 2와 3이 origin 및 최종 round_hash로 구분한다.
3. 최종 확인 도중 새로운 P0/P1 또는 새 Critical: Task 1의 복귀/최종 목록 포함 정책을 분리한다.
4. 확인 전에 cap/token/architecture 도달: Task 1과 3에서 partial 목록 보존·BLOCKED 종료·무연장 경계를 검증한다.
5. sidecar가 없는 승인 소비자와 compact 이후 재개: Task 4가 audit receipt만으로 같은 판정인지 검증한다.

---

## Task 1: 신규 정책과 Critical-only 종료

**Files:**
- Modify: `scripts/sage_harness/hooks/runtime/loop_audit.py`
- Modify: `sage/commands/review_loop.py`
- Test: `scripts/sage_harness/hooks/tests/test_review_blocking_convergence.py`
- Test: `scripts/sage_harness/hooks/tests/test_review_cycle_rules.py`

**Interfaces:**
- Consumes: 기존 `loop_verdict(records, run_id, cfg, risk)`, `run_policy(records, run_id)`, `open_loop(...)`.
- Produces: `loop_open.critical_p2_policy_version=2` (신규 blocking run). `run_policy`에 유효 내부 version을 반환하고 부재는 legacy로 읽는다. 기존 NEXT 어휘 CONTINUE/ASK/STOP 유지.
- `critical_confirmation` receipt의 기준 round_hash와 coverage를 읽어 최종 ASK를 판단한다. receipt 구체 생성은 Task 2가 소유한다.

- [x] `test_critical_pending_does_not_interrupt_p0_p1_rework`: Critical+A P1 존재 시 CONTINUE, 다음 round 기록 성공.
- [x] `test_critical_only_gets_one_followup_before_final_ask`: P0/P1=0의 기준 round 뒤 확인 1회 전 CONTINUE, 완결 확인 뒤 ASK CRITICAL_P2.
- [x] `test_confirmation_finding_p1_returns_to_rework`: 확인 중 새 P1이면 ASK가 아니라 재작업, 이후 새 확인 구간.
- [x] `test_new_critical_in_confirmation_is_reported_without_unbounded_extension`: 새 C를 최종 목록에 포함하되 반복을 자동 추가하지 않음.
- [x] `test_confirmation_does_not_waive_caps_or_fast_minimum`: run/cycle/token/architecture/Fast 최소 충돌을 정본 4.3절대로 판정.
- [x] 신규 테스트가 현행 코드에서 의도한 이유로 실패함을 확인하고 정책 version·공통 판정·CLI precheck를 함께 구현한다. Task 2 receipt 없이 승인되는 임시 경로는 남기지 않는다.
- [x] legacy 즉시 ASK, all 768조합 비교, 전 P2 차단 기존 회귀를 유지한다.

## Task 2: 활성 Critical 이월과 명시적 재판정

**Files:**
- Modify: `scripts/sage_harness/hooks/runtime/review_rounds.py`
- Modify: `scripts/sage_harness/hooks/runtime/loop_audit.py`
- Modify: `sage/commands/review_loop.py`
- Test: `scripts/sage_harness/hooks/tests/test_review_blocking_convergence.py`
- Test: `scripts/sage_harness/hooks/tests/test_review_cycle_rules.py`

**Interfaces:**
- Consumes: 원 origin=(cycle_stem, origin_run_id, origin_sidecar_sha256, origin_finding_id, original_claim_sha256), 기존 `derive(doc)`, `policy_issues(doc, policy)`.
- Produces: 선택 finding `critical_review={origin, classification_votes?, reason?, resolution?}`. classification vote는 고유 refuter, critical/noncritical/uncertain, 비어 있지 않은 reason.
- Produces: round `receipt.critical_inventory`(활성 집합과 이번 terminal 전이), `receipt.critical_confirmation`(기존 baseline round_hash, origin별 확인 결과, 미탐색/미결/누락 수).
- 기존 `critical_findings`는 현재 활성 inventory의 projection으로 유지. 기존 `found/survived/accepted/arch/survived_by_severity`는 sidecar 전체 항목에서 산출한다.
- 새 순수 helper(이름은 기존 모듈 관례에 맞춰 구현)는 prior audit + normalized doc + source sidecar digest를 입력으로 inventory/confirmation 또는 검증 오류를 반환한다. helper를 별도 subsystem으로 분리하지 않는다.

- [x] `test_two_criticals_then_refute_one_reports_one`: R1 A/B → R2 A refuted/B survived → 활성 B만, A 근거 이력 보존.
- [x] `test_missing_carried_critical_is_refused_even_when_latest_is_empty`: R2 누락/빈 findings/counts-only 모두 A 삭제·0건 승인 불가.
- [x] `test_critical_reclassification_needs_distinct_majority_with_evidence`: 엄격 과반 noncritical이면 일반 P2 유지, 동률/uncertain/중복 refuter/근거 없음이면 Critical 제외 불가.
- [x] `test_origin_prevents_cross_run_id_and_changed_claim_confusion`: 같은 F1/iteration의 다른 원문·run·cycle을 섞으면 거부.
- [x] `test_confirmation_accounts_for_refuted_baseline_origins`: baseline의 A가 기각돼도 확인 결과 coverage에 남아야 완료.
- [x] `test_survived_zero_cannot_bypass_inventory_check`: 신규 정책은 inventory 검산 이전 0건 조기 반환 불가.
- [x] legacy optional 필드 부재의 normalized bytes·해시·판정을 바꾸지 않는 테스트를 먼저 고정한다.
- [x] sidecar/receipt 도출·CLI 기록·잠금 안 prior 상태 검산·ledger projection을 구현하고 1MiB/500건 제한을 유지한다. 현재 record_hash를 자기 receipt origin에 넣지 않는다.

## Task 3: 최종 결정·상한 종료·재검증 결속

**Files:**
- Modify: `scripts/sage_harness/hooks/runtime/loop_audit.py`
- Modify: `sage/commands/review_loop.py`
- Test: `scripts/sage_harness/hooks/tests/test_review_early_close.py`
- Test: `scripts/sage_harness/hooks/tests/test_review_blocking_convergence.py`

**Interfaces:**
- Consumes: Task 1 최종 ASK 상태, Task 2 current inventory/origin 및 기존 `record_decision`의 round_hash/claim_sha256.
- Produces: 기존 decide --finding 단위의 최종 snapshot 결정. 원 사용자 문구·origin·승인 범위를 이월한다. 새 bulk CLI 없음.
- 신규 정책의 BLOCKED BUDGET_ITER/CYCLE_CAP close는 pending 목록과 미완료 확인 범위를 보존한다. legacy close guard는 그대로 둔다.

- [x] `test_final_ask_shows_only_active_criticals_and_terminal_history`: 최종 1건·기각/재분류 이력·미검증 범위 표시.
- [x] `test_partial_final_decision_leaves_remaining_pending`: 2건 중 1건만 결정하면 미결 1건 유지. 임의 round/승인 금지.
- [x] `test_stale_final_decision_and_round_close_races_are_refused`: 다른 round/claim에 답변 재사용, 결정-기록 경쟁을 CLI/잠금 양쪽에서 거부.
- [x] `test_fix_authorization_is_not_resolution_and_exact_authority_carries`: fix 뒤 생존은 미해결, 동일 사용자 권한만 정확한 origin/영향 조건에 이월.
- [x] `test_cap_blocked_close_preserves_unreviewed_criticals`: 확인 전 cap으로 닫아도 미해결 목록 보존, APPROVED/자동 연장 불가.
- [x] 기존 early completion·잔여 승인·Done Criteria·acceptance·보증 저하 표기 회귀를 실행한다.

## Task 4: 호스트 안내·복구·배포 후보 통합 검증

**Files:**
- Modify: `templates/core/skills/sage-review.md`
- Modify: `templates/core/framework/.claude/skills/sage-review/SKILL.md`
- Modify: `templates/core/framework/docs/agent/review-protocol.md`
- Modify: `templates/project-profile.yaml`, `docs/profile-reference.md`, `docs/profile-reference.en.md`
- Modify only if needed: `scripts/sage_harness/hooks/runtime/compact_reentry.py`, runtime/CLI i18n ko/en, `sage/ci_authority.py`, report/Fast 소비자.
- Test: review suites + `test_compact_reentry.py`, CI/Fast/locale/standalone 및 설치 후보 회귀.

**Interfaces:**
- Consumes: Task 1~3 공통 판정·audit receipt·최종 결정. 호스트별 판정 사본을 만들지 않는다.
- Produces: 두 호스트에 같은 Critical 자동 수정 금지·활성 재검토·최종 ASK 안내, hash가 맞는 receipt 기반 복구/승인.

- [x] FIND 신규 dedup과 활성 Critical 재검토를 분리하고 기존 refuters 회수/렌즈 정책을 유지한다.
- [x] `test_compact_continues_intermediate_critical_review_and_preserves_final_ask`: 중간은 계속, 최종은 판단 대기, 중복 run 없음.
- [x] `test_audit_only_consumers_match_runtime_inventory_verdict`: 원 sidecar 없이도 감사 receipt 판정 일치, malformed/unknown version은 통과 불가.
- [x] 신규 wheel을 격리 consumer에 설치해 CLI/runtime/양 호스트 CORE 계약을 비교한다. 사용자의 전역 설치본을 덮어쓰지 않는다.
- [x] 관련 회귀·Python3.10 문법·KO/EN·플랫폼 계약을 확인한다. Windows 실기와 실제 모델 실행은 별도 증거로 기록한다.
- [x] 실제 호스트 probe가 가능할 때만 무입력 R1→R2→최종 ASK 및 Critical 코드 무편집을 관측한다. 비용·실행 권한이 불명확하면 실행하지 않고 NOT_TESTED로 보고한다.
- [x] 독립 구현 리뷰와 결과 보고를 별도로 남기고 사용자에게 실제 검증 범위를 설명한다. 이번 자체 설계 리뷰 2회를 구현 승인으로 재사용하지 않는다.

## 재현 가능한 기존 기준선

MacBook Pro에서 `DEVELOPMENT-HANDOFF.md`가 지정한 Python3.11·TMPDIR로 실행한다. 준비 증거 폴더의 `run-baseline.py`, `baseline.log`, `baseline-result.json`, `environment.json`을 확인한다. 기준선 통과는 v1.3.10의 기존 동작 확인이며 신규 기능 통과가 아니다.

새 구현의 첫 재현 테스트는 기존 즉시 ASK/round 거부가 아니라 위 AC02의 원하는 2→1 흐름으로 작성한다. legacy 회귀는 version 부재 fixture로 고정한다.

## 실행 결과 연결

체크된 테스트명은 계획 시나리오의 식별자다. 실제 테스트 메서드·독립 재현·설치 증거는 동일 stem 04 및 E/qa-final6/report.md의 AC01~16 매핑을 따른다. source6제품23파일 SHA a54ffff83bf713caa5cd6c39ce9e163be497d2ba7150d85273d4b371be00e303, core43 PASS, 전체4280 cases(14skip)/118groups/exit0, wheel/양host PASS. 실모델·Windows는 NOT_TESTED이고 사용자 설치/통합/배포는 수행하지 않았다. 마지막 독립 code-review 판정은 동일 stem05에 별도 기록한다.

수정확인 resolution={change,verification}와 terminal 과거 확인증거 재사용은 최종 구현의 구체화다. exact fix권한·검증과반·현재활성누락 방어를 유지하며 source6의 독립 R1 재검증으로 고착 해소를 확인했다.

## 현재 추가 검증 — 2026-11-29

Windows11의Python3.10/3.11/3.12 선별 검증 완료: 신규Critical258 PASS/skip0, 최종유효1353cases(1346PASS/7skip). 시험준비2곳만YAML경로직렬화·LFbyte작성으로보완했고제품runtime/CORE/정책은source6와동일하다. source7제품24 SHA fac12a6462a03ffefa2c20a712c644f2545e0d23d33b9bbec14bbb300608ddaf, wheel7SHA d11140e7833fe5cd95d6204646119546e37ad61bda072db026fe8d8d8e7a9e94.

Mac영향100/Windows영향300/설치후보검증·추가독립검토PASS. 상세는동일stem04/06의11월29일부록·형제evidence/windows-20261129-001017/report.md를따른다.

상단source6/WindowsNOT_TESTED는11월28일완료당시기록이다. 최신미커밋인수후보는source7이며기존candidate.patch는역사로두고 candidate-with-windows.patch 및 windows-final-delivery.json을사용한다. 전체Windows회귀·실모델/hostcompaction·GitHubCI/통합/릴리즈/사용자전역설치는여전히미실행이다.

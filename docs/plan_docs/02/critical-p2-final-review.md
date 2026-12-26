# Phase05 Critical P2 최종 일괄 판단 — 설계와 소유권

Cycle-Stem: critical-p2-final-review
Document-Language: ko
Done-Criteria-Revision: 1
Status: VERIFIED_LOCAL_SCOPE

## 1. 설계 원칙과 연결점

기존 3모듈의 책임을 유지한다. `review_rounds`가 normalized sidecar와 prior audit에서 활성 지적/확인 receipt를 도출하고, `loop_audit`가 그 receipt로 하나의 결정론적 판정을 제공한다. CLI는 입력·표시·감사 쓰기를 연결한다. compact/reentry·감사-only CI/06·Fast 소비자는 공통 판정과 영수증을 재사용하며 호스트별 판정 사본을 만들지 않는다.

새 DB·스케줄러·일반 lifecycle 프레임워크·새 profile 옵션·bulk decide 명령은 없다. product fixture 안에서 SAGE CLI를 호출하는 것과 이 엔진 개발의 승인 권위로 호출하는 것은 구분한다. 이 사이클 자체에는 consumer profile·loop audit를 개설하지 않는다.

## 2. 정책 선택과 호환

- 신규 blocking CLI open에 `critical_p2_policy_version: 2`를 top-level로 기록한다. 값은 run 전체에서 고정한다.
- `open_loop`의 추가 선택 인자는 버전 부재를 허용한다. direct runtime과 이미 기록된 버전 부재 run은 legacy 즉시 ASK를 유지한다. 신규 CLI만 정책2를 명시한다.
- unknown version은 신규 코드를 통해 진행하지 못하게 진단한다. 구 runtime이 새 필드를 반드시 거부한다는 보장은 하지 않는다. 설치 후보의 runtime/CLI/CORE 일치를 검증한다.
- `all` 및 P2 전체 `severity_block`의 기존 의미와 옛 감사 bytes/hash는 바꾸지 않는다.
- legacy 전용 CLI 테스트가 새 open으로 바뀌는 문제는 테스트 fixture가 버전 부재 run을 명시 생성하도록 보완한다. 신규 default 정책은 새 회귀가 별도로 다룬다.

## 3. 라운드 상태와 종료 우선순위

설명용 상태는 기존 `NEXT: CONTINUE|ASK|STOP` 출력에 매핑한다. 별도 Phase05 status enum을 만들지 않는다.

| 조건 | 행동 |
|---|---|
| P0/P1 또는 다른 자동수정 차단 지적이 남음 | 기존 REWORK/검증, Critical은 이월·반박만. Critical 때문에 중간 ASK 금지 |
| 다른 차단 지적이 0이고 미결 Critical만 남은 완전한 round | 이 round를 확인 기준으로 삼고 NEXT CONTINUE |
| 그 뒤 완전한 확인 round 1회, 다른 차단 0 | Critical이 남으면 최종 ASK CRITICAL_P2. 전부 해소됐으면 기존 수렴 후보 |
| 확인 중 새 P0/P1 또는 다른 차단 발견 | REWORK로 복귀. 다시 완전한 critical-only round부터 확인 구간을 셈 |
| 확인 중 새 Critical만 발견 | 당해 FIND/REFUTE를 마치고 최종 목록에 추가. Critical 신규만으로 확인 구간 재시작 금지 |
| Fast minimum 미충족 | 기존 최소치를 만족하도록 검토하되 예산·상한은 면제하지 않음 |
| 최종 ASK에서 미결이 남음 | 임의 다음 round와 APPROVED 거부. 사용자 처분을 기다림 |

우선순위는 다음과 같다.
1. 아키텍처·토큰·무결성·필수 증거 실패는 기존 STOP/오류. Critical은 partial 목록으로 보고한다.
2. 확인 전 run/cycle 상한이면 추가 round를 쓰지 않는다. 기존 상한 결정을 유지하며 pending 목록과 확인 미완료를 보존한다. 신규 정책에서는 `BLOCKED BUDGET_ITER`/`BLOCKED CYCLE_CAP` close를 허용한다.
3. 확인 완료·Fast 최소 충족·미결 critical이면 최종 ASK. 같은 시점 cycle cap이면 처분 후 추가 수정에 필요한 연장 조건도 함께 표시한다.
4. 다른 차단 지적은 기존 REWORK/상한 흐름을 따른다. critical 판단을 앞세워 수정 흐름을 멈추지 않는다.
5. 모든 자격이 충족된 경우만 기존 `CONVERGED`/`CONVERGED_RESIDUAL`로 닫는다. 미결 critical은 자동 residual이 아니다.

확인 receipt가 없는 counts-only·렌즈 부분·timeout·refute_pending은 완전한 기준/확인 round가 아니다. 설정의 max_iterations/cycle cap·토큰을 자동 늘리지 않는다.

## 4. 활성 지적 식별과 최소 데이터

원 origin은 cycle, 원 run id, 원 normalized sidecar SHA256, 원 finding id, 원 claim SHA256의 묶음이다. 현재 id는 표시용 locator다. 같은 F1/iteration의 다른 run 또는 다른 claim을 origin과 혼동하지 않는다.

첫 Critical 발견은 기존 finding으로 입력할 수 있고 CLI가 원 sidecar digest에서 origin을 생성한다. 현재 audit record_hash를 자기 receipt에 넣지 않는다. 후속 이월/반박/재분류/수정확인은 선택 `critical_review.origin`으로 정확한 원 지적을 참조한다. 원 claim 변경은 새 지적이며 옛 활성 항목을 별도 근거 없이 없애지 않는다.

`critical_review`의 새 표면은 origin, 선택 classification_votes, 전이 reason, 수정확인 resolution으로 제한한다. resolution은 실제 변경 근거 change와 verified/unverified/uncertain 검증표 verification이다. vote는 고유 refuter와 `critical|noncritical|uncertain`, 근거 reason이다.

결함 기각에는 기존 `refute` 표를 사용하고, Critical 분류 하향에는 `noncritical`의 엄격 과반을 검산한다. `uncertain`/중복투표/빈 근거로 Critical 이력을 지우지 않는다. 신규 일반 finding의 REFUTE 정책 전체를 변경하지 않는다.

| 현재 판정 | 활성 목록 처리 |
|---|---|
| 동일 origin/claim 생존 | 유지 |
| 신규 발견 목록에서만 빠짐 | 이전 활성 항목을 명시 이월하거나 기록 거부 |
| 근거·과반으로 결함 refuted | 제외, 기각 전이를 감사 이력에 보존 |
| 결함 survived + 근거·과반 noncritical | 일반 P2로 이동, Critical에서 제외 |
| 실제 수정·재검증 완료 | 정확한 Critical fix 권한 + resolution.change·verification 엄격 과반으로 fixed 전이 |
| 다른 승인 변경의 부수효과 주장 | 현재 감사로 다른 승인 범위를 증명할 수 없어 활성 목록을 유지. 최종 사용자 판단 뒤 수정확인 |
| 사용자 미결 Critical의 fix 처분 | 기록/진행 근거로 거부 |
| 기존 일반화에 새로운 반증 | 이력을 보존하고 명시 근거로 다시 활성화 |

기존 `closes`/`closure`를 반박·재분류 연결로 재해석하지 않는다. 일반 finding id의 유일성 범위도 넓히지 않는다.

## 5. 감사 receipt와 기록 안전

`receipt.critical_inventory`는 현재 활성 집합(origin·현재 locator·결정 참조)과 이번 terminal 전이를 담는다. 과거 terminal을 매 round 복제하지 않고 과거 감사에서 복원한다. 기존 `critical_findings`는 현재 활성 critical의 projection이다. 기존 `found/survived/accepted/arch/survived_by_severity`는 이월 항목도 포함한 normalized sidecar에서 계산하며, 화면은 신규/이월 건수를 구분한다.

`receipt.critical_confirmation`은 이미 기록된 기준 round_hash와 그 기준에 있던 모든 origin의 확인 결과(유지/기각/일반화/수정확인), coverage 누락 0·refute_pending 0·unexplored 0을 담는다. 현재 생존만 검사하면 기각된 A를 확인 범위에서 누락할 수 있으므로 baseline 전체를 검산한다. 현재 iteration 번호만으로 확인 1회를 세지 않는다.

신규 정책의 `convergence`는 inventory/coverage 검사를 `survived == 0`의 조기 반환보다 먼저 수행한다. counts-only/빈 다음 sidecar로 이전 critical을 지워 승인할 수 없어야 한다. 신규 정책에서 필요한 receipt가 없으면 판정 불가로 처리한다. legacy의 원래 경로는 별도로 유지한다.

CLI는 previous receipt와 normalized doc에서 새 receipt를 도출하고 감사에 기록한다. 잠금 안 writer도 직전 inventory에 대한 전이·coverage·결정 결속을 재검산한다. 두 세션의 CLI 선검사만으로 최신 critical을 덮어 승인하지 못하게 한다. 기존 sidecar 1MiB/500건 상한을 유지한다. 원문 hash 불일치·origin의 타 cycle 참조·모순된 receipt는 오류다.

감사-only 소비자는 sidecar 원문 없이도 같은 활성 집합/확인 상태를 검산해야 한다. 원문을 표시하려면 hash가 맞는 sidecar를 읽고, 읽지 못한 경우 목록을 숨기지 말고 증거 공백을 드러낸다.

## 6. 최종 결정과 재작업

최종 보고는 최종 활성 목록·이력·미확인 범위·상한을 함께 보여 준다. 정책2에서는 `--claim <claimprefix>@<finalroundhashprefix>`를 사용한다. 기존 옵션 값에 최종 round 결속을 포함하며 legacy plain prefix는 유지한다. 현재 `decide --finding <id> --claim <hash> --fix|--accept`를 그대로 사용한다. 복수 처분을 같은 사용자 답변으로 받으면 항목마다 기록한다. 결정은 표시된 최종 round_hash/claim/origin에 결속하고 잠금 안에서 재대조한다.

부분 결정은 미결만 ASK로 남긴다. 새 round가 먼저 기록됐거나 claim이 바뀌었다면 옛 답변을 적용하지 않는다. 최종 ASK 중에는 사용자 결정 없이 임의 round·APPROVED를 허용하지 않는다. fix 권한으로 실제 수정 후 재검증할 수 있으나, fix 선택 자체를 해결로 간주하지 않는다.

같은 cycle의 새 run에서는 앞 run 활성 inventory를 첫 입력으로 이월한다. 유효한 사용자 결정은 원문·origin·최초 최종 round_hash를 함께 보존한다. 똑같은 지적/영향 조건에만 권한을 이월하고 새 claim·영향 변화에는 재사용하지 않는다. 검증하지 못한 영향 동일성은 미확인으로 보고한다. legacy 원 자료가 불완전하면 없어졌다고 추정하지 않는다.

최종 수용 후에도 기존 acceptance·Done Criteria·Fast·audit 자격과 `REDUCED_BY_POLICY` 표기를 적용한다. 신규 정책의 pending 상태에서도 상한/예산/architecture의 허용된 BLOCKED 종료는 잔여 목록을 보존하지만 APPROVED의 예외는 만들지 않는다.

## 7. 소유권과 순차 실행

| 담당 | 소유 파일 | 산출/연결 |
|---|---|---|
| implementer-a | `scripts/sage_harness/hooks/runtime/loop_audit.py`, `scripts/sage_harness/hooks/runtime/review_rounds.py`, `sage/commands/review_loop.py`, 신규 `scripts/sage_harness/hooks/tests/test_critical_p2_final_review.py`, 관련 legacy/회귀 테스트의 필요한 fixture 수정 | core 3모듈은 한 담당이 소유. normalized doc → receipt → 공통 판정 → CLI/잠금 writer를 함께 통합 |
| implementer-b | `templates/core/skills/sage-review.md`, `templates/core/framework/.claude/skills/sage-review/SKILL.md`, `templates/core/framework/docs/agent/review-protocol.md`, `templates/project-profile.yaml`, 한영 profile 문서, 필요한 CLI/runtime locale·compact 연결과 관련 안내 회귀 | core 계약 확정 후 순차 진행. 실제 소비에서 필요한 변경만 수행. 공통 판정 사본 금지 |
| root | 03 소스변경 전 기록, 검증 통합·권한 기록·위키 동기화·상태 인계 | 충돌 소유권 조정, 실제 실행 근거 수집 |
| 별도 QA/독립 리뷰어 | 04 gap/coverage/수용 표, 05 고정 후보 독립 검토 | 구현자의 자기 승인이나 정본 자체 리뷰 2회로 대체하지 않음 |

Codex 실행은 순차화하되 소유권·단계·검토 독립성은 유지한다. 소비자 `sage/ci_authority.py`/report/Fast의 직접 가정 수정이 필요하면 root가 기존 소유권과 중복되지 않게 조정하고 03에 기록한다.

## 8. 구현·검증 순서

1. root가 03을 열고 소유권·실행 체크리스트·AC01~16 추적을 기록한다.
2. implementer-a는 핵심 AC02(2건→1건), AC03(누락/빈 목록), AC01(중간 진행)을 실패하는 제품 회귀로 먼저 확인한다. legacy 불변 fixture를 함께 고정한다.
3. 정책 version·inventory/확인 도출·공통 종료·최종 결정·잠금 경계를 최소 구현하고 신규·기존 관련 suite를 통과시킨다.
4. implementer-b가 확정 core와 일치하도록 CORE spec/render·프로토콜·한영 안내·복구 연결을 맞춘다. Critical 무단 자동 수정 금지와 active 재검토를 dedup과 구분한다.
5. 관련 회귀·전체 스위트·Python3.10 문법·KO/EN·audit-only CI/06/Fast·새 wheel consumer를 실행한다. 기존 준비 baseline 273건은 새 후보의 완료 근거로 재사용하지 않는다.
6. QA가 실제 근거로 04를 작성하고 미실행 실모델/Windows 축을 NOT_TESTED로 분리한다. 외부 실행이 가능하고 권한/예산이 있는 경우에만 해당 관측을 보완한다.
7. 고정된 코드·증거를 별도 세션에서 독립 검토한다. 지적을 기술 타당성·실질 위험·처분으로 구분하고 근거 반박/수정을 기록한다. 개발 중 SAGE review-loop로 이 엔진 변경의 승인 상태를 관리하지 않는다.
8. 독립 검토와 필수 수용 근거가 충족된 범위에서만 06을 작성한다. 미확인 실제 호스트·플랫폼, 설치·CI·사용자 인수·배포는 따로 보고한다.

## 계획상 열린 사항

종료 정책은 사용자 확정으로 더 이상 미결이 아니다. 내부 helper 이름과 receipt의 최소 직렬화 모양은 기존 모듈 관례와 회귀를 기준으로 구현자가 정하되, 위 origin/coverage/최종 결속 의미를 줄이지 않는다. 정본을 변경해야 하는 의미 차이가 발견되면 source edit로 조용히 바꾸지 않고 root에게 근거와 영향 AC를 보고한다.

## 구현 중 계약 구체화 (정본 revision5)

QA-01/02의 재현으로 audit-only terminal verdict 검산과 명시 fixed 전이를 추가했다. 다른 변경의 승인 범위를 입증할 기존 권한 이벤트가 없어 부수효과 설명만으로 자동 해소하지 않는다. 새 승인 subsystem은 만들지 않고 정확한 Critical fix 결정·실제 변경·엄격 과반 재검증을 요구한다. AC 항목 자체는 변경하지 않았다. 근거는 03과 evidence/qa 보고서다.

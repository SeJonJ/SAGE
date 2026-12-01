# Phase05 Critical P2 최종 일괄 판단 — 기본 계획

Cycle-Stem: critical-p2-final-review
Document-Language: ko
Done-Criteria-Revision: 1
Risk Level: L3
Status: VERIFIED_LOCAL_SCOPE

## 1. 배경과 사용자 결정

현재 `converge_on: blocking`은 미결 Critical P2가 발견되면 즉시 `ASK CRITICAL_P2`를 내고 다음 라운드 기록을 거부한다. 사용자는 라운드마다 후보를 판단하려는 것이 아니라 후속 반박·재검증 이후 최종 미해결 목록을 판단하려 한다.

사용자는 “Critical P2 자동 수정 금지 유지 → 중간 대기 해제 → 최종 미해결 일괄 판단”을 요청했다. 이어 다음 설명에 대해 “좋아 이제 sage-cycle 기반으로 개발 시작해줘”라고 지시했다.

**확정 종료:** P0/P1 및 Critical 이외 자동 재작업 가능한 차단 지적이 모두 0인 완전한 라운드를 기준으로, 후속 확인 라운드를 1회 수행한다. 그 뒤에도 Critical P2가 남으면 추가 반복 없이 최종 목록을 사용자에게 묻는다. 확인 중 새 P0/P1 또는 다른 차단 지적이 생기면 재작업으로 돌아간다. Critical 자체 자동 수정은 계속 금지한다.

## 2. 기준과 권위

- 영구 정본: 위키 `SAGE - Phase05 Critical P2 최종 일괄 판단 설계 (26.11.28)`, revision 5. 준비용 실행 계획의 이전 “1회 미확정/구현 전” 문구보다 이 정본과 현재 사용자 지시가 우선한다.
- 작업: `fix/critical-p2-final-review`, 기준 `origin/main@51259cb7bd57f0d3ee7f5b950c4e355db53ceb6e` (v1.3.10), GitHub #48.
- 저장 위치: 기존 엔진 실행 기록 구조 `docs/plan_docs/00`~`06`를 따른다. 별도 `plan_docs/01-plan` 체계를 새로 만들지 않는다.
- 엔진 비도그푸딩: 00~06의 문서·순서를 차용한다. 엔진용 consumer profile을 만들거나 SAGE gate/audit/review-loop/waiver로 이 변경의 진행·승인을 판정하지 않는다. SAGE CLI는 격리 제품 fixture·wheel consumer에서만 실행한다. 독립 리뷰와 일반 테스트가 개발 근거이며 최종 인수는 사용자에게 있다.
- 이번 구현 지시는 commit/push/PR/merge/release 또는 사용자 설치본 갱신 허가가 아니다.

## 3. 범위와 영향

기존 핵심 3모듈인 `runtime/loop_audit.py`, `runtime/review_rounds.py`, `sage/commands/review_loop.py`에서 신규 blocking run의 종료·활성 지적 이월·최종 결정 결속을 보완한다. CORE spec/render·프로토콜·한영 표시·복구·audit-only 승인 소비는 같은 규칙을 읽도록 필요한 연결만 수정한다.

신규 `loop_open.critical_p2_policy_version: 2`가 이 정책을 고정한다. 필드 부재의 legacy run은 즉시 ASK 의미를 유지하며 소급 변환하지 않는다. `all`과 전 P2 `severity_block` 경로, Critical 기본 6분류, 렌즈·반박자 수, peer-only P0/P1 보호는 그대로다. 새 사용자 profile/CLI opt-out 키, 별도 DB·데몬·워크플로 엔진·bulk 결정 CLI, D7 범위 축소, Jev, 별도 tree fingerprint 이슈는 포함하지 않는다.

## 4. 위험과 검증 경계

| 위험 | 대응과 입증 |
|---|---|
| 다음 round가 빈 목록이면 이전 Critical이 사라짐 | 활성 origin coverage를 0건 수렴보다 먼저 검산하고 누락/counts-only를 거부 |
| F1/iteration이 다른 run이나 다른 주장에 재사용됨 | cycle·원 run·sidecar SHA·원 id·claim SHA origin과 최종 round_hash 결속 |
| Critical만 남아 코드 수정 없이 무한 검토 | 완전한 기준 round 뒤 확인 1회. 새 Critical만으로 확인 구간을 재시작하지 않음 |
| 기각·일반화로 무단 하향 | 근거와 고유 반박자의 엄격 과반을 검산. 결함 기각과 분류 하향을 구분 |
| 확인 전에 예산·상한 도달 | 추가 라운드/자동 연장 금지, 현시점 목록과 미확인 범위를 부분 보고. BLOCKED 종료 경로 유지 |
| 최종 목록 전에 승인되거나 낡은 답변 재사용 | 최종 ASK 전 결정 거부, 미결 존재 시 APPROVED 금지, CLI와 잠금 안 재검산 |
| 설치본 runtime/CORE/CI 해석 불일치 | audit-only 소비·복구·양 호스트 설치 후보·wheel 제품 검증 |

제품 fixture 및 배포 후보 검증은 필수다. 실제 모델의 무입력 진행/무편집 행동과 Windows 실기는 별도 관측 축이다. 실행하지 않은 실제 모델/Windows를 fixture PASS로 대체하지 않고 `NOT_TESTED`로 기록한다. 외부 모델의 추가 유료 호출은 수치 예산·권한을 별도 확인한 범위에서만 수행한다. 신규 공통 판정이 모든 실제 파일 편집을 물리적으로 차단한다고 주장하지 않는다.

## 5. Done Criteria

아래 항목은 Phase03/04의 실제 제품 fixture·설치 후보 증거로 체크했다. 실제 모델·Windows 등 별도 미확인 축은 Phase04에 남긴다. 상세 시나리오와 실제 관측 축은 Phase01을 따른다.

- [x] AC01: Critical P2가 있어도 P0/P1 재작업과 다음 라운드가 진행되고 무승인 Critical fix 처분은 거부된다.
- [x] AC02: A/B 두 Critical → 후속 확인에서 A 기각/B 생존 → 최종 ASK는 B 1건이며 A 근거가 남는다.
- [x] AC03: 이전 활성 Critical 누락·빈 findings·counts-only로 목록 삭제 또는 0건 승인이 불가능하다.
- [x] AC04: 근거와 엄격 과반이 있는 분류 하향은 일반 P2로 보존하고, 불충분한 기각/재분류는 거부한다.
- [x] AC05: 확인 중 새 P0/P1 또는 다른 자동수정 차단 지적이 생기면 최종 ASK 대신 재작업으로 복귀한다.
- [x] AC06: 확인에서 새 Critical C가 나오면 최종 목록에 포함하되 신규/이월·후속 검증 유무를 구분하고 자동 반복하지 않는다.
- [x] AC07: timeout·unexplored·refute_pending·coverage 누락을 확인 완료/승인으로 처리하지 않는다.
- [x] AC08: run/cycle/토큰·아키텍처 제한을 유지하고 확인 전 상한에서도 미해결을 보존한 BLOCKED 종료가 가능하다.
- [x] AC09: Fast minimum을 확인 완료가 면제하지 않으며 기존 하한/상한을 유지한다.
- [x] AC10: 최종 목록의 일부 결정만으로 나머지 미결이 사라지거나 다음 라운드/승인이 열리지 않는다.
- [x] AC11: stale 결정·동일 iteration·다른 origin과 round/decide/close 경쟁을 CLI 및 잠금 안에서 거부한다.
- [x] AC12: fix 권한은 해결 증거가 아니며 동일 지적 생존과 정확한 권한 이월/영향 변화 재판단을 구분한다.
- [x] AC13: 같은 cycle의 다음 run·압축 재개가 활성 목록과 검토/최종 대기를 보존하고 중복 run을 만들지 않는다.
- [x] AC14: legacy/version 부재·all·전 P2 차단 결과와 기존 감사 해시는 보존하고 unknown version은 명확히 거부한다.
- [x] AC15: 최종 Critical 해소/명시 수용 후에도 기존 승인 자격·acceptance·Done Criteria·05/06 보증 표기를 유지한다.
- [x] AC16: 후보 wheel의 CLI/runtime/양 호스트 CORE와 audit-only 소비가 같은 규칙을 사용하며 실제 모델/Windows 미실행은 별도 기록한다.

## 6. Done Criteria Revision Log

| 개정 | 변경 시각 | 사유 | 영향 단계 | 요약 |
|---|---|---|---|---|
| 1 | 2026-11-28 | 사용자 구현 착수 및 확인 1회 정책 확정 | 00~06 | 위키 revision5의 AC01~16을 실행 기록에 연결. 구현 전 기준이므로 미리 완료 표시하지 않음 |

## 단계 인계

계획 00~02 후 root가 03을 소스 변경 전에 연다. 구현자는 RED→GREEN 제품 회귀와 변경 근거를 기록하고, 별도 QA가 04의 gap/coverage/수용 표를 작성한다. 05의 독립 리뷰 전에는 06 완료를 작성하지 않는다. 외부 승인 권한·배포 단계는 개발 완료와 구분한다.

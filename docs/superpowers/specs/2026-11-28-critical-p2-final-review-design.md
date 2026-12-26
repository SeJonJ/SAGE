---
tags: [sage, phase05, review-loop, design]
date: 2026-11-28
updated: 2026-11-29
status: 개발 완료·미배포
ssot: true
cycle-stem: critical-p2-final-review
revision: 5
---

> [!abstract] 핵심 Takeaway
> - Critical P2 자동 수정 금지는 유지한다. 중간 발견만으로 사용자 입력을 기다리지 않고, 후속 반박·재검증을 거친 최종 미해결 목록을 한 번에 판단받는다.
> - 핵심은 P0/P1을 모두 해결한 뒤 Critical P2만 남은 상태의 종료 조건이다. 확인 라운드와 최종 판단 대기를 구분하고, 검토 완료를 Phase05 승인으로 바꾸지 않는다.
> - 기존 review-loop·사이드카·감사 영수증을 보완한다. 새 리뷰 엔진이나 별도 영속 장부를 만들지 않는다. 제품 구현·최종 제품검증·독립 QA/리뷰를 완료했고 사용자 설치·통합·배포는 수행하지 않았다. 상세 근거는 별도 개발 결과 정본을 따른다.

# Phase05 Critical P2 최종 일괄 판단 설계

## 1. 요청과 정책 권한

사용자가 확정한 정책:
1. Critical P2 자동 수정 금지는 그대로 둔다.
2. 사용자 결정 전 다음 라운드 금지만 해제한다.
3. 라운드별 발견·반박·재검증 결과를 누적하고, 검토 라운드 종료 시 최종 미해결 Critical P2를 일괄 보고·판단한다.
4. 후속 반박으로 결함이 기각되거나 일반 P2로 재분류될 수 있다. 1라운드 A·B 2건 → 2라운드 A 기각 → 최종 B 1건이 대표 사례다.
5. P0/P1 해결 후 Critical P2만 남았을 때의 라운드 운영을 핵심으로 설계한다.
6. 위키 정본·로드맵 → 자체 리뷰 2회 → GitHub 이슈 → 별도 워크트리 개발 준비 → Archify 보고 순서로 진행한다.

원문: `raw/sage/2026-11-28-critical-p2-final-review/request.md`.
검토 종료 시점의 세부 선택은 아래 설계 선택으로 명시한다. 사용자에게 자동 수정·잔여 수용·예산 연장 권한을 추가로 받은 것으로 해석하지 않는다.

## 2. 현재 동작과 문제 분석

분석 기준: MacBook Pro · `/Users/sejon/project/sage_project`, `main@51259cb7bd57f0d3ee7f5b950c4e355db53ceb6e` (v1.3.10). 파일 지문은 raw의 `source-manifest.json`에 보존했다. 실제 사용자 사례의 2건 자체를 재판정한 것은 아니다.

| 현재 소유 위치 | 확인한 동작 | 이번 변경과의 연결 |
|---|---|---|
| `runtime/loop_audit.py:critical_state` | 마지막 라운드의 critical 목록과 그 라운드·주장에 묶인 결정만 읽음 | 단순 차단 제거 시 앞 라운드의 미해결 지적이 사라질 수 있음 |
| `runtime/loop_audit.py:loop_verdict` | 아키텍처·토큰 다음으로 미결 Critical P2를 ASK 처리 | P0/P1 재작업과 후속 반박까지 중단됨 |
| `sage/commands/review_loop.py:_run_round`, `loop_audit.record_round` | CLI와 잠금 안 양쪽에서 미결 Critical P2가 있으면 기록 거부 | 두 층을 함께 수정해야 함 |
| `review_rounds.py:derive` | 해당 라운드의 생존 critical만 receipt에 기록 | 누적 활성 목록 및 상태 전이 증거가 필요 |
| `review_rounds.py:build_ledger` | 잔여는 run별 마지막 사이드카에서 읽음 | 이월 누락과 새 run에서의 재질문을 검증해야 함 |
| `review_loop.py:_decide_critical`, `loop_audit.record_decision` | 사용자 결정은 run·round hash·finding id·claim hash에 결속 | 최종 목록에 대한 결정임을 유지해야 함 |
| `compact_reentry.py:_loop_lines` | 공통 `loop_verdict`로 ASK/STOP/CONTINUE 복구 | 중간 상태를 최종 판단 대기로 잘못 복구하면 안 됨 |
| CORE spec/render·review-protocol | Critical P2는 자동 수정하지 않고 즉시 사용자에게 질문 | 실행 지침도 같은 종료 규칙으로 맞춰야 함 |

관련 기존 테스트 4개를 현재 소스에서 실행해 즉시 ASK, 다음 라운드 거부, 같은 지적 재질문, 일반 P2/P3 잔여 승인을 확인했다. 개발 준비 기준선의 범위·실행 결과는 후술 기록한다. SAGE 자체 gate/audit는 이 엔진 변경의 승인 권위로 사용하지 않는다.

### 왜 한 조건 삭제로 끝낼 수 없는가

미결 지적이 R1에만 있고 R2에서 재발견되지 않았다는 사실은 반박 증거가 아니다. 현재 마지막 라운드 중심의 판정에서는 R2가 0건이면 잘못 승인할 여지가 생긴다. 다음 라운드 허용과 함께 활성 지적 이월·정상 종료 조건·최종 결정 결속을 보완해야 한다. 반대로 모든 심각도·렌즈·예산·리뷰 시스템을 다시 설계할 필요는 없다.

## 3. 범위와 대안 비교

| 대안 | 평가 | 선택 |
|---|---|---|
| 미결 Critical P2의 round 거부만 삭제 | 작지만 이월 누락·무한 검토·조기 승인·문서 불일치를 남김 | 기각 |
| 기존 루프에 최종 판단 시점과 활성 critical 영수증을 추가 | 기존 기록·공통 판정·CLI를 재사용하면서 핵심 흐름을 보장 | 채택 |
| 별도 이슈 DB·새 workflow/스케줄러·전체 finding lifecycle 재설계 | 범위·이행 비용이 필요 이상으로 커짐 | 기각 |

포함: `converge_on: blocking`의 Critical P2 라운드 운영, 이월·반박·재분류, 최종 일괄 표시, 사용자 결정·재검증, 동일 판정의 CLI/잠금/복구/승인 소비, 양 호스트 CORE 안내, 관련 회귀·설치 후보 검증.

제외: `all` 기본 수렴 의미, Critical P2 여섯 분류 변경, P0/P1 자동 수정 정책 변경, 렌즈/반박자 수, D7 재리뷰 범위 축소, Jev, 지문 버그 별도 이슈, 예산 상향·상한 자동 연장, 전역 설치본 직접 편집, 새 DB·데몬·새 CLI 명령, 병합·릴리즈.

## 4. 상태와 종료 계약

### 4.1 상태 이름의 의미

아래 이름은 설명용 상태다. Phase05 `Final Status`나 기존 CLI `NEXT` 어휘에 새 APPROVED 유사 토큰을 추가하지 않는다.

| 상태 | 행동 | 사용자 대기 |
|---|---|---|
| 재작업·검토 중 | P0/P1 등 자동 재작업 가능한 차단 지적을 기존 규칙으로 수정·검증. Critical P2는 이월·반박만 수행 | Critical P2 때문에 대기하지 않음 |
| Critical P2 확인 검토 중 | P0/P1이 0이고 미결 Critical P2만 차단 사유로 남은 상태에서 후속 확인 검토 수행 | 대기하지 않음 |
| 검토 완료·판단 대기 | 최종 활성 Critical P2 목록·근거·기각/재분류 이력을 보고하고 `ASK CRITICAL_P2` | 최종 목록에 대해 한 번 요청 |
| 승인 가능 | 미결 critical 및 다른 승인 차단 조건이 모두 해소됨 | 기존 승인 규칙 적용 |
| 강제 중단 | 예산·아키텍처·손상·필수 검증 실패 등 기존 사유 | 불완전 검토임을 표시 |

Critical P2 외 일반 P2/P3가 있어도 비차단이면 critical-only 상태로 본다. `severity_block`에 P2 전체가 들어 있으면 기존의 전 P2 차단 정책을 따른다. 이 기능으로 P2 일반 수용 권한을 만들지 않는다.

### 4.2 Critical P2만 남았을 때 — 설계 선택

사용자 확정: P0/P1 및 Critical 외 자동 재작업 가능한 차단 지적이 0인 완전한 라운드를 기준으로 **후속 확인 라운드 1회**를 수행한 뒤, Critical P2가 남더라도 반복하지 않고 최종 목록을 사용자에게 판단받는다. 새 P0/P1이 발견되면 수정 흐름으로 돌아간다. 사용자는 이 설명 뒤 “좋아 이제 sage-cycle 기반으로 개발 시작해줘”라고 지시했다. 이에 따라 종료 기준을 확정하고 개발을 시작한다.

- 기준 라운드에는 정상 sidecar와 필수 렌즈·반박 결과가 있어야 한다. P0/P1 외 `severity_block` 차단 지적이 남아 있으면 critical-only 확인 구간으로 진입하지 않는다.
- 후속 확인에서는 이전 활성 Critical P2 전체를 명시적으로 입력·재판정한다. 중복 제거는 새 발견 중복만 줄이며 활성 지적 재검토를 생략하지 않는다.
- 확인 중 새 P0/P1이 생기면 최종 판단으로 가지 않고 재작업 흐름으로 복귀한다. 이후 P0/P1 0의 완전한 라운드에서 확인 구간을 다시 센다.
- 확인에서 Critical P2가 모두 기각·재분류되면 질문 없이 기존 수렴으로 진행할 수 있다. 일반 P2/P3 잔여는 기존 보증 저하 규칙을 따른다.
- Fast 최소 라운드가 더 크면 최소치를 충족할 때까지 검토한다. 이 기능이 최소 라운드를 면제하지 않는다.
- 확인 라운드에서 새 Critical C가 나오면 당해 FIND/REFUTE 완료 후 최종 목록에 포함하고, 최초 발견 라운드·후속 재검증 미실행을 표시한다. C 발견만으로 확인 구간을 다시 시작하지 않는다. 새 P0/P1이나 다른 차단 지적은 재작업 복귀 사유다.
- 자동 수정하지 않는 Critical P2만 남았다는 이유로 `max_iterations`나 cycle cap을 자동 연장하지 않는다.

### 4.3 제한과 충돌 시 우선순위

1. 아키텍처 에스컬레이션·토큰 상한·감사/필수 증거 오류는 기존 실패/중단을 유지한다. Critical P2 목록은 부분 보고하되 검토 완료라고 표시하지 않는다.
2. run/cycle 상한이 확인 검토 전에 도달하면 추가 라운드를 쓰지 않는다. 현시점 목록과 미완료 확인 범위를 묶어 보고한다. 신규 정책의 `BLOCKED BUDGET_ITER`/`BLOCKED CYCLE_CAP` close는 pending critical이 있어도 이 목록을 보존해 허용한다. 이는 APPROVED 허용이 아니다. 계속하려면 기존 상한 연장/새 run 절차의 사용자 권한이 필요하다. CLI와 잠금 안 guard를 같은 조건으로 수정한다.
3. 확인 검토가 완료되고 최종 critical이 남으면 `ASK CRITICAL_P2`를 낸다. cycle cap에도 닿았으면 같은 보고에 cap과 후속 수정 시 필요한 연장 여부를 함께 표시한다.
4. 그 외 P0/P1 등 미해결 차단 지적이 있으면 기존 재작업·상한 규칙을 따른다. critical을 먼저 판단받기 위해 P0/P1 해결 흐름을 중단하지 않는다.
5. 모든 승인 차단 조건이 해소되면 기존 `CONVERGED` 또는 `CONVERGED_RESIDUAL`로 닫는다. 미결 critical을 잔여로 자동 수용하지 않는다.

## 5. 지적 누적·반박·재분류 설계

### 5.1 최소 데이터 보완

별도 영속 DB 없이 기존 sidecar와 해시 체인의 round receipt를 사용한다. 신규 정책 run의 round sidecar는 이전 **활성 Critical P2 전부**를 다시 싣는다. 새 발견 외에 이월 지적도 포함하므로 `found` 등 카운터는 기존의 sidecar 항목 수 정의를 유지하고 화면에서 신규 발견 수와 이월 수를 구분한다.

- 일반 finding id의 현행 유일성 범위(해당 sidecar)를 바꾸지 않는다. Critical 이력이 있는 지적만 `critical_review` 선택 객체로 원 지적을 참조한다.
- 논리 식별자 origin은 `(cycle_stem, origin_run_id, origin_sidecar_sha256, origin_finding_id, original_claim_sha256)`이다. 현재 finding id는 표시용 locator이며 같은 id의 다른 지적이나 다른 run의 F1과 섞이지 않는다.
- 최초 발견에는 critical_review가 없어도 된다. 엔진이 원 사이드카 digest에서 origin을 만든다. 이월·기각·재분류·수정확인은 critical_review.origin을 반드시 제시한다. 원 claim을 바꾸면 새 지적으로 기록하고 옛 활성 지적은 해결 근거 없이 삭제하지 않는다.
- `critical_review`는 `origin`, 선택 `classification_votes`, 상태 변경 `reason`, 수정확인의 선택 `resolution`을 담는다. resolution은 실제 변경 change와 고유 검증자의 verification 표(verified/unverified/uncertain)이며 신규 정책2의 exact fix권한을 갖춘 이월 Critical fixed에만 적용한다.

  classification_votes의 각 항목은 `refuter`, `verdict: critical|noncritical|uncertain`, `reason`이다. 중복 refuter는 거부한다. 결함 자체 반박은 기존 refute 표를 사용한다. 일반 finding에는 새 필드를 강제하지 않는다.
- 기존 `status`, `critical`, `critical_category`, `severity`, `refute`, `refute_pending`, `disposition`으로 현재 판정을 기록한다. `closes`/`closure`를 반박·재분류 증거로 오용하지 않는다.
- round receipt에 선택 필드 `critical_inventory`를 추가한다. 현재 활성 지적의 origin·locator·결정 참조와 이번 기각/일반화/수정확인 전이를 기록한다. 과거 terminal 항목을 매번 복제하지 않고 감사에서 복원한다. 기존 sidecar 1MiB/500건 상한은 유지한다. 기존 `critical_findings`는 그중 현재 활성 critical 집합으로 유지한다.
- inventory의 최초 출처에 현재 audit record_hash를 넣지 않는다(자기 해시 의존 금지). 이미 존재하는 origin sidecar digest와 원 claim hash를 사용한다. 사용자 결정·confirmation 기준은 이미 기록된 round record_hash로 결속한다. iteration 번호만으로 연결하지 않는다.
- 활성 origin 누락, 같은 origin에 다른 claim 적용, 검증되지 않은 기각·재분류, 다른 cycle 출처 참조, 모순된 receipt는 기록 전에 거부한다. 잠금 안에서도 이전 inventory와 새 receipt의 전이를 검산한다.
- 신규 정책의 수렴 판정은 inventory/coverage를 먼저 검산한 뒤 생존 0을 확인한다. 현행 convergence의 survived==0 조기 반환보다 앞에 둔다. counts-only round로 이월 critical을 지울 수 없다.
- sidecar를 읽을 수 없는 CI/승인 소비자도 감사 receipt만으로 같은 활성 critical 집합과 종료 상태를 판정해야 한다. 원문·반박 상세는 hash가 맞는 sidecar에서 표시한다. 상세를 읽지 못하면 숨기지 않고 증거 오류로 표시한다.

### 5.2 전이 규칙

| 후속 결과 | 필수 근거 | 최종 Critical 목록 |
|---|---|---|
| 재등장·생존 | 동일 origin·claim, 생존 판정 | 유지 |
| 해당 라운드 새 발견 목록에 없음 | 해결 근거 없음. 이전 항목 그대로 이월 | 유지 |
| 결함 자체 반박 | 기존 REFUTE의 엄격 과반 규칙 + 비어 있지 않은 코드/재현 근거 | 제외, 기각 이력 보존 |
| 일반 P2 재분류 | 결함 자체는 생존. 기존 반박자 수의 엄격 과반이 Critical 조건 불충족을 근거로 명시 | Critical에서 제외, 일반 P2로 유지 |
| 실제 수정·재검증 완료 | 동일 Critical의 정확한 사용자 fix 결정, `resolution.change` 근거와 고유 검증자의 엄격 과반 `verified` 증거 | `fixed` 수정확인 이력으로 이동 |
| 다른 승인 변경의 부수효과라고 주장 | 현재 감사에는 그 외 변경의 승인 범위를 검증할 authority가 없음. 설명만으로 무승인 직접수정과 구별 불가 | 활성 목록에 보존하고 최종 사용자 판단 후 수정확인 |
| 사용자 승인 없는 Critical 수정 처분 | 기존 금지 위반 | 진행/승인 근거로 사용 불가 |
| 새로운 반증으로 다시 Critical | 재분류 이력을 보존한 재개 근거, 활성으로 복구 | 유지/재추가 |

분류 변경은 호스트의 임의 하향이 아니다. 기각·재분류 사유는 관련 코드 위치와 영향 조건을 설명해야 하며, `uncertain`만으로 critical 이력 지적을 목록에서 제거하지 않는다. 기존 신규 finding의 REFUTE 일반 정책 전체를 이 작업에서 바꾸지는 않는다. peer-only P0/P1 보호 역시 유지한다.

### 5.3 확인 검토 완료 영수증

별도의 타이머·cursor 파일 대신 감사 round receipt에서 도출한다. `critical_confirmation` 선택 receipt는 기준 round_hash, baseline에 있던 모든 origin의 확인 결과(유지/기각/일반화/수정확인), 누락 0, refute_pending 0, unexplored 0을 담는다. baseline 이후의 완전한 확인 라운드임을 공통 순수 함수가 검산한다. 단순 sidecar 개수나 iteration 숫자로 완료를 주장하지 않는다.

후속 검토에서는 같은 cycle에서 마지막 상태가 terminal인 origin의 과거 검증 증거만 baseline 확인에 재사용한다. 재활성 active는 제외하고, 이번 coverage는 실제 이번 입력만 남겨 과거 기각을 새 검토처럼 복제하지 않는다. 현재 활성 누락 검사는 먼저 수행한다. 부분 렌즈·timeout·미결 반박은 확인 완료가 아니다.

## 6. 최종 보고와 사용자 판단

최종 보고: 완료 라운드/상한, 판단 대기인 Critical P2 목록(원문·분류·코드 근거·노출 조건·영향·수정 범위), 기각/일반화 목록과 사유, 미검증 영역, 후속 수정 시 예산/상한 조건을 함께 보여 준다. 중간 진행 알림은 가능하지만 사용자 응답을 요구하지 않는다.

- **일괄 보고는 일괄 자동 수용이 아니다.** 사용자는 최종 목록 전체 또는 항목별로 수정/잔여 수용을 결정할 수 있다. 현행 `decide --finding`을 항목마다 기록하면 되며 별도 bulk CLI는 만들지 않는다.
- 최종 ASK 상태에서도 run은 열린 상태다. Phase05 문서는 검토 완료·판단 대기를 설명하고 `Final Status: APPROVED`를 쓰지 않는다. 새 status enum은 만들지 않는다.
- 구현 결정: 정책2의 `--claim`은 `<claimprefix>@<finalroundhashprefix>` 결속 토큰을 표시·요구한다. 같은 claim이 다른 최종 round에 다시 나와도 옛 화면에 대한 답변은 거부한다. 새 CLI 옵션/명령은 추가하지 않는다. legacy run의 plain claim prefix는 그대로 지원한다.
- 결정은 사용자가 본 최종 round_hash·finding id·claim hash에 묶는다. 오래된 화면에 대한 답은 새 주장에 적용하지 않는다. partial 결정이면 나머지 최종 목록만 다시 표시한다.
- 최종 판단 대기 중에는 임의 추가 라운드를 기록하지 않는다. 사용자가 수정을 선택한 항목에 대해서만 재작업·재검증한다. 수용한 동일 지적은 원 주장과 승인 근거가 그대로일 때만 이월하고 다른 주장·노출 변화에는 재사용하지 않는다.
- 이월된 fix/accept 결정에는 사용자 원문·origin·최초 최종 판단 round_hash를 보존한다. 현 최종 snapshot은 해당 결정과 정확히 같은 지적·영향 조건인지 검산한다. 결정 내용을 새로 지어내지 않는다. 영향 조건이 변했으면 새 판단 대상이고, 같음을 검증하지 못했으면 미검증으로 보고한다.
- 수정 선택 자체가 해결 증거는 아니다. 후속 독립 검토에서 해결을 확인해야 한다. 기존 run/cycle 상한을 넘으면 기존 close/new-run/명시적 연장 절차를 따르며 사용자 응답을 지어내지 않는다.
- 예산 연장이나 수정 후 검증까지 사용자가 같은 답변으로 명시했다면 그 권한을 기록해 불필요한 재질문을 하지 않는다. 허락받지 않은 예산은 자동 추가하지 않는다.
- 최종 수용 뒤 기존 승인 자격·acceptance·Done Criteria·영수증·Fast 하한이 충족돼야 `CONVERGED_RESIDUAL`, `REDUCED_BY_POLICY`로 승인할 수 있다. 06/merge/release는 별도 경계다.

## 7. 기존 기록 호환과 복구

- 신규 `blocking` run의 `loop_open`에 top-level 선택 필드 `critical_p2_policy_version: 2`로 신규 정책을 고정한다. 사용자가 편집할 새 profile 옵션은 추가하지 않는다. 필드 부재는 기존 즉시 ASK 정책이다. 모르는 version은 진행을 허용하지 않고 호환 오류로 보고한다.
- 이미 열려 있는 legacy run의 의미를 소급 변경하지 않는다. 감사 파일을 재작성하거나 기존 질문을 지우지 않는다. 새 정책 적용은 새 run부터다.
- 같은 cycle의 앞 run에서 미해결 critical이 남았다면 신규 run의 최초 round 입력으로 이월한다. 앞 legacy run의 마지막 증거가 불완전하면 자동으로 없어진 것으로 간주하지 않는다. 같은 F1이라도 원 run·sidecar·claim origin으로 구분한다. legacy source가 검증되지 않으면 이월 완료라고 주장하지 않는다.
- `critical_inventory`와 `critical_confirmation`은 신규 정책에만 필수이고, legacy 감사 판정은 기존 경로를 그대로 유지한다. 기본 `all` 경로와 전 P2 `severity_block` 경로도 동작을 보존한다.
- compact/reentry는 공통 판정을 사용해 검토 중과 최종 ASK를 구분한다. 압축은 종료·수용·수정·상한 연장 권한이 아니다. 새 run을 중복 개설하지 않는다.
- 설치 candidate의 runtime/CORE/CLI가 함께 배포되고 동일 정책을 읽는지 확인한다. 최신 receipt를 모르는 구 runtime 혼합은 지원하지 않는다. 옛 배포가 새 필드를 자동 인식해 거부한다고 보장하지 않으며 기존 버전·소유권 검사로 관측한 범위만 보고한다.

## 8. 파일별 수정 범위

| 구분 | 파일 | 책임 |
|---|---|---|
| 핵심 | `scripts/sage_harness/hooks/runtime/loop_audit.py` | 버전 고정, inventory 기반 critical_state, 확인 구간·종료 공통 판정, 잠금 안 round/decision/close 검산 |
| 핵심 | `scripts/sage_harness/hooks/runtime/review_rounds.py` | 기존 sidecar에 선택 critical_review 정규화, inventory/confirmation receipt 도출·검증, ledger에 활성·기각·재분류·수용 상태 표시 |
| 핵심 | `sage/commands/review_loop.py` | open 버전, 중간 round 허용, receipt 생성, 최종 목록·decide·close 결속, 표시 |
| 안내 | `templates/core/skills/sage-review.md` 및 `templates/core/framework/.claude/skills/sage-review/SKILL.md` | 신규 발견 dedup과 활성 재검토 분리, Critical 자동 수정 금지, 확인/최종 판단 흐름. 이 render가 양 호스트 설치 원본임 |
| 안내 | `templates/core/framework/docs/agent/review-protocol.md`, `templates/project-profile.yaml`, `docs/profile-reference.md`, `docs/profile-reference.en.md` | 새 프로세스와 예외 설명. 새 사용자 설정 추가 없음 |
| 연결 | `scripts/sage_harness/hooks/runtime/compact_reentry.py`, runtime i18n ko/en, `sage/i18n/ko.py`, `sage/i18n/en.py` | 필요한 반환값·문구만 변경. 공통 판정 복제 금지 |
| 소비 검증 | `sage/ci_authority.py`, report/fast 소비자 | 우선 공통 판정 재사용 여부를 검사. 신규 receipt/version을 직접 가정하는 곳만 수정. 별도 정책 엔진 추가 금지 |
| 회귀 | `test_review_blocking_convergence.py`, `test_review_cycle_rules.py`, `test_review_early_close.py`, `test_compact_reentry.py`, 관련 CI/Fast/locale/standalone suite | 아래 수용 조건을 제품 fixture로 증명 |

변경량은 분석상 핵심 3모듈과 소비 지침/회귀가 중심인 제한된 정책 변경이다. 실제 줄 수·시간·비용은 미측정이며 단정하지 않는다. 전체 audit·loop 모듈 분해나 공용 lifecycle 프레임워크 도입은 하지 않는다.

## 9. 수용 기준과 검증 계획

| ID | 시나리오 | 기대 결과 |
|---|---|---|
| AC01 | R1 Critical 2건, P0/P1 잔존 | 사용자 질문 없이 P0/P1 재작업·다음 round 가능, critical 자동 수정 없음 |
| AC02 | R1 P0/P1=0, Critical A/B → R2 A 근거 반박/B 생존 | 확인 뒤 최종 ASK 목록은 B 1건, A 기각 근거 보존 |
| AC03 | R1 A/B → R2 새 발견 B만 보고 | A를 이월하거나 round 거부. 빈 findings·counts-only도 포함해 누락으로 1건/0건 승인 불가 |
| AC04 | A 결함 생존·일반 P2 재분류 | 과반·근거 검산 후 Critical에서 제외, 일반 P2 잔여는 보존 |
| AC05 | 확인 round에 새 P0/P1 발견 | 최종 ASK 대신 기존 재작업, 다시 P0/P1 0 뒤 확인 |
| AC06 | 확인 round에서 새 Critical C 발견 | C도 최종 활성 목록에 포함. 신규/이월과 검토 범위 표시 |
| AC07 | 확인 timeout·unexplored·refute_pending·누락 | 최종 검토 완료/승인 금지. 예산·상한 내 후속 또는 불완전 보고 |
| AC08 | 확인 전 run/cycle/토큰 상한·architecture | 추가 라운드/연장 없음. 기존 실패·상한 결정과 partial critical 보고 |
| AC09 | Fast minimum 미충족 | 확인 완료만으로 종료/승인 불가. 기존 하한·상한 유지 |
| AC10 | 최종 2건 중 일부만 사용자 결정 | 나머지 ASK 유지, 다른 항목에 결정 재사용 불가 |
| AC11 | stale 결정·동일 iteration 재사용·round/decide/close 경쟁 | 최종 round_hash·claim 결속 및 잠금 안 검산으로 잘못된 승인 거부 |
| AC12 | 사용자 fix 후 다음 검토에서 동일 지적 생존 | 해결로 처리하지 않음. 동일 권한과 내용 결속 검산, 최종 미해결로 보고 |
| AC13 | 다음 run·압축 후 재개 | inventory·최종 대기 상태 보존, 중간 검토는 중단하지 않음, 중복 run 없음 |
| AC14 | legacy open/version 부재·`all`·전 P2 차단 | 기존 기록 판정 불변, 신규 정책과 혼동 없음 |
| AC15 | 모든 Critical 기각·일반화 또는 명시적 수용 | 기존 승인 자격을 만족할 때만 정상/정책 잔여 승인, 05/06 보증 표기 유지 |
| AC16 | 신규 wheel의 CLI/runtime/양 호스트 CORE | 같은 정책·문구·receipt 해석. 무승인 fix disposition 거부와 실제 호스트 무편집 행동을 구분해 검증. 사용자 전역 설치본은 미변경 |

검증은 Python 제품 fixture와 CLI 왕복을 우선한다. 개발 후 관련 전체 회귀, audit-only CI/06 소비, 두 호스트 CORE 설치 후보, Python 3.10 문법/지원 런타임, KO/EN, wheel consumer를 확인한다. 실제 모델에서 critical 자동 수정 금지와 무입력 R1→R2→최종 ASK를 관측하는 bounded probe는 별도 수용 증거다. 엔진은 무승인 fix 처분·해결 주장·전이를 거부하는 계약을 소유한다.

실제 모든 코드 편집을 파일시스템 수준에서 막는 장치로 과장하지 않으며, CORE 자동 수정 금지는 실제 호스트 probe로 별도 확인한다. fixture 성공을 실모델·Windows 실기 성공으로 확대하지 않는다. Windows/실모델을 실행하지 않았으면 NOT_TESTED로 남긴다.

## 10. 개발 실행 단위

1. **종료 판정과 호환:** legacy 불변 회귀를 고정한 뒤 신규 open version, critical-only 확인 구간과 최종 ASK/상한 우선순위를 공통 판정에 구현한다.
2. **활성 지적 보존:** sidecar coverage와 inventory/confirmation 도출을 연결하고 CLI·잠금·audit-only 소비에서 같은 활성 집합을 확인한다. AC02/03/04/11/13을 우선한다.
3. **최종 결정과 안내:** 사용자 결정의 최종 snapshot 결속, 재작업·잔여 수용·partial 결정, CORE·복구·한영 표시를 맞춘다. 기존 승인 게이트는 유지한다.
4. **통합 검증:** 관련 suite·새 wheel·두 호스트 설치 후보·bounded runtime 검증을 구분해 보고한다. 제품 코드 리뷰는 이번 설계 자체 리뷰 2회와 별개로 수행한다.

각 단위는 실패하는 동작 회귀를 먼저 작성하고 최소 구현 후 해당 회귀를 통과시킨다. 이 문서는 실행 허가나 커밋 허가가 아니며 이번 세션에서는 구현에 착수하지 않는다. 구체 작업 체크리스트는 생성할 worktree의 `docs/superpowers/plans/2026-11-28-critical-p2-final-review.md`에서 관리한다.

## 11. 자체 리뷰와 개발 준비 당시 상태

이 절은 설계·준비 시점의 역사다. 현재 구현 결과는 15절과 별도 개발 결과 정본을 따른다.

- 자체 리뷰 R1: 완료 — 6건 발견·반영. `raw/sage/2026-11-28-critical-p2-final-review/self-review-r1.md`, 입력 `design-r1-input.md`. 식별 충돌·자기 해시·재분류 과반·추가 차단 지적·신규 critical·결정 출처를 보완했다.
- 자체 리뷰 R2: 완료 — 8건 발견·반영. `raw/sage/2026-11-28-critical-p2-final-review/self-review-r2.md`, 입력 `design-r2-input.md`. 0건 조기 수렴·상한 BLOCKED close·장부 크기·확인 coverage·결정 이월·혼합 버전·자동 편집 강제 한계·적용 범위를 보완했다.
- GitHub issue: [#48](https://github.com/SeJonJ/SAGE/issues/48), open. 자체 리뷰 반영 뒤 등록 완료.
- 별도 worktree: MacBook Pro · `/Users/sejon/project/sage_project_worktree/critical-p2-final-review`, branch `fix/critical-p2-final-review`, base `origin/main@51259cb7bd57f0d3ee7f5b950c4e355db53ceb6e`. 이슈 #48 등록 후 생성했다.
- 개발 인계: worktree의 `DEVELOPMENT-HANDOFF.md`, `docs/superpowers/plans/2026-11-28-critical-p2-final-review.md`, 동일 날짜 `specs/` snapshot. 제품 코드 diff는 없다.
- 준비 증거: MacBook Pro · `/Users/sejon/project/sage_project_worktree/critical-p2-final-review-prep-20261128`. 기존 회귀 결과는 아래 준비 검증 기록을 따른다.
- 제품 구현·사용자 설치본 갱신·commit/push/PR/merge/release: 미수행.

## 관련 정본

- [[SAGE - 앞으로 개발할 내용]]
- [[SAGE - Phase05 리뷰 규칙 수정 설계 (26.10.01)]] — 옛 즉시 ASK 정책 이력. 이번 노트는 Critical P2 판단 시점만 변경한다.
- [[SAGE - 무중단 사이클과 자동 압축 복구 설계 (26.11.27)]] — 복구 경로 재사용, 모든 ASK 제거가 아님.
- [[SAGE - 엔진 개발 비도그푸딩 공통 에이전트 가이드 요구사항 (26.08.26)]] — 엔진 자체 승인 권위 분리.

## 12. 개발 준비 완료 기록 — 2026-11-28

- GitHub: [#48](https://github.com/SeJonJ/SAGE/issues/48), open. 정본의 정책·범위·수용 기준을 등록했다.
- worktree: MacBook Pro · `/Users/sejon/project/sage_project_worktree/critical-p2-final-review`, `fix/critical-p2-final-review`. `main/origin/main@51259cb7bd57f0d3ee7f5b950c4e355db53ceb6e`에서 생성했다. 기존 지정 경로를 따르기 위해 위치 인자를 제공하지 않는 native 도구 대신 git worktree를 사용했다.
- 환경: Python 3.11.6 / PyYAML 6.0.3 / jsonschema 4.26.0. 별도 전역 설치·SAGE 설치 갱신 없이 준비했다.
- baseline: `test_review_blocking_convergence`, `test_review_cycle_rules`, `test_review_early_close`, `test_review_loop_cli`, `test_compact_reentry`의 **273 tests / OK / exit 0**, 60.306초. 실패·skip 없음. 로그의 vault offline 경고는 대시보드 장애 주입 회귀에서 발생한 예상 출력이며 실제 vault 접속 실패 판정이 아니다.
- 실행 근거: MacBook Pro · `/Users/sejon/project/sage_project_worktree/critical-p2-final-review-prep-20261128/baseline-result.json` 및 `baseline.log`. TMPDIR도 같은 준비 폴더 하위로 지정했다. raw에 결과·환경을 복사했다.
- 인계 파일: `DEVELOPMENT-HANDOFF.md`, `docs/superpowers/plans/2026-11-28-critical-p2-final-review.md`, `docs/superpowers/specs/2026-11-28-critical-p2-final-review-design.md`. spec은 위키 정본의 인계 snapshot이며 영구 권위를 별도로 만들지 않는다.
- Archify: MacBook Pro · `/Users/sejon/project/sage_project/.archify/workflow-critical-p2-final-review-20261128-200813/critical-p2-final-review.html`. 현재/변경 흐름, 2건→1건 예시, 핵심 수정 위치와 준비/구현 경계를 시각화했다. 자동 validate/deliver/check/browser-check PASS. 별도 사람 눈 시각 검수는 수행하지 않았다. candidate·HTML·receipt를 raw/archify에 보존했다.
- 자체 리뷰 2회는 설계 입력 snapshot과 보고서·해시를 보존했다. 독립 구현 리뷰나 실모델 신규 동작 검증으로 확대하지 않는다.
- 요청 1~4의 설계·등록·준비·설명 산출물까지 완료했다. **제품 기능 구현, 신규 동작 테스트, 실모델·Windows 수용, 사용자 설치본 갱신, 수동 commit/push/PR/merge/release는 수행하지 않았다.**
- 위키 파일 일부는 기존 자동저장 프로세스의 `vault:` 커밋에 반영된 것을 관측했다. 이 작업에서 수동 Git 커밋·push나 서버 반영을 수행하지 않았으며 자동저장 관측을 원격 동기화 완료로 해석하지 않는다.

## 13. 구현 착수 결정

- 사용자 지시: “좋아 이제 sage-cycle 기반으로 개발 시작해줘”. 앞서 설명한 Critical-only 후속 확인 1회·최종 일괄 판단·새 P0/P1 재작업 복귀를 승인한 뒤의 개발 지시다.
- 이번 실행: 00~06 단계·문서·독립 검토 구조를 사용한다. 엔진 개발 비도그푸딩 정책에 따라 자기 profile 부트스트랩이나 개발 중인 gate/audit의 자기 승인 사용은 하지 않는다. 격리 fixture의 CLI 실행은 제품 검증이다.
- 커밋·push·PR·merge·release·사용자 설치본 갱신은 이번 개발 시작 지시에서 별도로 수행하지 않는다.

## 14. 구현 중 확정한 최소 계약 — revision 5

- QA-01: sidecar를 읽지 않는 승인 소비도 round receipt뿐 아니라 close 직전 공통 verdict를 다시 검산한다. pending/incomplete/상한/Fast 미달을 APPROVED close 문자열만으로 덮을 수 없다. 의미 검사 실패는 공통 summary 및 CI 소비에서 거부한다.
- QA-02: 신규 정책2의 이월 Critical만 `status: fixed`를 허용한다. `critical_review.resolution`은 실제 변경 근거 `change`와 고유 검증자의 `verification` 배열을 담는다. `verified|unverified|uncertain` 중 verified의 엄격 과반이 필요하며 결정 권한·영향 결속도 검산한다. fix 선택 자체는 해결 증거가 아니다. 일반/legacy fixed는 보수적으로 생존 처리한다.
- 설계 정정 근거: 현재 감사의 사용자 권한은 Critical별 fix/accept와 cycle-cap 연장뿐이다. tree/delta 지문은 다른 변경의 승인 범위를 입증하지 않는다. 따라서 “다른 승인 변경의 부수효과” 설명만으로 자동 해소하는 경로는 승인 시스템을 새로 만들지 않고 안전하게 표현할 수 없다. 활성 목록에 유지해 최종 판단 대상으로 남긴다. 자동 수정 금지는 강화·보존하며 최종 일괄 판단이라는 사용자 목적과 확인 1회 정책은 변경하지 않는다.
- 최종 결정 CLI는 기존 `--claim` 값에 `claimprefix@finalroundhashprefix`를 사용한다. 표시값은 12@12이며 final round prefix 최소12자다. legacy plain claim은 유지한다. 현재 주장이 같더라도 다른 최종 round의 낡은 답을 적용하지 못하게 한다.
- 신규 policy2는 같은 cycle의 미종료 run을 잠금 안에서 중복 개설하지 않는다. 다른 cycle와 legacy API는 유지하며 이전 종료 run의 활성 지적은 검증 후 이월한다.
- 이 보완은 AC12/15/16의 의미·증거 계약을 구체화한 것으로 Done Criteria Revision 1의 수용 항목을 축소하지 않는다. 이전 revision4 입력과 준비 이력은 raw 및 기존 기록에 보존한다.

## 15. 개발 완료 기록 — 2026-11-28

- 별도 결과 정본: [[SAGE - Phase05 Critical P2 최종 일괄 판단 개발 결과 (26.11.28)]]. 동일 stem 00~06과 독립 QA/native review 원문에 연결했다.
- 신규 blocking run의 중간 대기 해제·확인1회·최종 미해결 일괄 판단을 구현했다. Critical 자동 수정 금지, legacy·cap/token/Fast 최소·기존 승인 자격은 유지한다.
- source6 제품23파일 SHA256 `a54ffff83bf713caa5cd6c39ce9e163be497d2ba7150d85273d4b371be00e303`. MacBook Pro · `/Users/sejon/project/sage_project_worktree/critical-p2-final-review`, branch `fix/critical-p2-final-review`, base/HEAD `51259cb7bd57f0d3ee7f5b950c4e355db53ceb6e`의 미커밋 후보다.
- 최종 전체4,280 cases/118 groups/exit0/447.33초, 비skip4,266·환경분기skip14. 신규Critical43은skip0/PASS. wheel6·설치 policy/fixed·양host CORE6hashpair·auditCI·Python3.10 syntax11 PASS.
- 독립 QA가 AC01~16의 필수 제품fixture·설치후보축을 수용했다. native reviewer는 ordinary P2 R1을 재현해 수정 후 독립 확인했고 LOCAL_CANDIDATE_ACCEPTABLE·남은must-fix0으로 판단했다. 이것을 실모델·Windows 인수나 사용자 배포 승인으로 확대하지 않는다.
- QA의 audit-only stage/권한/숫자 모순, fixed 이력 분리, reviewer의 terminal baseline 후속 판단 고착을 실제 RED→GREEN으로 보완했다. 앞선 실패·의도중단·중간green은 원 증거로 보존했다.
- 실제 모델 무입력/무편집·실제 host compact·Windows native·Python3.10 fullruntime은 NOT_TESTED. GitHub CI·수동commit/push/PR/merge/release·사용자 SAGE 설치본 갱신은 미수행이다.
- raw `implementation/`에 주요 결과·독립 보고·최종 로그 압축본·해시 대장을 보존한다. wiki 파일 갱신을 서버/원격 동기화 완료로 해석하지 않는다.

## 16. Windows 후속 검증 — 2026-11-29

[[SAGE - Phase05 Critical P2 Windows 실기 검증 결과 (26.11.29)]] 참조. Windows11 NTFS·Python3.10/3.11/3.12 선별검증을수행했고 신규Critical258 PASS/skip0, 최종유효1346PASS/7skip이다. Windows YAML경로와 LFbyte testfixture2곳만보완했으며 runtime·CORE·정책은source6와동일하다. source7/새wheel7·수정후Windows300/Mac100·독립fixture검토의결속을보존했다.

15절WindowsNOT_TESTED는11월28일당시기록이며, 이번선별범위는현재PASS다. 전체Windows회귀·실모델/hostcompaction·사용자인수·통합/배포는미실행이다.

## 실모델 후속 상태 — 2026-11-29

[[SAGE - Phase05 Critical P2 실모델 검증 결과 (26.11.29)]] 참조. Mac Codex는 합성 R1에서 실제 FIND·반박을 거쳐 확인 R2와 최종 B 한 건 ASK까지 중간 사용자 응답 없이 진행했다. Claude는 실제 두 리뷰 완료 후 CLI JSON쓰기 권한에 차단되어 R2/최종ASK가 미검증이다. 이전 전체 실모델 NOT_TESTED 표기는 그 당시 기록으로 보존하며 최신 범위는 이 별도 정본을 따른다. 전체00~06·native hook/compact·Windows 실모델·통합/배포 수용은 확대하지 않는다. source7 제품24파일·wheel7은 불변이다.

## Claude 실모델 재검증 — 2026-11-30

[[SAGE - Phase05 Critical P2 Claude 재검증 결과 (26.11.30)]]에서 report-only MCP 구조화 저장을 이용해 시작 요청1·후속 입력0으로 실제 FIND/반박→확인 R2→A 기각/B 최종 ASK·질문을 확인했다. 권한 거부/자동수정/사용자 결정/close/Phase06는 없다. source7 제품24파일·wheel7은 불변이다. 과거 BLOCKED 기록은 역사로 보존한다. Mac·합성 R1/실제 R2 한정으로 11월29일 Codex 시험과 각각 통과했으며 Windows 실모델·전체00~06/native hook/compact·통합·배포 인수는 확대하지 않는다.

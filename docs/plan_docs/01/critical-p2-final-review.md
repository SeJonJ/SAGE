# Phase05 Critical P2 최종 일괄 판단 — 요구사항과 수용 기준

Cycle-Stem: critical-p2-final-review
Document-Language: ko
Done-Criteria-Revision: 1
Status: VERIFIED_LOCAL_SCOPE

## 요구 결과

중간 Critical P2 발견은 진행 알림과 증거로 남기고 사용자 입력 대기로 바꾸지 않는다. P0/P1 및 다른 재작업 차단 지적을 해결한 뒤, 미결 Critical만 남은 완전한 라운드 다음에 확인 라운드를 1회 수행한다. Critical이 남더라도 검토 라운드를 끝내고 최종 목록을 일괄 보고한다. 사용자 결정 전 Phase05 승인은 없다.

예: R1 A/B 2건 생존 → R2에서 A는 근거 반박, B는 생존 → 최종 B 1건 ASK. R2에서 새 P1이 나오면 P1 수정으로 복귀한다. R2의 새 Critical C는 당해 FIND/REFUTE 완료 후 최종 B/C 목록에 포함하고, C만으로 다시 확인 라운드를 자동 추가하지 않는다.

## 데이터와 증거 요구

- 과거에 활성인 모든 Critical origin을 다음 sidecar에 명시적으로 이월한다. 새 발견 목록에서 빠졌다는 사실은 해결 증거가 아니다.
- 논리 origin은 `(cycle_stem, origin_run_id, origin_sidecar_sha256, origin_finding_id, original_claim_sha256)`이다. 현재 id나 iteration만으로 동일 지적을 판단하지 않는다.
- 선택 `critical_review`는 origin, 분류 투표와 전이 사유를 담는다. 기존 신규 finding의 일반 REFUTE 정책은 바꾸지 않는다. Critical 이력의 결함 기각은 기존 refute 표의 근거·엄격 과반, 일반화는 고유 refuter의 `noncritical` 엄격 과반으로 확인한다.
- 활성 inventory와 이번 전이를 감사 receipt에 남긴다. 과거 terminal 항목을 매번 복제하는 별도 장부를 만들지 않는다. 원문은 hash가 맞는 sidecar에서 읽고 감사-only 소비자는 receipt만으로 같은 종료 판정을 할 수 있어야 한다.
- 최종 사용자 결정은 표시된 최종 round_hash와 정확한 지적/claim에 묶는다. `fix`는 해결 증명이 아니다. `accept`는 기록된 같은 지적·영향 조건에만 적용하며 새 주장/영향 변화에 재사용하지 않는다.

## 수용 표

아래 16개 ID는 위키 revision4와 동일하다. 모든 제품 fixture 행은 구현 필수다. `PASS`는 지정된 관측 축에서만 사용한다.

| ID | 입력·상황 | 제품 fixture 기대 | 주된 검증 위치 |
|---|---|---|---|
| AC01 | 미결 Critical와 P0/P1 공존 | 중간 NEXT CONTINUE 및 round 허용, Critical 무승인 fix 거부 | 신규 final-review 회귀, CLI 왕복 |
| AC02 | P0/P1=0, Critical A/B → A 반박/B 생존 | 완전한 확인 1회 뒤 B만 ASK, A 근거 보존 | 신규 final-review 회귀, ledger 출력 |
| AC03 | A 이월 누락, 빈 findings, counts-only | 이전 활성 지적을 삭제해 승인 불가. 기록 거부 또는 명시 이월 | sidecar/receipt·잠금 회귀 |
| AC04 | 일반 P2 재분류·불충분한 근거·동률·중복 refuter | 결함/분류 판정 구분, 엄격 과반과 근거 검산, 일반 P2 잔여 보존 | critical_review 검증 회귀 |
| AC05 | 확인 중 새 P0/P1 또는 다른 차단 지적 | 재작업 복귀, 다시 완전한 기준 round 뒤 확인 | 공통 loop_verdict 회귀 |
| AC06 | 확인에서 새 Critical C 최초 발견 | C도 최종 활성 목록에 포함, 신규/이월 표시, 확인 횟수 자동 무한 증가 없음 | 공통 판정·최종 출력 회귀 |
| AC07 | timeout/unexplored/refute_pending/coverage 누락 | 확인 완료/APPROVED 불가 | negative receipt 회귀 |
| AC08 | 확인 전 run/cycle/token 상한·architecture | 자동 연장 금지, partial 목록 표시와 기존 제한 유지, 허용 BLOCKED 종료 | 판정·close CLI/잠금 회귀 |
| AC09 | Fast minimum 미충족 | 확인 1회가 하한을 면제하지 않음, cap도 면제하지 않음 | Fast fixture 회귀 |
| AC10 | 최종 A/B 중 A만 결정 | B ASK 유지, 결정 재사용·추가 round·승인 불가 | decide/round/close CLI 회귀 |
| AC11 | stale 답변·동일 iteration·다른 origin·경쟁 | 현재 final round/claim과 일치할 때만 기록, 잠금 안 재대조 | writer 단위·CLI 경쟁 회귀 |
| AC12 | 사용자 fix 뒤 지적 생존·다음 run | 해결 주장과 권한을 분리, 동일 권한만 이월, 주장/영향 변화면 새 판단 | inventory/decision/closure 회귀 |
| AC13 | 같은 cycle의 다음 run·compact | 활성 목록과 검토/최종 상태 유지, 새 run 중복 없음 | ledger·compact/reentry 회귀 |
| AC14 | version 부재 legacy/all/전 P2 차단/unknown | 이전 결과·normalized bytes·해시 불변, unknown 명확한 거부 | legacy/all 비교·audit 회귀 |
| AC15 | 모두 기각·일반화·사용자 수용 | 기존 승인 자격 전부 충족한 경우만 기존 close·보증 표기 | early/residual/CI/06 회귀 |
| AC16 | 새 wheel의 CLI/runtime·양 호스트 CORE·audit-only | 같은 정책/receipt 해석과 금지 안내, 사용자 설치본 무변경 | wheel consumer·CORE/locale/standalone 회귀 |

## 실제 관측과 미실행 구분

| 관측 축 | 대상 | 기록 규칙 |
|---|---|---|
| 실제 모델의 무입력 진행·Critical 무편집 | AC01/02/16의 호스트 행동 | fixture PASS와 별도 `PASS/FAIL/NOT_TESTED`. 새 대화·모델·대상·실행 결과를 보존한 경우만 실제 행동 PASS |
| Windows 실기 | CLI·설치/프로세스의 해당 플랫폼 동작 | macOS 제품 테스트나 Python3.10 syntax를 Windows 증거로 쓰지 않음. 미실행은 NOT_TESTED |
| 지원 Python 및 패키지 | Python3.10 문법, 현재 환경 회귀, wheel consumer | 실행 버전과 결과를 각자 기록. 전수 지원 조합 통과로 확대하지 않음 |
| 독립 구현 리뷰 | 고정 후보 및 실제 수용 근거 | 이번 정본 자체 리뷰 2회를 구현 리뷰로 재사용하지 않음. 개발 중 SAGE gate/audit를 승인 권위로 쓰지 않음 |

별도 실제 관측이 미실행인 경우 04/05/06에 증거 공백과 그 의미를 명시한다. 제품 fixture가 녹색이어도 실제 사용자의 최종 인수나 배포 준비 완료라고 주장하지 않는다. 추가 유료 모델 실행은 명시한 수치 예산과 권한이 확보된 범위에서만 한다.

## 사용자 화면과 결정

최종 보고에는 완료 라운드/상한, 원 지적·분류·위치·영향·수정 범위, 기각/일반화 이력과 이유, 최초/후속 검토 여부, 미탐색 영역, 수정 후 필요한 상한 연장을 함께 보여 준다. 일괄 보고는 전체 자동 수용이 아니다. 같은 답변에서 여러 항목의 처분을 받았으면 기존 `decide --finding`을 항목마다 기록하며 새 bulk 명령을 만들지 않는다.

최종 ASK에서 run은 열린 상태이고 `Final Status: APPROVED`가 아니다. 부분 결정은 나머지만 계속 묻는다. 승인된 fix를 재작업한 뒤 해결을 확인하고, accepted residual은 기존 보증 저하/자격 판정으로 닫는다. 예산 또는 상한 연장 권한을 추정하지 않는다.

## 호환과 비범위

신규 blocking CLI open은 내부 version2를 기록한다. direct runtime의 버전 부재 open과 이미 기록된 run은 legacy다. 구 CLI 테스트가 새 open으로 자동 version2를 받는 경우, legacy 검증은 원래 버전 부재 fixture로 명시 전환하고 신규 default를 새 제품 회귀에서 검증한다. 사용자 opt-out 키를 추가하거나 옛 기대를 삭제해 통과시키지 않는다.

`all`, 전 P2 차단, Critical 기본 6분류, 렌즈/반박자 수, peer-only P0/P1 보호, Fast 최소, 기존 예산·승인 자격은 보존한다. 코드 분할/일반 finding lifecycle 전면 개편·새 DB/명령·D7·Jev·tree fingerprint 변경은 비범위다.

## 구현 중 인터페이스 구체화

정책2의 `decide --claim` 값은 `<claimprefix>@<finalroundhashprefix>`이며 `next`가 표시한 토큰을 그대로 사용한다. plain prefix만으로 동일 주장·다른 최종 round에 대한 낡은 답변을 구분할 수 없으므로 기존 최종 snapshot 결속 요구를 충족하는 구체화다. legacy는 기존 plain prefix를 유지한다. 새 명령·옵션·사용자 설정은 추가하지 않는다.

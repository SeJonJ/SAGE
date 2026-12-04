# 리뷰 종료·사용자 중단 복구 — 요구사항과 수용 계획

Cycle-Stem: review-termination-abort
Document-Language: ko
Status: PLANNED

## 요구사항

I1: `next`가 권고한 유효한 STOP/BLOCKED/BUDGET_ITER를 같은 context에서 실제 close할 수 있다. 거짓 cap/손상/조기 승인 우회는 거부한다.
I2: 사용자 이유·확인자·정확한 confirmation이 있을 때 미승인 terminal로 중단한다. 실제 round/token/Critical origin/cycle cap을 보존한다. 중단은 승인·지적 해결이 아니다.
Fast는 live review가 남으면 abort/close에 실패하고 정확한 2단계 명령을 안내한다. 직접 runtime API에도 같은 검사를 적용한다.

## 수용 시험 원문

| ID | 필수 시험과 기대 결과 |
|---|---|
| A01 | 정책2 부분 lens·지적0·L2 cap1·enforce: next STOP/BLOCKED/BUDGET_ITER, 권고 close 성공, 같은 stem 새 open 허용(사이클 잔여 한도 내) |
| A02 | 유효한 sidecar/파생 receipt에 lens_receipts 목록만 없음 / 전체 lenses+unexplored / refute_pending / L3 cap4도 같은 정상 BLOCKED 종료. 기록 receipt 자체 손상은 별도의 INVALID 시험. 각 불완전 원인을 정확히 출력 |
| A03 | 완전 증거·지적0은 기존 APPROVED. 거짓 BUDGET_ITER·미도달 cap/budget·arch·조기 승인 우회 거부 |
| A04 | 정책2 next/close의 전 분기·residual writer·decide·compact가 동일 snapshot context 사용. 실행 중 반복/토큰 threshold 및 early_completion.enabled/최소라운드 양방향 편집에서 자격·authorization/disclosure·writer·재생 대조. 앞선 잘못된 terminal은 모두 INVALID로 거부. legacy/all/전P2 차단 threshold 의미 보존. termination_enforce·Done Criteria는 live 유지 |
| A05 | 중단: 0round/CONTINUE/P1잔류/ASK Critical/ASK cap/STOP 대기, enforce/advisory, legacy/all/전P2차단. 정상 terminal, 실제 수치 보존 |
| A06 | reason/확인자/confirm 누락·오류, 중복 terminal·미지 run·손상 chain/seq·형식 불량 cancellation, APPROVED+USER_STOPPED·다른 reason+cancellation 모두 거부. legacy/all/전P2 차단 포함 CLI/runtime/summary/CI/compact live-helper 동일. canonical last-event hash는 0round/마지막 decision/legacy에도 검증. 완전 unsequenced legacy open-only/다중 이벤트는 실제 abort append 뒤에도 seq=None 호환·정상 chain, 기존 혼합 seq는 append 전 거부 |
| A07 | abort 뒤 round/decision/close/재abort 거부, 같은 cfg로 같은 stem 재open 시 누적 round cap·Critical 이월 유지. abort→0round 재open→abort→재open에도 과거 Critical 삭제 불가. profile/risk 변경 재open은 기존 latest-open cap 규칙 유지하며 abort 자체가 연장 decision을 생성하지 않음 |
| A08 | 중단 run만 남으면 다른 stem compact에서 모호성 없음. 정상 live run은 계속 모호성 후보. 06 gate는 중단 run 승인 거부 |
| A09 | live loop 있는 Fast abort: exit2·두 파일 terminal 추가0·정확한 run_id/다음 명령 안내. review abort→Fast abort 순서 성공. 기존 Fast-aborted orphan도 review abort 가능 |
| A10 | Fast open lenses 없음/불일치·Fast 상태 손상·기대ID terminal 전환은 즉시 거부; 일치하면 동일 lenses/min round 스냅샷. 표준 부분 round 입력 정책은 보존 |
| A11 | barrier로 순서를 강제한 open↔Fast abort/정상 close 경합: open 먼저면 두 Fast terminal이 live loop 때문에 거부, terminal 먼저면 expected-ID open 거부. abort↔round/close·Fast review↔Fast abort 경합도 검증. terminal1개·뒤 activity0. 실제 CLI와 public runtime에서 동일 lock 중복 획득 없이 시간 내 종료 |
| A12 | append 실패/short write/fsync 실패에서 성공 출력 없음·기존 rollback 계약 유지. 두 단계 사이 중단 후 재실행으로 Fast 종료 가능. 유효한 큰 감사 파일에 조회용 4MiB 제한을 새 mutation 제한으로 적용하지 않음 |
| A13 | 기존8모듈392개+추가 회귀, 06/CI audit-only, docs/i18n·render/hash, wheel fresh install·upgrade consumer에서 CLI와 설치 runtime 일치 |
| A14 | macOS/Windows/Linux의 영향을 받는 파일잠금·CLI 회귀. 실제 실행/조건부 skip/미실행을 구분. 실제 모델 리뷰어 고의 실패를 CLI 실험으로 수행했다고 주장하지 않음 |
| A15 | 신 CLI와 public abort_loop 모두 구 활성 설치/잘못된 로드 runtime/legacy sentinel 활성 부분 업그레이드/manifest 있으나 파일 없음에서 preflight 거부·기록0. 현행 자산 upgrade 후 abort→새run 정상승인→06/CI 성공. 정상 standalone 직접 API 허용. 관리 확장 파일 보존 |

## 근거 위치와 판정

작업 증거: worktree 부모의 `review-termination-abort-evidence/implementation/`. 제품 회귀 실패 원문과 보완 후 원문을 모두 남긴다. Phase04는 각 ID의 실제 입증 범위와 미입증 부분을 분리한다. Phase05는 독립 QA 및 독립 검토 원문에 결속한다.

## 실행 경계

macOS 현재 환경과 설치 후보는 실행한다. 다른 지원 OS/최소 Python은 사용 가능한 실행 환경을 먼저 확인한다. 실제 모델 사용자 흐름 시험은 이번 CLI/단위 fixture와 다르며 미실행을 명시한다. 원 제보의 회사/보안 정보는 공개 issue·PR·커밋에 포함하지 않는다.


## 출하 지시 반영 — 2026-12-05

사용자가 문서 갱신·커밋/PR·CI 확인 후 main 병합·릴리즈·위키 갱신을 순서대로 명시 지시했다. 이전 Phase05 보고 후 대기는 이 후속 지시로 종료한다. 이 변경의 독립 리뷰·플랫폼 근거와 승인 권위 분리는 유지하며 Phase06에서 개발 완료와 출하 검증을 구분한다. 원문 세션·원시 로그는 별도로 보존하고 공개 기록에는 SAGE 계약과 검증 범위만 담는다.

# 리뷰 종료·사용자 중단 복구 — 기본 계획

Cycle-Stem: review-termination-abort
Document-Language: ko
Done-Criteria-Revision: 1
Risk Level: L3
Status: PHASE06_COMPLETE_RELEASE_AUTHORIZED

## 1. 배경과 사용자 결정

GitHub #50의 두 결함을 수정한다. 정책2에서 정상 BLOCKED 종료가 거부되는 충돌과 사용자가 검토를 중단해도 live run이 남는 문제다. 사용자 요구는 핵심 문제와 필수 연결부만 수정하고 과소·과대 범위를 피하는 것이다.

2026-12-04 사용자는 워크트리 개발을 지시했고, 이어 SAGE 엔진에도 00~06 단계·문서·독립 리뷰 절차를 적용하고 **Phase05 종료 후 보고**하도록 명시했다. 12-04 실행은 Phase05에서 보고하고 멈췄다. 이후 12-05에 플랫폼 검증을 완료했고 문서·커밋/PR·CI 후 main 병합·릴리즈·위키 갱신을 명시 승인받았다. 사용자 전역 설치본 자동 갱신은 포함하지 않는다.

## 2. 정본과 권위

- 설계 정본 revision2와 원본 세션은 별도 보존한다. 공개 계약은 이 00~06 문서와 CLI·리뷰 사용 문서에 담으며 비공개 설계 snapshot은 배포하지 않는다.
- 작업: `fix/review-termination-abort`, 기준 `d9ae62cc27a7b47352f90284640131a92fbc1577`, 별도 worktree.
- 엔진 비도그푸딩: 00~06의 단계·문서·독립 QA/리뷰 형식을 따른다. 자체 profile/gate/review-loop/waiver를 이 엔진 변경의 진행·승인 권위로 쓰지 않는다. CLI는 격리 제품 fixture/설치 후보에서 시험한다.
- 모든 finding은 중요도·실질 위험·재현 조건/빈도 근거를 기록하고 Severity와 Disposition을 분리한다. 사용자 잔여 위험 수용을 만들어내지 않는다.
- 이번에는 00~03 문서 전에 첫 코드 변경이 발생했다. 이 문서는 그 사실을 숨기지 않는 절차 복구이며 과거 작업의 소급 승인이 아니다. 기존 설계·실행계획·시험 원문을 보존한다.

## 3. 범위

판정/검산 context 정합, 정당한 BUDGET_ITER, 명시적 BLOCKED/USER_STOPPED terminal, 공통 취소 validator/reader/CI/compact, Fast no-live-loop terminal guard와 explicit lenses, 실행/활성 runtime 호환 확인, 양host CORE·문서 및 필요한 회귀를 수정한다.

DB/새 전역 상태기계/자동 이중 종료/과거 감사 재작성/일반 입력정책 강화/전역 자동 설치는 제외한다. 일반 legacy/all/전P2 차단 의미, cap/지적 이월과 기존 사용자 확장은 보존한다.

## 4. 검증 원칙

A01~A15를 01에 그대로 연결하고 실행 환경/대상/명령/통과·실패·skip을 남긴다. 플랫폼·실제 모델·외부 CI의 미실행을 로컬 fixture 통과로 바꾸지 않는다. 실패가 있으면 04에 남기고 05에서 코드 finding과 별도 증거 공백으로 판단한다. 3회 설계 리뷰는 구현 후 05 독립 리뷰를 대신하지 않는다.

## 5. Done Criteria

- [x] A01: 정책2 부분 lens·지적0·L2 cap1·enforce: next STOP/BLOCKED/BUDGET_ITER, 권고 close 성공, 같은 stem 새 open 허용(사이클 잔여 한도 내)
- [x] A02: 유효한 sidecar/파생 receipt에 lens_receipts 목록만 없음 / 전체 lenses+unexplored / refute_pending / L3 cap4도 같은 정상 BLOCKED 종료. 기록 receipt 자체 손상은 별도의 INVALID 시험. 각 불완전 원인을 정확히 출력
- [x] A03: 완전 증거·지적0은 기존 APPROVED. 거짓 BUDGET_ITER·미도달 cap/budget·arch·조기 승인 우회 거부
- [x] A04: 정책2 next/close의 전 분기·residual writer·decide·compact가 동일 snapshot context 사용. 실행 중 반복/토큰 threshold 및 early_completion.enabled/최소라운드 양방향 편집에서 자격·authorization/disclosure·writer·재생 대조. 앞선 잘못된 terminal은 모두 INVALID로 거부. legacy/all/전P2 차단 threshold 의미 보존. termination_enforce·Done Criteria는 live 유지
- [x] A05: 중단: 0round/CONTINUE/P1잔류/ASK Critical/ASK cap/STOP 대기, enforce/advisory, legacy/all/전P2차단. 정상 terminal, 실제 수치 보존
- [x] A06: reason/확인자/confirm 누락·오류, 중복 terminal·미지 run·손상 chain/seq·형식 불량 cancellation, APPROVED+USER_STOPPED·다른 reason+cancellation 모두 거부. legacy/all/전P2 차단 포함 CLI/runtime/summary/CI/compact live-helper 동일. canonical last-event hash는 0round/마지막 decision/legacy에도 검증.

  완전 unsequenced legacy open-only/다중 이벤트는 실제 abort append 뒤에도 seq=None 호환·정상 chain, 기존 혼합 seq는 append 전 거부
- [x] A07: abort 뒤 round/decision/close/재abort 거부, 같은 cfg로 같은 stem 재open 시 누적 round cap·Critical 이월 유지. abort→0round 재open→abort→재open에도 과거 Critical 삭제 불가. profile/risk 변경 재open은 기존 latest-open cap 규칙 유지하며 abort 자체가 연장 decision을 생성하지 않음
- [x] A08: 중단 run만 남으면 다른 stem compact에서 모호성 없음. 정상 live run은 계속 모호성 후보. 06 gate는 중단 run 승인 거부
- [x] A09: live loop 있는 Fast abort: exit2·두 파일 terminal 추가0·정확한 run_id/다음 명령 안내. review abort→Fast abort 순서 성공. 기존 Fast-aborted orphan도 review abort 가능
- [x] A10: Fast open lenses 없음/불일치·Fast 상태 손상·기대ID terminal 전환은 즉시 거부; 일치하면 동일 lenses/min round 스냅샷. 표준 부분 round 입력 정책은 보존
- [x] A11: barrier로 순서를 강제한 open↔Fast abort/정상 close 경합: open 먼저면 두 Fast terminal이 live loop 때문에 거부, terminal 먼저면 expected-ID open 거부. abort↔round/close·Fast review↔Fast abort 경합도 검증. terminal1개·뒤 activity0. 실제 CLI와 public runtime에서 동일 lock 중복 획득 없이 시간 내 종료
- [x] A12: append 실패/short write/fsync 실패에서 성공 출력 없음·기존 rollback 계약 유지. 두 단계 사이 중단 후 재실행으로 Fast 종료 가능. 유효한 큰 감사 파일에 조회용 4MiB 제한을 새 mutation 제한으로 적용하지 않음
- [x] A13: 기존8모듈392개+추가 회귀, 06/CI audit-only, docs/i18n·render/hash, wheel fresh install·upgrade consumer에서 CLI와 설치 runtime 일치
- [x] A14: macOS/Windows/Linux의 영향을 받는 파일잠금·CLI 회귀. 실제 실행/조건부 skip/미실행을 구분. 실제 모델 리뷰어 고의 실패를 CLI 실험으로 수행했다고 주장하지 않음
- [x] A15: 신 CLI와 public abort_loop 모두 구 활성 설치/잘못된 로드 runtime/legacy sentinel 활성 부분 업그레이드/manifest 있으나 파일 없음에서 preflight 거부·기록0. 현행 자산 upgrade 후 abort→새run 정상승인→06/CI 성공. 정상 standalone 직접 API 허용. 관리 확장 파일 보존

## 6. Done Criteria Revision Log

| 개정 | 날짜 | 사유 | 영향 |
|---|---|---|---|
| 1 | 2026-12-04 | 정본 revision2의 A01~A15를 실행 기준으로 연결. 초기 절차 누락 공개 | 00~05; 06 미시작 |

## 2026-12-04 Phase05 종료 상태

2026-12-04 종료 당시 05의 독립 리뷰·반박·수정 확인은 종료했으나 Windows 실제 증거가 없어 승인 보류였다. A01~A13/A15의 체크는 03~05에 명시한 named scenario, 소비자 코드 대조와 한정된 실제 시험 범위다. A04의 전 소비자 context 결속을 대조했고 양방향 설정 편집 시험을 수행했다. A07의 profile/risk 변경·Critical 이월 재개와 A11의 named OS-lock 경합은 최종 source4에서 추가 재실행했다(source4-locks/extra-races/acceptance-gaps 로그).

모든 입력·모든 CLI 경합의 곱조합을 전수 증명했다는 뜻은 아니다. 이후 12-05 Windows 실제 검증으로 A14의 named platform 증거를 확보했다(아래 후속 기록). SAGE 자기 waiver로 공백을 면제하지 않았다. 사용자 지시대로06은 미시작, commit/push/release 없음.


## Windows 실기 후속 검증 — 2026-12-05

source4를 변경하지 않고 Windows 11 Pro/NTFS에서 Python3.10.11·3.11.9·3.12.10을 실행했다. 각 버전 선별9회귀모듈과 잠금·경합·수용보충·native Windows검사 합계는 1,203실행 =1,194통과 +9조건부skip·최종 실패0이다. 실제 msvcrt 별도프로세스 잠금 대기/해제·단일terminal과 native junction 거부를3버전에서 확인했다. 각 버전 실제 symlink 회귀도 통과했다.

9skip은 FIFO·POSIX subprocess lock·POSIX 권한 검사 각1개씩3버전이며 native잠금은 별도로 실제 확인했다. Windows 전체 스위트나 모든 경합 조합의 전수 검증은 아니다.

양host 설치후보126 CLI단계(예상 거부exit2 포함)와 Critical이월 역사재생6 API, platform smoke30개도 확인했다. 설치probe는 `-I -X utf8` 조건이다. 초기fixture parent부재 및 부모/자식출력 인코딩 불일치는 제품변경 없이 테스트 준비를 보완하고 재실행했다. 원 실패와 보완내역은 보존했다. 원 driver summary의 초기FAIL은 유지하며 후속 성공을 합친 consolidated-summary가 최종 결과다.

전송565파일 전후·로컬제품29파일·설치payload19파일씩3환경 모두 해시 불일치0. 이 실행은 구현자의 실기 검증이며 새 독립 리뷰가 아니다. A14의 플랫폼 미실기 증거 공백은 해소했다. source4 독립 코드수용 판정은 유지하되 최종 사용자 인수는 별도이며 SAGE 자체 APPROVED/waiver를 발급하지 않았다. Phase06·commit/push·배포·전역설치갱신은 진행하지 않았다.

근거: worktree 부모 `review-termination-abort-evidence/implementation/windows-20261205-002842/`의 `report.md`, `consolidated-summary.json`, `installed-binding-result.json`, `received/results/`, `received/consumers/`.


## 출하 지시 반영 — 2026-12-05

사용자가 문서 갱신·커밋/PR·CI 확인 후 main 병합·릴리즈·위키 갱신을 순서대로 명시 지시했다. 이전 Phase05 보고 후 대기는 이 후속 지시로 종료한다. 이 변경의 독립 리뷰·플랫폼 근거와 승인 권위 분리는 유지하며 Phase06에서 개발 완료와 출하 검증을 구분한다. 원문 세션·원시 로그는 별도로 보존하고 공개 기록에는 SAGE 계약과 검증 범위만 담는다.

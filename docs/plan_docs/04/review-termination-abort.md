# 리뷰 종료·사용자 중단 복구 — 분석·독립 QA

Cycle-Stem: review-termination-abort
Document-Language: ko
Done-Criteria-Revision: 1
Risk Level: L3
Status: ANALYZED_PLATFORM_VERIFIED_PENDING_USER_ACCEPTANCE

## 판정 범위

최종 source4의 로컬 제품 후보는 일반 회귀·독립 QA·구현 리뷰·수정 확인 범위에서 수용 가능하다. 12-05 Windows 선별 실기 증거를 추가해 A14의 플랫폼 공백은 해소했다. 전체 Windows 스위트·사용자 최종 인수나 Phase05 APPROVED를 뜻하지 않는다. 소비 프로젝트의 SAGE waiver로 미실행을 면제하지 않았다.

독립 QA `qa_termination`의 source1 CHANGES_REQUIRED 및 source2 REWORK_VERIFIED_ACCEPTANCE_PARTIAL 원문은 그대로 보존했다. 이후 source4 전체 실행과 원5건·후속표시 지적에 대한 독립 reviewer의 제한된 수정 확인은 별도 후속 근거다. 이들을 새 전체 독립 리뷰나 QA가 모든 시험을 직접 실행한 결과로 바꾸지 않는다.

## 수용 근거

| ID | 최종 근거와 경계 |
|---|---|
| A01–A03 | enforce 부분lens/목록누락·unexplored·refute_pending·L3cap4의 정상 BLOCKED, 거짓cap·아키텍처·조기승인 거부. 신규·독립 보충 및 기존 회귀 PASS |
| A04 | 공통 snapshot 소비자를 코드 대조하고 threshold/early enabled·minimum 양방향 한정 시험, 실제 CLI close/disclosure·역사 재생을 확인. 전체 입력 곱조합의 전수 증명은 아님 |
| A05–A06 | 0round/CONTINUE/ASK/STOP·legacy/all/전P2 차단·확인 입력·중복/손상 거부, unsequenced 실제 append와 새 terminal chain 필수. all-policy show/ledger/summary/CI/live 일치. 상태×정책×mode 전체 곱조합은 아님 |
| A07 | 0round 반복 취소 후 Critical origin·누적cap 유지, profile/risk 변경 latest-open cap, 실제 Critical 이월 round 후 재중단·역사 재생 PASS |
| A08 | 독립 QA가 실제 취소→06 enforce 거부→같은stem 새 정상 승인→과거 취소 포함 CI 성공, 옛 취소 run 재참조 CI BLOCK 확인 |
| A09 | 양host 실제 두 단계 Fast 중단·terminal0 거부·재시도, 실제 v1.3.11 Fast writer로 남긴 orphan 복구 PASS |
| A10–A11 | 기대 ID/명시 lenses/minimum snapshot/손상 거부, 실제 OS lock barrier 양순서, Fast review↔abort와 실제 CLI 동시 abort의 terminal1 확인. Windows·모든 CLI 교차 조합 전수는 미실행 |
| A12 | shortwrite/fsync 실패 rollback, 큰 감사 읽기, 두 단계 재실행 PASS. 외부 강제 path 교체를 막는 전역 transaction은 아님 |
| A13 | source4 full5 4,323실행/119그룹/4,309통과·14skip, 양host wheel/upgrade/CORE·한영·sdist·payload 결속 PASS |
| A14 | macOS3.10/3.11와 Linux3.10 실행. 12-05 Windows3.10/3.11/3.12 선별 실기1,194통과·9skip, 실제 lock/junction·양host 설치CLI126단계 확인. 실제 모델 고의 실패·외부CI도 NOT_TESTED |
| A15 | 실행 모듈과 활성2runtime의 bytes, 구 sentinel/구형·부분 설치/strict manifest, engine-free reader 및 standalone writer 경계. upgrade 후 기능·사용자 확장 보존 PASS |

named acceptance의 세부 근거는 03 및 원래 QA 표/fixture를 따른다. `PASS`를 모든 곱조합 또는 현장 발생률 증명으로 확대하지 않는다. 수용 행의 한정과 Windows 공백을 05에 전달한다.

## 발견과 처분

QA-01/02는 중간 중요도·손상 상태 의존·빈도 미상이며 manifest와 event 구조 계약 누락으로 MUST FIX했다. 독립 동일6조건의 API/CLI append0 및 역사 terminal4개 거부로 확인했다.

05의 R1은 정상 Critical 이월 재개 흐름을 막아 높은 중요도의 MUST FIX였다. R2–R4는 손상/이상 파일 조건에서 발생하는 중간 중요도이며 범위가 좁고 명시 계약을 위반해 MUST FIX했다. R5는 P3·낮은 직접 위험이지만 사용자 이유·확인자의 필수 인계 계약을 빠뜨려 기존 장부 projection/render만 보완했다. 후속 R4-display는 새 진단의 run 식별을 잃는 출력 결함으로 해당4template만 수정했다. 실제 운영 빈도는 모두 측정하지 않았다. 정확한 반박·처분과 독립 수정 확인은05를 따른다.

## 검증 원칙과 남은 공백

A~E: 실제 동작과 실패→수정 단언(A), writer/reader/판정/안내/설치 자산 사용처(B), OS/Python/구버전 bytes/확장 매트릭스(C), skip·도구 오류의 구분(D), 기존 교착/orphan 복구와 의미 보존(E)을 적용했다. 파일 존재·exit0만으로 기능 성공을 선언하지 않고 저장 terminal·이력·후속 승인·장부·실제 오류 출력까지 확인했다.

12-04에는 Windows 파일잠금/reparse를 이식 코드·분기 주입으로만 보았으나, 12-05에는 native 잠금/junction·실제 symlink 검증을 추가했다. 외부 CI·현장 발생률·사용자 위험 수용도 미판정이다. 이 부분 수용을 근거로 06이나 배포를 진행하지 않는다.


## macOS 재검증 — 2026-12-04 21:16 KST

사용자 지시에 따라 source4를 변경하지 않고 macOS에서 다시 실행했다. Python3.11.6 전체119그룹·4,323실행은 4,309통과·14조건부skip·실패0이며 exit0이다. 별도 잠금2개·추가 경합2개·수용 기준 보충4개와 Python3.10 핵심 회귀43개도 모두 통과했다. 이는 구현자의 재실행이며 새로운 독립 리뷰로 세지 않는다.

실행 전후 source4 manifest29파일 불일치0, `git diff --check` exit0을 확인했다. 원문·실행환경·log hash·skip 원문과 결과는 `review-termination-abort-evidence/implementation/mac-retest-20261204-210722/`의 `precheck.json`, `full.log`, `skips.txt`, `result.json`에 보존했다.

Windows는 사용자가 장비 준비 시점을 알려주기로 했으므로 실기 NOT_TESTED를 유지한다. Phase05 승인 보류 사유는 유지하며 Phase06·commit·push·배포는 진행하지 않았다.


## Windows 실기 후속 검증 — 2026-12-05

source4를 변경하지 않고 Windows 11 Pro/NTFS에서 Python3.10.11·3.11.9·3.12.10을 실행했다. 각 버전 선별9회귀모듈과 잠금·경합·수용보충·native Windows검사 합계는 1,203실행 =1,194통과 +9조건부skip·최종 실패0이다. 실제 msvcrt 별도프로세스 잠금 대기/해제·단일terminal과 native junction 거부를3버전에서 확인했다. 각 버전 실제 symlink 회귀도 통과했다.

9skip은 FIFO·POSIX subprocess lock·POSIX 권한 검사 각1개씩3버전이며 native잠금은 별도로 실제 확인했다. Windows 전체 스위트나 모든 경합 조합의 전수 검증은 아니다.

양host 설치후보126 CLI단계(예상 거부exit2 포함)와 Critical이월 역사재생6 API, platform smoke30개도 확인했다. 설치probe는 `-I -X utf8` 조건이다. 초기fixture parent부재 및 부모/자식출력 인코딩 불일치는 제품변경 없이 테스트 준비를 보완하고 재실행했다. 원 실패와 보완내역은 보존했다. 원 driver summary의 초기FAIL은 유지하며 후속 성공을 합친 consolidated-summary가 최종 결과다.

전송565파일 전후·로컬제품29파일·설치payload19파일씩3환경 모두 해시 불일치0. 이 실행은 구현자의 실기 검증이며 새 독립 리뷰가 아니다. A14의 플랫폼 미실기 증거 공백은 해소했다. source4 독립 코드수용 판정은 유지하되 최종 사용자 인수는 별도이며 SAGE 자체 APPROVED/waiver를 발급하지 않았다. Phase06·commit/push·배포·전역설치갱신은 진행하지 않았다.

근거: worktree 부모 `review-termination-abort-evidence/implementation/windows-20261205-002842/`의 `report.md`, `consolidated-summary.json`, `installed-binding-result.json`, `received/results/`, `received/consumers/`.


## 출하 지시 반영 — 2026-12-05

사용자가 문서 갱신·커밋/PR·CI 확인 후 main 병합·릴리즈·위키 갱신을 순서대로 명시 지시했다. 이전 Phase05 보고 후 대기는 이 후속 지시로 종료한다. 이 변경의 독립 리뷰·플랫폼 근거와 승인 권위 분리는 유지하며 Phase06에서 개발 완료와 출하 검증을 구분한다. 원문 세션·원시 로그는 별도로 보존하고 공개 기록에는 SAGE 계약과 검증 범위만 담는다.

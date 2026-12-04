# 리뷰 종료·사용자 중단 복구 — 구현 설계

Cycle-Stem: review-termination-abort
Document-Language: ko
Status: DESIGN_BOUND

## 정본 연결

설계 정본 revision2와 최초 Codex/Claude·3차 Codex 설계 리뷰의 원 판정 및 처분은 별도로 보존했다. 공개 계약은 이 00~06 문서와 CLI·리뷰 사용 문서를 따른다. 아래는 구현 인터페이스와 범위를 연결하는 공개 요약이며, 비공개 설계 snapshot을 저장소 정본으로 참조하지 않는다. 수정 설계의 추가 외부 재리뷰를 수행했다고 주장하지 않는다.

## 변경 단위와 인터페이스

| 책임 | 파일·인터페이스 | 결속 |
|---|---|---|
| I1 판정 | runtime/loop_audit.py `_verdict_context`·`loop_verdict`·`convergence`; commands/review_loop.py 검산/조기·잔여 승인 | 실효 정책2의 open cfg/risk; Done Criteria·termination_enforce live |
| I2 writer/reader | loop_audit.py `abort_loop`·`_user_stop_issues`·취소 history·`_live_review_opens` | 기존 loop_close BLOCKED/USER_STOPPED, legacy seq 예외·canonical chain |
| 호환 쓰기 경계 | 새 sage/review_abort_compat.py | 실제 실행 runtime과 활성 설치 loop/Fast bytes 각각 대조; lazy engine import |
| Fast 원자 경계 | fast_cycle_audit.py no-live guard, loop open expected_fast_run_id | operation(있으면)→loop→Fast; 같은 lock 재획득 없음 |
| 소비/표시 | compact_reentry·ci_authority·CLI/i18n·CORE paired renders | 취소는 승인 아님; 손상 취소로 live run 숨기기 금지 |

## 복구와 비범위

정상 기존 교착은 새 코드에서 기록 재작성 없이 BUDGET_ITER close 또는 명시적 abort로 복구한다. Fast orphan은 review abort 후 Fast abort 재시도한다. 기존 손상 감사 자동 수리, 자동 2파일 terminal, 전역 설치 transaction은 추가하지 않는다. USER_STOPPED 기록 뒤 구형 reader 운영은 비호환이므로 upgrade 안내와 old-active runtime 거부를 시험한다.


## 출하 지시 반영 — 2026-12-05

사용자가 문서 갱신·커밋/PR·CI 확인 후 main 병합·릴리즈·위키 갱신을 순서대로 명시 지시했다. 이전 Phase05 보고 후 대기는 이 후속 지시로 종료한다. 이 변경의 독립 리뷰·플랫폼 근거와 승인 권위 분리는 유지하며 Phase06에서 개발 완료와 출하 검증을 구분한다. 원문 세션·원시 로그는 별도로 보존하고 공개 기록에는 SAGE 계약과 검증 범위만 담는다.

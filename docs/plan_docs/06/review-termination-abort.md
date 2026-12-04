# 리뷰 종료·사용자 중단 복구 — 개발 완료·출하 검증 범위

Cycle-Stem: review-termination-abort
Document-Language: ko
Risk Level: L3
Status: DEVELOPMENT_COMPLETE_RELEASE_AUTHORIZED

## 해결한 문제

SAGE 1.3.11에서 정책2의 `next`가 정당한 `BLOCKED/BUDGET_ITER`를 권고해도 close 검산이 거부하던 문제와, 사용자가 검토를 중단했을 때 열린 review run을 명시적으로 닫을 수 없던 문제를 수정했다. [#50](https://github.com/SeJonJ/SAGE/issues/50)의 SAGE 동작에만 범위를 둔다.

- 실효 정책2의 시작 cfg/risk를 공통 판정에 사용하고 정상 불완전 증거의 cap 종료를 허용한다. 거짓 cap·승인과 손상 증거는 계속 거부한다.
- `review-loop abort`는 기존 감사에 `BLOCKED/USER_STOPPED`를 기록한다. 사용자 사유·확인과 실제 이력을 보존하며 승인·cap 연장·지적 삭제를 하지 않는다.
- CLI/장부/CI/compact/Fast가 같은 중단 계약을 읽는다. Fast는 열린 동일 사이클 리뷰를 먼저 중단해야 종료할 수 있고 자동 이중 종료는 없다.
- 패키지와 활성 프로젝트 runtime의 호환성을 확인한다. 패키지 갱신 뒤 `sage upgrade --check`·`sage upgrade --apply`를 수행하며 새 중단 이력은 구형 reader로 계속 운영하지 않는다.

## 절차와 독립 검토

[00](../00/review-termination-abort.md) → [01](../01/review-termination-abort.md) → [02](../02/review-termination-abort.md) → [03](../03/review-termination-abort.md) → [04](../04/review-termination-abort.md) → [05](../05/review-termination-abort.md) → 06. 초기 00~03 작성 전 코드 착수의 절차 누락은03에 공개하고 이후 단계·QA·독립 리뷰를 복구했다. 사전 준수로 소급하지 않았다.

독립 QA 지적2건과 독립 구현 리뷰 지적5건·후속 표시 지적을 재현·반박·최소 재작업·독립 수정 확인으로 처리했다. source4의 미해결 필수 코드 finding은0이며 `ACCEPTABLE_WITHIN_REVIEWED_SCOPE`다. 후속 수정 확인은 새 전체 리뷰가 아니다. 설계 headless 리뷰와 구현 리뷰도 별개다. SAGE 자체 gate/audit/waiver는 엔진 자기 승인 권위로 쓰지 않았다.

## 실행 근거와 한계

| 환경·검사 | 관측 결과 |
|---|---|
| macOS Python3.11.6 전체119그룹 | 4,323실행 =4,309통과 +14조건부skip, 실패0; 12-04 재실행 확인 |
| macOS Python3.10 핵심 신규 회귀 | 43통과, skip0 |
| macOS 잠금·경합·수용보충 | 8통과 |
| Linux Python3.10.12 선별8모듈 | 336통과, skip0 |
| Windows 11 Pro/NTFS, Python3.10.11·3.11.9·3.12.10 | 선별9모듈+보충 총1,203실행 =1,194통과 +9skip, 최종 실패0 |
| Windows 실제 잠금·junction | 별도프로세스 대기/해제·단일terminal과 junction 거부 각3환경 확인; 위 수치에 포함 |
| Windows 양host 설치 후보 | 실제CLI126단계(예상exit2 거부 포함), API 역사재생6개, platform smoke30개 확인 |
| 검토 대상 결속 | source4제품29파일 불변, 전송565파일 전후 불일치0, 설치payload19파일씩3환경 해시 일치 |

Windows9skip은 각 버전 POSIX FIFO·POSIX lock subprocess·POSIX 디렉터리 권한 검사1개씩이다. Windows 잠금은 별도 native 실제 검사로 확인했다. 설치probe의 `-I -X utf8`는 명시UTF8 범위이며 기본 콘솔 전체 조합·Windows 전체 스위트·모든 경합 곱조합을 뜻하지 않는다. 초기 fixture 디렉터리/인코딩 오류와 재실행 성공을 구분해 보존했다. 실제 모델 리뷰어의 고의 실패는 시험하지 않았다.

source4 manifest SHA256: `24bf69b3d37e2f8746225b834094c4da0d9b260968e05861fe2976b11047ab29`. 과거1.3.11 표기 후보로 구현과 Windows 실기를 확인했으며, 1.3.12 출하에서는 버전3곳과 문서 변경을 별도로 결속한다. 기존 runtime 동작 검증을 새 버전 아티팩트 검증으로 자동 승계하지 않는다.

## 출하 권한과 상태

2026-12-05 사용자가 문서 갱신→커밋/PR→CI 확인/main 병합→릴리즈·위키 갱신을 명시 승인했다. 개발/플랫폼 검증을 마치고 Phase06 보고를 작성했다. 현재 commit의 CI·수동 macOS 호환성·fresh wheel과 공개 GitHub/PyPI 결과는 출하 단계에서 별도로 확인한다. 문서 작성만으로 미래 CI·게시를 성공으로 세지 않는다. 전역 사용자 설치본 갱신은 이 작업에 포함하지 않는다.

## 회고·잔여

초기 문서 선행 절차 누락과 테스트 환경 오류를 숨기지 않고 원 판정/후속 결과를 구분했다. 다음 엔진 변경도 00~03을 먼저 갖추고 한정 재현을 작성한 뒤 구현한다. 이번 변경은 새 상태기계 대신 공통 verdict·기존 writer/reader/lock을 재사용했다. 실제 모델 고의 실패·전체 Windows 스위트·현장 발생률은 미검증이며 이번 종료·중단 CLI 인수와 구분한다. 공개 요약에는 제품 계약만 두고 원시 세션은 별도 보존한다.

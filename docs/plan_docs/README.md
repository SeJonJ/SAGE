# SAGE 개발·검증 기록

이 디렉터리는 개발 당시의 계획과 실행 근거를 보존합니다. 과거 기록의 `COMPLETE`나 `APPROVED`를
다른 제품 hash의 승인으로 옮겨 쓰지 않습니다.

## 1.3.14 압축 후 재작업 스냅샷 선택

[00](00/compact-reentry-snapshot-selection.md) → [01](01/compact-reentry-snapshot-selection.md) → [02](02/compact-reentry-snapshot-selection.md) → [03](03/compact-reentry-snapshot-selection.md) → [04](04/compact-reentry-snapshot-selection.md) → [05](05/compact-reentry-snapshot-selection.md) → [06](06/compact-reentry-snapshot-selection.md).

[#54](https://github.com/SeJonJ/SAGE/issues/54)를 수정했습니다. 과거 리뷰가 남은 동일 사이클의 압축 복구를 macOS와 Windows 실기에서 확인했습니다.

## 1.3.13 한글 사이클·Fast 합본 인수 면제 발급

[00](00/acceptance-waiver-grant.md) → [01](01/acceptance-waiver-grant.md) → [02](02/acceptance-waiver-grant.md) → [03](03/acceptance-waiver-grant.md) → [04](04/acceptance-waiver-grant.md) → [05](05/acceptance-waiver-grant.md) → [06](06/acceptance-waiver-grant.md).

[#52](https://github.com/SeJonJ/SAGE/issues/52)의 두 발급 결함을 수정했습니다. macOS·Windows 11의 CLI와 설치 훅 검증을 Phase 04에 기록했습니다.

## 1.3.12 리뷰 종료·사용자 중단 복구

[00](00/review-termination-abort.md) → [01](01/review-termination-abort.md) → [02](02/review-termination-abort.md) → [03](03/review-termination-abort.md) → [04](04/review-termination-abort.md) → [05](05/review-termination-abort.md) → [06](06/review-termination-abort.md).

정상 BUDGET_ITER 종료와 명시적 미승인 USER_STOPPED, Fast 종료 순서·runtime 호환 갱신을 구현했다. macOS 전체·Linux 선별·Windows3Python 실제 잠금/CLI/설치후보 검증을 구분한다. 독립 검토·플랫폼 검증·현재 commit CI·게시 결과는 별도 근거다.

## 1.3.11 Critical P2 최종 일괄 판단

[00](00/critical-p2-final-review.md) → [01](01/critical-p2-final-review.md) → [02](02/critical-p2-final-review.md) → [03](03/critical-p2-final-review.md) → [04](04/critical-p2-final-review.md) → [05](05/critical-p2-final-review.md) → [06](06/critical-p2-final-review.md).

신규 blocking run에서 Critical 자동 수정 금지·활성 origin 이월을 유지하며 P0/P1 해결 뒤 완전 확인1회→최종 미해결 일괄 판단으로 진행합니다. 기존 제품 회귀·독립 검토, Windows 관련 선별 검증, Claude P1 흐름과 Codex Critical-only 핵심 실제 모델 관찰을 구분해 보존했습니다. Phase06 종료와 현재 PR CI·병합·릴리스 상태는 서로 다른 근거입니다.

## 1.3.10 연속 실행·압축 복구

[완료·검증 범위](06/compact-continuity.md)는 #46의 정상 Phase04→05 대기 제거, snapshot 검증 후 현재 workflow 복구, macOS·Windows의 한정 native 관측과 잔여를 기록합니다. Windows 예제의 독립 리뷰 APPROVED는 SAGE 엔진이나 릴리스 승인이 아닙니다.

## 1.3.9 EGM 계획 맥락 검토 개발 기록

[00](00/egm-plan-review.md) → [01](01/egm-plan-review.md) → [02](02/egm-plan-review.md) → [03](03/egm-plan-review.md) → [04](04/egm-plan-review.md) → [05](05/egm-plan-review.md) → [06](06/egm-plan-review.md).

기본 OFF·실제 L2/L3·명시 계획/원천·같은 호스트 새 프로세스1회·원시 JSON 저장·사람 처분을 구현했습니다. E01~E12와 외부 독립 검토를 완료했고 Windows는2026-11-20 다시 확인했습니다. cycle 종료는 커밋/원격 반영·CI·main 병합·릴리스·실제 사용자 설치와 별개입니다. 비정상 native frame과 부분 계측의 비차단 한계는05/06에 남깁니다.

## CI macOS 호환성 검사 실행 시점 분리

[00](00/ci-macos-compat.md) → [01](01/ci-macos-compat.md) → [02](02/ci-macos-compat.md) → [03](03/ci-macos-compat.md) → [04](04/ci-macos-compat.md) → [05](05/ci-macos-compat.md) → [06](06/ci-macos-compat.md).

일반 제거 검사4조합과 배포 전 수동 macOS2조합으로 나눴다. 기존 검사와 Windows 조건·게시 흐름은 유지한다. 로컬 검증·독립 검토를 완료했으며 새 수동 버튼과 GitHub-hosted 결과는 main 반영 뒤 확인한다. EGM 마감 commit0081e58을 기반으로 한 별도 CI 브랜치의 기록이다.

## 1.3.8 Q00 제한 적용

[00](00/q00-evidence-adoption.md) → [01](01/q00-evidence-adoption.md) → [02](02/q00-evidence-adoption.md) → [03](03/q00-evidence-adoption.md) → [04](04/q00-evidence-adoption.md) → [05](05/q00-evidence-adoption.md) → [06](06/q00-evidence-adoption.md).

요구 출처·QA 기대값·검증 근거를 기존 흐름에 보완했다. Windows portable 경로의 사용자 runner 보존 결함도 수정했다. macOS4,186회귀와 Windows42targeted executions·24ownership subcases·9설치·10platform smoke를 구분해 보존한다. 전체 Windows 회귀·실제 모델 앱cycle을 검증했다고 주장하지 않는다. 문서 감사·버전 반영 뒤의 CI/배포는 PR/tag 결과로 확인한다.

## Overlay 전달·통합·복구 당시 기록 (1.3.7)

아래는1.3.7 배포 준비 당시의 기록이다. 2026-11-15 당시 후보는 [overlay 복구 경계 완료 기록](06/overlay-recovery-boundary.md)입니다.
이전 통합본은 PR #37/#38로 main에 병합됐지만 1.3.7 태그·PyPI 출하는 후속 오류 수정 때문에
보류됐습니다. 이번 후보는 그 main을 기준으로 세션 봉쇄 해소·적용 전 검사·host 검증을 보완했습니다.
사용자는 이번 사이클 종료·문서 갱신·커밋/푸시·머지·릴리즈를 명시 승인했습니다.

| 기록 | 적용 범위 | 판정 |
|---|---|---|
| [현재 00](00/overlay-recovery-boundary.md)·[03](03/overlay-recovery-boundary.md)·[04](04/overlay-recovery-boundary.md) | 현재 복구 후보의 C1–C6와 추가 보완·[영수증](04/overlay-recovery-boundary.validation.json) | Mac 회귀, 실제 모델 대표 사례, Windows 11 실기기 검증 완료 |
| [현재 05](05/overlay-recovery-boundary.md)·[06](06/overlay-recovery-boundary.md) | 고정 source의 same-runtime 리뷰와 후속 실행 근거 | 3라운드 완료, 최종 APPROVED, 개발 사이클 종료 |
| [Overlay 단독 05](05/overlay-context-delivery.md)·[06](06/overlay-context-delivery.md) | 이전 overlay 전달 후보 | 당시 hash의 독립 승인·완료 기록 |
| [통합 05](05/overlay-issue36-integration.md)·[06](06/overlay-issue36-integration.md) | 이전 #36 통합 후보·Windows checklist 수정 | 해당 단계의 승인·완료 기록; 현재 후보에 자동 상속하지 않음 |
| [이전 플랫폼 검증](04/platform-validation.md)·[원문](04/windows-phase4-paths.validation.json) | 2026-11-07~11의 후보 | 이전 실행 실패·수정·scope를 보존 |

개발 사이클 종료와 배포는 별도입니다. 실제 머지·배포 상태는 현재 PR의 정확한 commit checks와
[릴리즈](https://github.com/SeJonJ/SAGE/releases/tag/v1.3.7), PyPI에서 확인합니다. 문서 작성 당시
아직 실행하지 않은 CI/게시를 성공 실적으로 미리 세지 않습니다.

## 해석할 때 주의할 점

- 테스트 실행 완료와 전체 통과는 다릅니다. Windows 전체 회귀는 전부 통과하지 않았습니다.
- 설치 CLI·hook 프로토콜 검증과 실제 Claude/Codex 모델의 새 대화 세션 검증을 구분합니다.
- CI 성공은 독립 L3 승인, Windows 데스크톱 전체 검증, 사용자 최종 인수나 출시 승인을 대신하지 않습니다.
- 원자료의 로컬 경로·로그 hash는 당시 근거를 추적하기 위한 정보입니다. 재현 가능한 공개 요약은
  플랫폼 검증 문서와 저장소의 테스트·CI 스크립트를 함께 읽습니다.

2026-11-10 재개 리뷰는 이전 비용을 보존한 새 원장으로 수행했습니다. 컴파일 예외 진단1건을
최소 수정했고, Python3.12에서 확인한 새 테스트의 인터프리터 가정도 수정했습니다.
제품 기능 범위는 확대하지 않았으며 2e79f77의 독립 승인을 완료했습니다. 새 리뷰 사용량은365,312/400,000토큰입니다. 후속 문서 head CI는 PR에서 확인합니다. [검토 원문과 비용](05/overlay-issue36-integration.review.json)을 함께 보존합니다.

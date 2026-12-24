# SAGE 문서

[English](README.en.md) | [프로젝트 README](../README.md)

필요한 작업에 따라 아래 문서부터 읽으세요.

| 대상 | 시작 문서 |
|---|---|
| 처음 설치하는 사용자 | [퀵스타트](quickstart.md) |
| 매일 CLI를 사용하는 개발자 | [CLI 레퍼런스](cli-reference.md) |
| 팀 공유 지침과 Git 제외 개인 지침을 나누는 개발자 | [개인 overlay·수동 이행](cli-reference.md#개인-overlay) |
| 표준·Fast overlay의 자동 공급과 한도를 확인하는 개발자 | [대상별 문맥 공급](ARCHITECTURE.md#대상별-overlay-문맥-공급) |
| 프로젝트 정책을 설정하는 관리자 | [Profile 레퍼런스](profile-reference.md) |
| Phase 05 리뷰 방식과 비용을 이해하려는 개발자 | [교차 리뷰](cross-review.md) |
| 사이클 연속 실행과 압축 후 복구를 확인하는 개발자 | [상태 보존·압축 복구](context-recovery.md) |
| 설치·실행 오류를 해결하는 사용자 | [문제 해결](troubleshooting.md) |
| SAGE에 기여하는 개발자 | [Architecture](ARCHITECTURE.md) |
| 생성물 위치·소유권과 커밋 대상을 확인하는 개발자 | [Artifacts](ARTIFACTS.md) |
| 릴리스 가능 여부를 판단하는 관리자 | [릴리스 준비 상태](release-readiness.md) |

## 거버넌스 하네스

`docs/sage_harness/`는 설치되는 hook·agent·skill·MCP spec과 manifest의 정본입니다. 일반 사용자
설명서가 아니라 SAGE 엔진과 생성기가 소비하는 자산이므로 직접 구조를 바꿀 때는 `sage generate`와
`sage validate`를 함께 실행해야 합니다.

## 에이전트 프레임워크

엔진 저장소의 정본은 `templates/core/framework/docs/agent/`에 있습니다. `sage install`은 그 내용을
설치 대상 저장소의 `docs/agent/`로 배포합니다. 프로젝트별 정책은 설치된 파일을 직접 수정하지 않고
`sage/project-profile.yaml`과 프로젝트 소유 governance 문서에 둡니다.

## 개발 검증 기록

[계획·검증 기록 인덱스](plan_docs/README.md)는 overlay 단독·#36 통합·후속 복구 후보의 승인 범위를
구분합니다. 플랫폼 테스트, 현재 PR의 CI, 독립 리뷰, 릴리스 승인은 각각 별도 근거입니다.

## 1.3.8 요구·검증 근거

[계획·검증 기록](plan_docs/README.md)에서 Q00 원칙의 제한 적용, Windows runner 보존 수정, 검증 범위와 잔여를 확인합니다. 새 runtime·DB·자동 수정 루프를 도입하지 않았습니다.

## 1.3.9: 계획 맥락 검토

구현 전 계획과 명시 원천을 새 맥락에서 대조하는 선택 기능입니다. [CLI 사용법](cli-reference.md#구현-전-계획-맥락-검토), [공유 설정](profile-reference.md), [개발 완료·검증 범위](plan_docs/06/egm-plan-review.md)를 확인하세요. 기본 OFF이며 기존 Phase05 독립 리뷰를 대체하지 않습니다. 1.3.9에 포함됩니다.

## 1.3.10: 연속 실행과 압축 복구

정상 Phase04→05에서 추가 입력을 기다리지 않고, 호스트 압축 후 기존 문서·snapshot을 검증해 현재 workflow를 이어갑니다. [사용법](context-recovery.md)과 [플랫폼별 검증·잔여 제한](plan_docs/06/compact-continuity.md)을 구분해 확인하세요.

## 1.3.11: Critical P2 최종 일괄 판단

Critical P2 자동 수정 금지를 유지하면서 P0/P1 해결 후 확인 리뷰1회와 최종 미해결 일괄 판단을 진행합니다. [리뷰 흐름](cross-review.md), [공유 정책](profile-reference.md), [진행·최종 결정 CLI](cli-reference.md), [완료와 실제 검증 범위](plan_docs/06/critical-p2-final-review.md)를 확인하세요.

## 1.3.12: 리뷰 종료·사용자 중단 복구

권고한 정상 `BLOCKED/BUDGET_ITER` 종료와 미승인 `USER_STOPPED` 중단을 제공합니다. [사용·Fast 순서](cross-review.md), [오류 복구](troubleshooting.md), [플랫폼 검증 범위](plan_docs/06/review-termination-abort.md)를 확인하세요. 패키지와 프로젝트 자산을 함께 갱신합니다.

## 1.3.14 압축 후 재작업 스냅샷 복구

같은 사이클에 재작업 전후의 스냅샷이 함께 남아 있을 때 현재 문서와 리뷰 이력에 맞는 경계를 복구합니다. [복구와 업그레이드 절차](context-recovery.md)와 [개발·검증 기록](plan_docs/06/compact-reentry-snapshot-selection.md)을 확인하세요.

## 1.3.13 한글 사이클·Fast 합본 인수 면제

[CLI 예시](cli-reference.md#인수-면제-발급), [발급 오류 해결](troubleshooting.md#한글-사이클이나-fast-합본에서-인수-면제-발급이-거부됨), [macOS·Windows 실기 결과](plan_docs/04/acceptance-waiver-grant.md)를 확인하세요.

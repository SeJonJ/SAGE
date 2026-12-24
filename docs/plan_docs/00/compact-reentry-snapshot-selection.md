# 압축 후 복구 스냅샷 선택 — 기본 계획

Cycle-Stem: compact-reentry-snapshot-selection
Document-Language: ko
Risk Level: L3
Done-Criteria-Revision: 1
Status: DEVELOPMENT_COMPLETE

## 1. 범위와 권한

[#54](https://github.com/SeJonJ/SAGE/issues/54)의 통합 수정을 별도 워크트리에서 수행한다. 재작업 시작, 새 리뷰 전, 리뷰 중 갱신, 종료 직후, 정상 상위 경계 복귀를 같은 변경으로 검증한다. Codex 구현, Claude Opus 5.6 cross-review, macOS 확인까지 진행하고 Windows 실행 대기로 보고한다. 엔진 개발의 판단은 독립 테스트와 외부 리뷰에 둔다. 운영 자료는 테스트에 복제하지 않는다.

## 2. 경계

기존 명시 복구·패킷 스키마·감사 기록·ASK/STOP·승인을 유지한다. 자동 안내의 선택을 수정한다. Phase06과 출하 작업은 Windows 결과를 확보하기 전 진행하지 않는다.

## 5. Done Criteria

- [x] CR-01: 재작업 전후와 리뷰 전·중·종료 중 유효한 현재 경계 선택
- [x] CR-02: 정상 전진, 다른 사이클, Standard/Fast 경계와 명시 복구 대조
- [x] CR-03: 손상·모호성·상태 변경·부분 갱신에 대한 거절과 감사 불변
- [x] CR-04: 양 호스트 설치, macOS 인수 시험·전체 훅 회귀, 별도 Windows 실기 통과. 실제 호스트 자동 압축과 복구 실행 주체는 04에 기록했다.

## 6. Done Criteria Revision Log

| 개정 | 사유 |
|---|---|
| 1 | 이슈 #54와 통합 인수 기준 CR-01~04 연결 |

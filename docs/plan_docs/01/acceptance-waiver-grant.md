# 인수 면제 발급 복구 — 요구사항과 인수 기준

Cycle-Stem: acceptance-waiver-grant
Document-Language: ko

## 요구사항

표준 사이클과 Fast 합본 모두 기존 Phase 01 필수 항목에 명시적 면제를 발급한다. 같은 이름을 발급·감사 조회·사용에 적용한다. 사용자 지정 Phase 경로를 존중하고, Phase 00 설정이 없는 표준 발급을 보존한다.

## Acceptance Matrix

| ID | 사용자 요구 | 증거 | 책임 | 필수 |
| --- | --- | --- | --- | --- |
| A1 | 한글 표준과 영문·한글 Fast에서 발급과 소비 | 실제 CLI·보고 훅과 JSONL grant/use, NOT TESTED 유지 | 구현·QA | yes |
| A2 | 기존 표준과 종전 감사 호환 | ASCII 대조군, 기존 별도 Phase 01과 사용자 지정 glob, 기존 감사 회귀 | 구현·QA | yes |
| A3 | 잘못된 후보를 승인하지 않고 관련 없는 문서는 격리 | 무효 이름·비필수 ID·대상 중복과 파싱 오류·다른 사이클·기존 관문 회귀 | 구현·QA | yes |
| A4 | 구버전 관리 훅에 새 형식 기록 금지 | 쓰기 전 거부·기존 대장 동일, 자산 갱신 후 후보 휠과 훅 소비 | 구현·QA | yes |

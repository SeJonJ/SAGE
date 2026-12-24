# Changelog

## 1.3.14 — 2026-12-25

- 같은 사이클에 과거 Phase05와 재작업 후 유효한 Phase04가 함께 있을 때, 자동 압축 복구에서 현재 경계를 선택합니다.
- 새 리뷰 전, 열린 리뷰 중 스냅샷 갱신, 종료 직후, 정상 Phase05·06의 경계를 문서 결속과 감사 이력으로 구분합니다. 판단 근거가 모호하거나 패킷이 손상되면 복구를 중단합니다.
- 패키지를 올린 뒤 `sage upgrade --check`로 계획을 확인하고 [프로젝트 자산 갱신 절차](README.md#업그레이드)를 따르세요. [복구 절차](docs/context-recovery.md)와 [macOS·Windows 검증 범위](docs/plan_docs/04/compact-reentry-snapshot-selection.md)를 확인하세요.

## 1.3.13 — 2026-12-13

- `sage acceptance-waiver grant`에서 한글을 포함한 Cycle-Stem으로 면제를 발급할 수 있습니다.
- Fast 합본의 Phase 01에 있는 필수 인수 ID로도 면제를 발급할 수 있습니다.
- 패키지를 올린 뒤 `sage upgrade --check`와 `sage upgrade --apply`로 프로젝트 자산을 갱신하세요. [명령 예시](docs/cli-reference.md#인수-면제-발급)와 [플랫폼별 검증 범위](docs/plan_docs/04/acceptance-waiver-grant.md)를 확인하세요.

## 1.3.12 — 2026-12-05

- 정책2 리뷰에서 부분 렌즈·미탐색 상태로 반복 상한에 도달하면 권고와 같은 `BLOCKED/BUDGET_ITER` 종료를 허용합니다. 시작 설정에 맞춘 검산과 구체적인 증거 부족 안내를 제공합니다.
- 사용자 의사를 명시하는 `sage review-loop abort`를 추가합니다. 중단은 미승인이며 미해결 지적·실제 사용량·사이클 한도를 보존합니다.
- 살아 있는 리뷰가 있으면 Fast 중단·정상 종료를 거부합니다. 리뷰를 먼저 중단한 뒤 Fast 중단을 다시 실행하세요. Fast 리뷰 시작의 렌즈·활성 run 결속도 검사합니다.
- 새 중단 기록 전 패키지/활성 프로젝트 자산의 호환성을 확인합니다. 패키지 갱신 뒤 `sage upgrade --check`와 `sage upgrade --apply`가 필요하며, 새 중단 이력을 구형 reader로 계속 운영하지 마세요.
- README와 한영 사용·설계·복구 문서를 갱신했습니다. macOS 전체 회귀, Linux 선별 회귀, Windows 11 Python 3.10·3.11·3.12의 종료·중단·잠금·설치 후보 검증을 완료했습니다. 검증 범위와 한계는 [완료 기록](docs/plan_docs/06/review-termination-abort.md)에 구분했습니다.

## 1.3.11 — 2026-12-01

- 신규 `converge_on: blocking` 리뷰에서 Critical P2 발견만으로 중간 대기하지 않습니다. P0/P1과 다른 자동 재작업 차단을 해결한 뒤 완전한 확인 라운드1회를 거쳐 최종 미해결 목록만 사용자에게 묻습니다.
- Critical P2 자동 수정 금지를 유지하고, 활성 지적의 origin·반박·재분류·수정확인 근거를 보존합니다. 발견 누락이나 빈 라운드로 이전 지적을 지울 수 없습니다.
- 최종 claim·round 결속으로 오래된 결정과 조기 승인·모순된 종료를 거부합니다. CLI·잠금 writer·감사-only CI가 같은 판정을 사용합니다.
- 기존 run·`all`·전 P2 차단·예산·라운드 상한·Fast 최소 및 승인 조건은 유지합니다. 새 사용자 설정이나 자동 상한 연장은 추가하지 않습니다.
- README와 한영 사용·설계 문서를 갱신하고, 관련 Windows fixture의 경로·줄바꿈 처리를 보완했습니다. 검증 범위와 실제 모델 관찰의 한계는 [완료 기록](docs/plan_docs/06/critical-p2-final-review.md)에 남겼습니다.
- 패키지 업그레이드 뒤 `sage upgrade --check`와 `sage upgrade --apply`로 프로젝트 자산을 갱신하세요. 이미 열린 리뷰 run은 원래 정책을 유지합니다.

새 릴리즈 노트는 반드시 한글로 작성합니다.

## 1.3.10 — 2026-11-28

- 정상 Phase04 QA 완료 뒤 `/compact` 또는 `continue` 입력을 기다리던 지침을 제거했습니다. 상태를 저장하고 독립 리뷰로 이어갑니다.
- 계획·사이클·구현·리뷰의 압축 복구 지침을 맞췄습니다. 현재 workflow와 문서·snapshot을 검증하며, 기존 ASK·차단·승인·완료 조건을 유지합니다.
- 복구 안내의 경로·인자 인용과 크기 한도를 보완하고, 읽기 실패를 snapshot 부재로 오인하지 않도록 수정했습니다. 선언·감사 읽기 실패 뒤 부재 안내가 함께 나오던 모순도 보완했습니다. compact 문맥 병합이 넘치면 현재 지침 무효화와 고정 중단 안내를 보존합니다.
- macOS·Windows의 양 호스트에서 실제 자동 압축 후 기획 복구를 한정 관측했습니다. Windows 전체 회귀·모든 단계의 연속 실행을 보장하지 않으며 PowerShell 경로·출력 제한은 남습니다. [검증 결과와 한계](docs/plan_docs/06/compact-continuity.md)를 확인하세요.

## 1.3.9 — 2026-11-20

- EGM 기반 구현 전 계획 맥락 검토를 추가했습니다. 명시한 계획·원천을 같은 호스트의 새 프로세스에서 검토하고 입력 해시·실제 사용량·원시 JSON을 기록합니다.
- 기본값은 비활성화이며, 검토 결과의 반영·보류·반박은 사람이 결정합니다. 기존 Phase04/05/06 승인 경계는 유지합니다.
- Claude·Codex의 표준/Fast 계획 흐름에 연결하고 한영 사용 문서를 정리했습니다. 검증 범위와 남은 한계는 [완료 기록](docs/plan_docs/06/egm-plan-review.md)에 구분했습니다.

## 1.3.8 — 2026-11-17

- Keep requirement sources visible through planning and QA; use approved contracts to derive expected results.
- Distinguish executed and skipped checks. Zero executions now report `NO_EVIDENCE` while existing exit codes remain unchanged.
- Preserve missing required evidence as `NOT TESTED` and keep Standard, Fast and rework interpretations aligned.
- Preserve project-owned verification runners during force installation on Windows when profiles use portable `/` spelling for the supported current/legacy paths.
- Update Korean/English manuals and installed framework guidance. See the [verification and upgrade notes](docs/plan_docs/06/q00-evidence-adoption.md) for scope and remaining limits.

Earlier release notes are preserved on [GitHub Releases](https://github.com/SeJonJ/SAGE/releases).

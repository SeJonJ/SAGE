# Changelog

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

# 압축 후 복구 스냅샷 선택 — 검증

Cycle-Stem: compact-reentry-snapshot-selection
Document-Language: ko
Risk Level: L3
Done-Criteria-Revision: 1
Status: MAC_AND_WINDOWS_VERIFIED

## 현재 검증 대상

- 기준 커밋 `9cfc082ebfe69ffa814267f7d9075a1f9da737ea`
- 6차 리뷰 대상 diff SHA-256 `edf11fc4ca90e8000ac4012314d1e07e98a9ee064958a0009f979693bf288bfd`
- 후보 wheel SHA-256 `82889b68792cebf6625e9e28cdb4f2c451e2e7ea4d42f6ccc94c52d2d4ecad5b`
- macOS 27.2.1, Python 3.11.6. 개발 워크트리, 고정 회귀 소스, 설치 wheel의 CLI·패킷·SessionStart 코드 바이트를 대조했다.

## 인수 결과

| ID | 판정 | 근거 |
|---|---|---|
| CR-01 | PASS | 새 리뷰 전의 02/04, 열린 리뷰 중 갱신 04, 종료 직후 04, 새 05/06을 설치 훅에서 각각 확인했다. 리뷰 문서만 바뀐 BLOCKED 재작업, 연속 재작업과 과거 리뷰 기록 부재도 집중 회귀에서 검증했다. |
| CR-02 | PASS | 정상 상위 경계와 수동 지정 복구를 보존했다. Fast 원장과 후속 리뷰가 있는 회귀를 확인했다. 별도 설치 시험에서 실제 Fast 합본을 열고 양쪽 훅의 합성 입력으로 00을 복구했으며 두 원장이 유지됐다. |
| CR-03 | PASS | 손상·동률 저장·미래 저장·감사 시각 역전·무효 Fast·513개 후보·게시 전 프로필/문서/원장/후보 변경에서 중단했다. 새 훅과 공개 1.3.13 CLI 조합은 자동 명령 rc 2와 명시 패킷 rc 0을 확인했다. |
| CR-04 | macOS·Windows PASS | macOS에서 Claude·Codex 설치 훅의 합성 SessionStart 12회 중 12회가 예상 패킷을 복구했고 원장 변경은 0건이다. 실제 자동 압축은 Claude 1회, Codex 3회가 관측됐다. 양 세션의 복구 도우미가 현재 04와 기존 활성 run을 확인했다. 같은 wheel의 Windows 실기 결과는 아래에 기록했다. |

## 증거

로컬 증거 디렉터리 `evidence-54-compact-reentry`의 다음 파일을 사용한다.

- `mac-r6/report.json`과 `mac-r6-binding.json`에 설치·wheel 결속을 보존했다.
- `mac-r6-native/{claude,codex}/native-report.json` 및 같은 폴더의 `native-verified.json`에 실제 이벤트와 검증된 경계를 보존했다. 실제 압축은 열린 리뷰의 현재 04 복구를 검증한 범위다.
- `mac-r6-fast/report.json`, `mac-r6-mixed-install.json`, `mac-r6-additional-probes.json`에 별도 대조를 보존했다. Fast 실제 모델 자동 압축은 이번 실행 범위에 없다.
- `mac-reviewed-r6-hook-regression.log`의 전체 훅 회귀는 111개 실행 구간, 4,363건 집계, 통과 4,349건·조건부 skip 14건·실패 0건·runner exit 0이다. 집중 시험은 context 73건 중 통과 71건·조건부 skip 2건, compact hook 28건 통과다. 집중 시험 수는 전체 회귀에 더하지 않았다.
- `mac-r6-platform-smoke.log`의 macOS 플랫폼 smoke는 10건 통과·실패 0건이다.
- `sage-54-windows-ready.zip`에 이 wheel과 Windows 시험 스크립트·매니페스트를 묶었다.

## Windows 실기 · 2026-12-25

Windows 11 Pro x64 (빌드 26300, NTFS), Python 3.11.9, Git for Windows 2.55.0에서 동일 wheel SHA-256을 검증한 뒤 새 venv에 설치했다.

| 검증 | 실측 결과 |
|---|---|
| 설치 훅 복구 | Claude 6/6, Codex 6/6. 재작업 02부터 정상 06까지 예상 패킷과 일치하며 원장 변경 0건. |
| 관련 소스 회귀 | context·compact·Fast 128건 중 122건 통과, 플랫폼 조건 skip 6건, 실패 0건. |
| 플랫폼 스모크 | 10건 통과, 실패 0건. |
| Windows 경로·Fast | 양 호스트에서 한글 Cycle-Stem과 공백 경로의 PowerShell 안내, 대소문자가 다른 명시 root, 실제 NTFS junction 거절, Fast 합본 00 복구를 확인했다. 원장 변경 0건. |
| 실제 자동 압축 | Claude Code 2.1.251에서 자동 compact 1회, Codex CLI 0.151.0에서 대표 실행 1회와 별도 실행 4회를 관측했다. 양 호스트에서 훅이 내보낸 명령으로 현재 04·기존 활성 리뷰·감사 원장 해시 불변을 확인했다. Claude는 세션이 도우미를 실행했다. Codex는 셸 정책으로 세션 내 도우미 호출이 제한되어 시험 러너가 기록된 실제 훅 안내로 복구를 실행했다. |

설치 훅·선별 회귀·스모크 원문은 `windows-execution/windows-deterministic-evidence.zip`에 보존했다. Claude와 Codex의 실제 이벤트와 복구 영수증은 각각 `windows-execution/native-r3/claude/`, `windows-execution/native-r7/codex/`, 보충 Codex 실행은 `windows-execution/native-r5/codex/`에 있다. 같은 wheel과 리뷰 diff를 대조한 종합 결과는 `windows-execution/windows-final-report.json`이다.

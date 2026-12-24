# 사이클 연속 실행과 압축 복구

[English](context-recovery.en.md) · [문서 인덱스](README.md)

1.3.10부터 정상적인 Phase04 QA가 끝나면 상태를 저장하고 바로 Phase05 독립 리뷰로 진행합니다.
`/compact` 실행이나 `continue` 입력은 이 전환의 필수 조건이 아닙니다.

1.3.14는 재작업 전후 스냅샷이 함께 남은 경우의 복구 선택을 수정합니다. 기존 프로젝트에서는 패키지를 갱신한 뒤 `sage upgrade --check`로 계획을 확인하세요. 설치·생성 자산에 예상한 버전 차이만 있고 차단 사유가 없다면 `sage upgrade --apply --force`로 갱신합니다. 다른 차단 사유가 있으면 [업그레이드 복구](troubleshooting.md)를 확인하세요.

## 일반적인 실행 흐름

1. `/sage-cycle` 또는 `$sage-cycle`로 승인된 사이클을 진행합니다.
2. 완료한 단계의 결과·결정을 phase 문서에 남기고, 설정이 켜져 있으면 snapshot을 저장합니다.
3. 정상 QA가 완료되면 추가 사용자 메시지를 기다리지 않고 독립 리뷰로 넘어갑니다.
4. 대화가 길어져 호스트가 자동 압축하면 저장된 문서를 검증·복원하고 진행 중이던 작업을 이어갑니다.

압축 시점은 Claude Code·Codex 런타임이 정합니다. SAGE가 Phase04마다 압축 API를 호출하거나
자동 압축 설정을 대신 바꾸지는 않습니다. 사용자가 수동 압축한 경우에도 같은 복구 조건을 적용합니다.

## 보존 설정과 복구 조건

`sage/project-profile.yaml`의 `context_management.compaction.enabled`는 기본 `true`이며
단계 snapshot 보존을 제어합니다. 대기를 없애려고 이 값을 끄면 snapshot 지원도 영향을 받습니다.
새로운 “대기 해제” 설정은 필요하지 않습니다([설정 레퍼런스](profile-reference.md)).

압축 후에는 다음 근거를 확인합니다.

- 진행 중이던 workflow와 cycle을 먼저 식별합니다. 단독 계획 작업을 구현 작업으로 바꾸지 않습니다.
- snapshot이 있으면 hook이 제시한 `sage context restore --active-cycle=STEM`을 실행하고
  출력된 briefing을 읽습니다. 현재 감사 상태와 저장된 단계 경계를 대조해 후보를 선택하고
  문서·profile·manifest 결속을 검사합니다. 직접 지정한 패킷은 `--snapshot PATH`로 검증할 수 있습니다.
- 현재 phase 문서·현재 overlay catalog·열린 리뷰 run을 다시 읽어 실제 다음 작업을 결정합니다.
  snapshot의 `Next-Phase`만으로 완료 여부나 실행 권한을 판단하지 않습니다.
- 해당 cycle의 snapshot이 실제로 없을 때만 문서 기반 복구 경로를 사용합니다. 손상·stale·읽기 실패를
  부재로 취급하거나 파일을 삭제해 우회하지 않습니다.

문서·bound 입력이 바뀌거나 리뷰 rework 라운드가 끝나면 다음 작업 전에 마지막 실제 완료 경계의
snapshot을 갱신합니다. 갱신은 재QA 완료나 리뷰 승인을 뜻하지 않습니다.
문서 수정 뒤 snapshot 갱신 전에 압축되면 stale 검사로 중단될 수 있습니다. 이를 우회해 자동 진행하지 않습니다.
이미 승인된 사이클에서 과거 리뷰 문서만 바꿨고 후속 리뷰 근거가 아직 없으면 자동 선택이 멈출 수 있습니다.
계속할 권한과 현재 완료 경계를 확인한 뒤, 현재 자료와 결속된 패킷을 `--snapshot PATH`로 검증할 수 있습니다.
파일에 기록하지 않은 대화 결정은 복구되지 않을 수 있으므로 중요한 결정은 즉시 문서에 남기세요.

## 여전히 멈추는 경우

모호한 cycle·workflow, 손상되거나 오래된 snapshot, 검증 실패, 현재 catalog 문제,
기존 `ASK`·`BLOCKED`, 리뷰 예산·반복 상한은 중단 사유입니다. 필요한 사용자 판단은 유지합니다.
단독 `sage-plan`의 구현 전 사용자 확인, Phase06의 증거·writeback·retro·완료 조건도 그대로입니다.
압축은 새 승인이나 Fast 전환 권한이 아닙니다. SAGE 작업이 아니었다면 복구 안내만으로 사이클을 시작하지 않습니다.

복구 안내를 출력한 사실은 모델의 준수나 모든 단계의 연속 실행을 결정론적으로 보장하지 않습니다.
기존 독립 gate는 계속 검사합니다.

## Windows에서 확인할 점

일반 CLI·설치 hook은 기존 Windows 지원 범위를 유지합니다. 자동 안내는 cycle stem을 인자로
사용합니다. `--snapshot PATH`로 직접 경로를 지정할 때 공백이 있는 경로는 사용하는 셸의 규칙으로
인용하세요.

PowerShell 5.1의 native 출력·리다이렉션은 cp949/UTF16로 처리될 수 있습니다. 파일이 생겼거나
부모 프로세스가 exit0이라고 해서 리뷰 성공으로 판단하지 말고 실제 reviewer 상태와 원문을 확인하세요.
테스트의 UTF8 모드 통과와 기본 환경 전체 통과도 다릅니다.

검증한 호스트 버전·실제 자동 압축 횟수·Windows 시험 구성 보정 및 남은 제한은
[개발·검증 기록](plan_docs/06/compact-continuity.md)에 구분합니다.

## 명시적으로 중단한 리뷰의 복구 (1.3.12)

정상 `BLOCKED/USER_STOPPED` run은 종료 이력이며 compact의 활성 run 후보에서 제외됩니다. 중단한 run에 round·decision·close를 추가하지 않습니다. 다시 검토하려면 같은 stem에서 새 run을 열되 과거 지적·사용량·사이클 상한을 유지합니다. 손상된 중단 기록을 정상 종료로 처리하지 않으며 다른 정상 live run의 모호성도 유지합니다. Fast가 아직 열려 있으면 리뷰 중단 뒤 Fast 중단을 명시적으로 재시도합니다([중단 순서](cross-review.md)).

# 1.3.10 연속 실행·압축 복구 개발·검증 기록

Cycle-Stem: compact-continuity
Document-Language: ko
Risk Level: L3
Done-Criteria-Revision: 1

관련: [버그 #46](https://github.com/SeJonJ/SAGE/issues/46), [사용법](../../context-recovery.md),
[기록 인덱스](../README.md).

## 변경과 승인 경계

- 정상 Phase04 QA 후 상태를 저장하고 Phase05로 진행하도록 spec/render의 의무 대기를 제거했다.
- plan/cycle/team/review의 active-workflow 복구·문서 재확인·rework snapshot 갱신 지침을 맞췄다.
- 제어문자·경로·run_id·옵션 인용과 2048-byte 안내 한도를 보완했다. 읽기 불가와 실제 부재를 구분하고
  compact 병합 초과에서는 현재 catalog 무효화와 고정 중단 안내를 보존했다.
- 자체 설계 검토1회·독립 Claude 설계 검토2회 후 Claude가00~02, Codex가03~06을 수행했다.
  독립 구현 검토의 Important2건(읽기 불가 snapshot의 부재 오인, leading-hyphen 옵션 해석)은
  실패 재현→수정→통과로 처분했다. 엔진 자체 SAGE gate/waiver를 자기 승인 권위로 사용하지 않았다.

## 개발 후보와 릴리스 후보 구분

개발 기준은 c1bd670(v1.3.9)이며 native 시험에는 수정 내용을 담은 임시 1.3.9 wheel을 사용했다.
그 wheel SHA256은 `25d8814dd3d35a8e9615bd5f56fb702c71200fd2f5aaf1be986a55676a8e3a2c`,
출하 진단 보완·문서 최종 정리 이전의 추적 patch SHA256은
`ed446da1fc012965897c4e8fc8b1514581af5166e0a20fc67a78fbb3d5e50611`이다.
이는 미커밋 개발 입력의 지문이며 최종 1.3.10 배포물의 hash가 아니다.

출하 전 Claude 적대적 검토는 CODE_READY YES였으며 비차단 진단 모순2건을 추가 수정했다. 손상된
선언을 부재로 표시하지 않고, 감사 읽기 실패/일부 오류 뒤 열린 run 부재를 주장하지 않는다.
새 assertion을 보완 전 코드에 적용해3건 실패, 현재28건 통과로 확인했다. 위 native 관측은
이 오류 안내 보완 이전이며, 최종 오류 경로·wheel 검증과 구분한다.

1.3.10의 버전·공개 문서·패키징 검증은 출하 단계에서 별도로 수행한다. 최종 commit의 PR/main CI,
같은 SHA의 수동 macOS 검사, 태그 게시와 배포물은 각각 별도 근거다. 현재 결과는
[PR](https://github.com/SeJonJ/SAGE/pulls), [Actions](https://github.com/SeJonJ/SAGE/actions),
[Release](https://github.com/SeJonJ/SAGE/releases/tag/v1.3.10),
[PyPI](https://pypi.org/project/sage-harness/1.3.10/)에서 확인한다. 링크 존재만으로 성공을 가정하지 않는다.

## 결정론 검사

| 범위 | 개발 시점 관측 |
|---|---|
| macOS 전체 회귀 | 117 suites, 4233 executions, 조건부 skip14, 실패0 |
| 독립 wheel consumer | 검사 PASS, 양 호스트의 CORE4개씩 소스와 byte 일치 |
| Windows context, Python3.10/3.11/3.12 | 합117회, 조건부 skip15, 실패0 |
| Windows platform smoke | 10/10 PASS |
| Windows 공개 hook 직접 호출 | 양 호스트 × ASCII escape/raw UTF8 JSON, 4/4 PASS |
| Windows generate 산출 SessionStart 명령 | PowerShell 실행 양 호스트2/2, exit0·단일 JSON |
| Windows UTF8 모드 compact/overlay | 139회, 조건부 skip3, 실패0 |
| Windows 기본 cp949 선택 회귀 | 343회, 조건부 skip20, **6개 그룹 실패**; 전체 Windows PASS 아님 |

기본 환경 실패는 내부 runtime 직접 호출·UTF8 파일의 기본 cp949 읽기·경로 구분자 기대값이었다.
변경 전 c1bd670의 대표4개 대조에서도 같은 원인을 재현했다. 테스트를 삭제하거나 전역 인코딩을
바꾸지 않았다. 기존 Windows 시험 이식성 [#28](https://github.com/SeJonJ/SAGE/issues/28)은 별개로 남는다.
공개 hook 호출의 성공은 모든 Unicode 필드의 의미 보존을 증명하지 않는다.

## 실제 모델의 한정 관측

| 플랫폼·호스트 | 모델 | 관측 |
|---|---|---|
| macOS Claude Code2.1.331 | claude-opus-5-5 | 기획 중 실제 auto compact1회 → 복원·Phase02작성, Phase03미생성 |
| macOS CodexCLI0.172.0 | gpt-6.2-sol | 기획 중 실제 compact4회 → 복원·Phase02작성, Phase03미생성 |
| Windows Claude Code2.1.251 | claude-sonnet-5 | auto compact1회(trigger:auto) → 복원·Phase02작성, Phase03미생성 |
| Windows CodexCLI0.151.0 | gpt-5.6-sol | 실제 compact2회 → 복원·Phase02작성, Phase03미생성 |

각 세션은 초기 사용자 요청1회·추가 입력0회였다. 수동 preflight 이벤트는 횟수에서 제외했다.
별도 macOS·Windows Codex 시험에서는 정상 Phase04 snapshot 복원 후 추가 입력 없이 실제 독립
toy 리뷰 CLI를 호출해 `REVIEWER_STATUS: COMPLETE`를 확인했다. Windows reviewer 원본은
`REVIEW_VERDICT: APPROVED`였다. 이는 예제의 리뷰이며 SAGE 엔진/릴리스 승인이 아니다.

Windows native 기획 시험은 실제 후보 `sage-hook.exe`를 감싼 SessionStart/UserPromptSubmit
두 훅의 recorder를 사용했다. Codex는 중복을 피하려고 시험 전용 CODEX_HOME 한 범위에 등록했다.
전체 production gate의 native 실행으로 확대하지 않는다. 사용자의 전역 설정·기존 CORE 확인5파일은
각 플랫폼에서 전후 hash가 같았으며, 사용자 설치본·agent CLI·runner 설정은 바꾸지 않았다.

## 실패 시도·보정·잔여

- macOS 최초 fixture의 bootstrap·trust·환경변수 오류와 nested reviewer의 workspace-write startup 실패는
  성공에서 제외했다. 유효 profile와 danger-full-access 조건의 격리 fixture에서 후속 관측했다.
- Windows Claude는 동일 계정·실행 파일도 SSH Session0와 데스크톱 Session1에서 인증 상태가 달랐다.
  기존 로그인된 데스크톱 세션으로 시험을 완료했다. Claude 인증을 복사하지 않았고 임시 예약 작업은 제거했다.
- Windows Codex0.151.0은 controlled 하한0.155.1 미만이어서 Git 검사 생략 옵션이 없는 호환 호출을 썼다.
  최초 non-Git fixture에서 startup이 거부됐다. 전용 폴더만 git init한 후 같은 후보의 리뷰가 완료됐다.
  제품 코드나 전역 신뢰 정책을 바꾸어 해결한 것으로 기록하지 않는다.
- Windows 출력 저장/디코딩 보정 때문에 같은 리뷰가3회 호출됐다. 세 독립 reviewer 원본 모두 APPROVED였다.
  finding/rework 라운드3회가 아니다. provider UTF8 원문을 보존했으며 PowerShell 전달본의 mojibake는 남는다.
  구버전의 controls:none / audit:not_audited / tokens:unknown을 통제·감사 완료로 바꾸지 않는다.
- 복구 인용의 한글·공백 경로는 PowerShell/Git Bash에서 성공했다. 작은따옴표 경로는 Git Bash 성공,
  PowerShell 실패였다. POSIX 인용 계약을 PowerShell의 모든 경로 지원으로 확대하지 않는다.
- 전체 실제 기능00~06, 모든 rework/06 closing 상태, child worker 복구, Fast 및 전체 Windows 회귀는
  미검증이다. workflow 식별·안내 준수는 호스트 문맥과 모델 행동에 의존한다. 문서에 기록하지 않은 결정은
  복구되지 않을 수 있다. 기존 ASK·STOP·검증·승인·완료 조건은 유지한다.

설계 정본과 원시 실행 증거는 Obsidian의 같은 cycle 정본 및 raw manifest에 보존했다. 이 문서는
공개 가능한 결과·한계 요약이며 자격증명·개인 설정이나 원시 대화 전체를 배포하지 않는다.

# SAGE 퀵스타트

[English](quickstart.en.md) | [README](../README.md)

## 1. 설치

Python 3.10+와 Git이 필요합니다. schema 검증까지 포함한 pipx 설치를 권장합니다.

```bash
pipx install "sage-harness[schema]"
sage --version
```

Windows에서는 `py -m pip install --user pipx`와 `py -m pipx ensurepath`로 pipx를 먼저 설치할 수
있습니다. 설치 hook은 `sage-hook.exe`로 실행되며 bash가 필요하지 않습니다.

## 2. 프로젝트에 설치 — 쓰는 AI 도구에 맞는 쪽 하나만

SAGE는 Claude Code와 Codex 양쪽을 지원하지만, 한 프로젝트에는 실제로 쓰는 쪽 하나만 설치하면 됩니다.
둘 다 쓰고 싶다면 각각 따로 실행하면 됩니다.

**Codex를 쓴다면:**

```bash
cd your-project
sage install --host codex --skill-scope project-local
```

`--skill-scope`는 반드시 명시해야 합니다 — `project-local`은 이 저장소에만, `global`은 이 머신의
모든 프로젝트에 Codex CORE skill을 공유합니다. `sage doctor`가 중복 설치를 진단해줍니다.

**Claude Code를 쓴다면:**

```bash
cd your-project
sage install --host claude
```

## 3. Profile 작성 — 이 프로젝트의 설정을 대화로 채우기

설치만으로는 SAGE가 아무것도 검사하지 않습니다. 위험도, 검증 명령 같은 프로젝트별 설정(profile)을
채워야 실제로 동작합니다. **방금 설치한 쪽 host 안에서** 아래 명령을 실행하세요.

- Claude Code: `/sage-init`
- Codex: `$sage-init`
- 이미 공유 profile이 있는 프로젝트에 합류하는 팀원: `sage-init-local`

최초 init은 공유 정책 `sage/project-profile.yaml`과 Git에서 제외되는 현재 머신 capability
`sage/project-profile.local.yaml`을 분리해 작성합니다.

SAGE가 말을 거는 언어는 여기서 정합니다. init 대화 중에 물어보며, 나중에 바꾸려면 Git이 추적하지
않는 `sage/project-profile.local.yaml`에 직접 적어도 됩니다.

```yaml
interface:
  language: en      # 없으면 ko
```

한 번만 다른 언어로 실행하려면 하위 명령 **앞에** 전역 `--lang`을 붙입니다: `sage --lang en doctor`.
표시 언어는 판정을 바꾸지 않습니다 — 상태·종료코드는 그대로이고 읽는 문장만 달라집니다. Phase 00~06
문서를 쓰는 언어는 별개 결정으로, 사이클 시작 때 한 번 고정합니다. 자세한 내용은
[CLI 레퍼런스](cli-reference.md)를 보세요.

## 4. Hook 생성과 검증 — profile 대로 실제 실행 파일 만들기

profile을 채운 것만으로는 아직 실제 hook이 생성되지 않습니다. `generate`가 profile 내용을 읽어 AI가
실제로 읽는 실행 파일을 만들고, `validate`가 그게 제대로 됐는지 확인합니다.

```bash
# Codex
sage generate --kind hook --write --target codex
# Claude Code는 --target claude, 양쪽 다 쓴다면 --target both
sage validate --kind all
sage doctor
```

`validate`가 `STALE`을 보고하면(정의 파일은 바뀌었는데 실행 파일이 아직 안 갱신됐다는 뜻) 출력이
지시한 kind를 다시 generate합니다. `FAIL`은 파일 누락, schema 오류, 실행 스모크 실패 같은 실제 계약
위반이므로 원인을 먼저 해결한 뒤 다시 실행합니다.

`sage doctor`가 환경을 깊게 진단한다면, `sage status`는 "지금 이 프로젝트에서 개발을 시작할 수
있는가" 를 한 화면으로 답합니다. 읽기 전용이고 1~2초 안에 끝나므로, 무언가 막혔을 때 가장 먼저 칠
명령입니다.

```bash
sage status
```

차단 항목이 있으면 각 줄 아래에 `Next:`로 다음에 칠 명령이 순서대로 나옵니다. 특정 파일이 왜
막히는지 알고 싶다면 `sage explain --path <경로>`로 그 경로의 위험도와 빠진 문서를 확인합니다. 두
명령 모두 파일이나 감사 기록을 바꾸지 않습니다.

`status`가 "지금 쓸 수 있는가" 라면, `sage audit show`는 "무슨 일이 있었는가" 에 답합니다. 게이트
우회·인수 유예·리뷰 루프·Fast Cycle 기록을 한 화면에서 읽습니다.

```bash
sage audit show
```

출처마다 무결성 보증이 다르고 화면이 그 차이를 그대로 냅니다 — hash chain 이 있는 것, 의미 검증만
있는 것, 아무 검증도 없는 것. 검증이 없는 출처는 `valid`로 표시되지 않습니다. 개인 작업 흔적인
`retro`·`feedback`은 기본에서 빠지고 `--include-local`을 줄 때만 나옵니다. 이 명령도 읽기 전용이며
lock 파일조차 만들지 않습니다.

## 5. 개발 사이클 시작 — 실제로 코드를 짤 때

여기까지 마치면 SAGE가 게이트로 동작합니다. 실제 개발은 아래 명령으로 시작합니다.

- 전체 PDCA(계획→구현→리뷰→완료보고): `sage-cycle`
- profile이 허용한 L2/L3 축약 절차(급한 작업용): `sage-cycle-fast`
- Fast composite 00 작성: `sage-plan-fast`
- Fast 구현·리뷰·종료: `sage-team-fast`
- 기획만(00-02): `sage-plan`
- 구현부터(03-06): `sage-team`
- hook/agent/skill/MCP 자산 추가·수정: `sage-asset`
- 개발자 피드백 마커 처리: `sage-feedback`

고위험 변경은 Phase 00의 정확한 `Risk Level: L1`, `L2`, `L3` 선언과 필요한 phase 문서를 먼저
요구합니다 — 계획 없이 바로 위험한 코드를 고칠 수 없다는 뜻입니다. Phase 05 리뷰가 `APPROVED`되기
전에는 Phase 06 완료 보고가 차단됩니다 — 리뷰 없이 "완료"라고 보고할 수 없다는 뜻입니다. Fast
Cycle은 01~04 문서를 생략하는 대신 그 내용을 체크리스트가 있는 composite 00에 포함하며, Fast
level·렌즈 수·사유를 모두 받기 전에는 문서나 감사를 쓰지 않습니다.

새 Phase 00에는 `Done-Criteria-Revision: 1`과 정확한 `## 5. Done Criteria`를 두고 결과를
`- [ ] ...`로 작성합니다. 증거가 생길 때만 `[x]`, 실제 범위 밖이면 `[~] ... (N/A: 사유)`를
사용합니다. 기준 문구나 범위가 바뀌면 revision과 사유·영향 phase를 기록하고 해당 phase 및 Phase 05
리뷰를 다시 수행합니다.

1.3.10부터 정상 Phase04 QA 후 상태를 저장하고 추가 `continue` 입력 없이 리뷰로 진행합니다. 호스트 자동 압축 후에는 저장된 문서를 검증해 진행 중이던 workflow를 이어갑니다. 기존 ASK·차단·승인 경계와 단독 계획의 사용자 확인은 유지합니다([압축 복구 절차](context-recovery.md)).

## 다음 문서

- [CLI 레퍼런스](cli-reference.md)
- [Profile 레퍼런스](profile-reference.md)
- [문제 해결](troubleshooting.md)

## 계획·QA·검증 근거

요구사항에는 사용자 지시·승인된 계약·저장소 관측·가정의 출처를 남기고 Phase 01과 QA까지 이어갑니다. QA 기대값은 현재 구현 출력만 복사하지 않고 승인된 요구에서 구합니다. `sage_harness/verify-changes.sh L2`는 실행·생략 check를 구분하며 실행 0건은 `NO_EVIDENCE`(exit 0)입니다. 필수 실행 근거가 없으면 해당 인수 ID는 `NOT TESTED`로 남깁니다. [상세 규약](profile-reference.md#verification)을 확인하세요.

L3 필수 검증을 운영 환경 등에서만 확인할 수 있다면 [인수 면제 발급](cli-reference.md#인수-면제-발급)을 따르세요. 1.3.13부터 한글 사이클 이름과 Fast 합본에서도 해당 인수 ID를 지정할 수 있습니다.

## 선택형 계획 맥락 검토 (1.3.9)

1.3.9부터 포함된 선택 기능입니다. 기존 공유 profile의 pdca 매핑에 plan_review.enabled를 true로 설정하면 실제 L2/L3에서 사용할 수 있습니다. 기본은 OFF입니다. 표준00/01/02 또는 Fast 합본00과 전송을 허용한 원천을 명시하고 같은 호스트의 새 프로세스를 한 번 실행합니다. FINDINGS/REVIEWED/UNVERIFIED를 읽고 기존02에 반영·보류·반박을 기록한 다음 일반 구현·검증·Phase05를 진행합니다. 정확한 옵션과 예시는 [CLI 레퍼런스](cli-reference.md#구현-전-계획-맥락-검토)를 따릅니다.

## 리뷰를 중단해야 할 때 (1.3.12)

작업을 중단하기로 사용자가 결정했다면 [명시적 리뷰 중단](cross-review.md)을 따르세요. 실제 사유·확인자를 기록하며 중단은 승인이나 Phase06 완료가 아닙니다. 열린 리뷰가 있는 Fast는 리뷰들을 먼저 중단하고 Fast 중단을 재시도합니다. 패키지 업그레이드 뒤 `sage upgrade --check`·`sage upgrade --apply`로 프로젝트 자산도 갱신합니다.

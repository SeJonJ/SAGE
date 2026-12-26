# SAGE 산출물 지도

[English](ARTIFACTS.en.md) | [문서 인덱스](README.md)

SAGE를 돌리면 여러 리소스가 **서로 다른 목적으로 서로 다른 위치**에 생성됩니다. 이 문서는 그
산출물이 **어디에** 생기고, **무슨 역할**이며, **누가(어느 명령·hook·스킬이) 쓰는지**를 단일
참조점으로 모읍니다. 각 항목은 실제 생성 코드의 파일·심볼을 근거로 답합니다.

관통 원칙은 세 가지입니다.

- **판단은 AI(host), 배치·게이트는 결정론 코드** — 산출물의 *위치*는 CLI/hook이 결정론으로 정합니다.
- **vault 단일 쓰기경로** — Obsidian 노트/log/index는 오직 `sage knowledge write-back`(및 그 계열)만
  씁니다.
- **정본은 언제나 `.sage`, vault는 파생 뷰** — Obsidian을 쓰든 안 쓰든 PDCA 실행 정본과 감사 기록은
  `.sage/`에 있습니다. `knowledge_capture.vault_path`가 비면 파생 뷰만 생기지 않을 뿐 잃는 정본은
  없고, vault를 지워도 감사는 그대로입니다. 정본의 위치가 Obsidian 사용 여부에 따라 달라진다고
  읽으면, vault를 백업 대상으로 오해하게 됩니다.

---

## 한눈에 보기

| 위치 | 성격 | 대표 산출물 | 생성 주체 |
|---|---|---|---|
| `<root>/.sage/` | PDCA 실행 정본 (공유 감사 4종만 커밋) | 커밋: `override.jsonl`·`acceptance-waivers.jsonl`·`loop_audit.jsonl`·`fast_cycle.jsonl` / 로컬: `retro_audit.jsonl`·`feedback.jsonl`·`plan_interview.md`·`knowledge_scan.md`·`tmp/`·`context/` | CLI·스킬·hook |
| `<root>/<host>/logs/` | 세션 단위 hook 기록 | `session-<date>.jsonl`·`compliance-<date>.md`·`declared-risk-<sid>.json` | hook 어댑터 |
| Obsidian vault (`vault_path`/folder) | 최종 지식노트 | write-back TECH 노트·loop/Fast audit 대시보드·retro 노트·`log.md` | `sage knowledge`·`review-loop`·`fast-cycle`·`retro` |
| `<root>/sage/asset_overrides/` | CORE 오버레이 (커밋 대상, install 미배포) | `agents/<id>.md`·`skills/<id>.md` | 사람 작성 (absorb 안내) |
| `<root>/<host>/…` + `docs/sage_harness/.manifest.json` | spec 생성물 + 무결성 스탬프 | hook/agent/skill/mcp 설정 파일·manifest | `sage generate` |

`<host>` = claude host면 `.claude`, codex host면 `.codex`
(`io_claude.HOST_DIR`, `io_codex.HOST_DIR`).

---

## 1. `<root>/.sage/` — PDCA 실행 정본

PDCA를 돌리는 동안 남는 정본 데이터입니다. 프로젝트 루트(서브디렉토리에서 실행해도 동일 루트)를
기준으로 `.sage/` 아래에 생깁니다.

추적 정책은 **기본 제외 + 공유 가치가 있는 감사 이력만 명시적 허용**입니다. 아래 표의 "추적" 열이
정본이며, `.gitignore`가 이를 그대로 집행합니다:

```gitignore
!/.sage/
/.sage/*
!/.sage/override.jsonl
!/.sage/acceptance-waivers.jsonl
!/.sage/loop_audit.jsonl
!/.sage/fast_cycle.jsonl
```

- **커밋하는 것 = 공유 감사 이력 4종.** 게이트 우회·유예, Phase 05 리뷰, Fast 절차 정본은
  동료·CI·리뷰어가 clone 후 확인할 수 있어야 합니다.
- **`retro_audit.jsonl`은 로컬입니다.** 개인 Obsidian 노트의 절대경로와 check 시점 digest는 볼트가
  없는 동료가 재검증할 수 없고, 개발자별 기록을 한 append-only 파일에 모으면 경로 노출과 머지 충돌만
  생깁니다. Stop 게이트는 로컬 디스크의 파일을 직접 읽으므로 Git에서 무시해도 판정은 그대로
  동작합니다.
- **커밋하지 않는 것 = 세션 상태·재생성 가능한 파생물.**
- **활성 우회 권한은 여기 살지 않습니다.** `.sage/`는 저장소 안이라 무시 규칙에만 의존하게 되는데,
  `.gitignore`는 사용자가 지울 수 있는 파일이라 보안 속성의 근거로 쓸 수 없습니다. 권한 캐시는
  저장소 트리 **밖**의 머신 로컬 상태 디렉터리에 둡니다(아래 §1.1).
- `/.sage/`(디렉터리 형태)로 무시하면 git이 디렉터리 안으로 내려가지 않아 `!` 예외가 전부 무효가
  됩니다. 반드시 `/.sage/*` 형태여야 합니다.

| 파일 | 추적 | 역할 | 생성 코드 |
|---|:---:|---|---|
| `.sage/plan_interview.md` | 로컬 | 기획 인터뷰 결과. `sage-plan`/`sage-cycle`의 첫 프로세스에서 leader가 사용자와의 인터뷰(플랫폼·기능·데이터/API·제약·완료기준)를 정리해 남기고, 이를 근거로 PDCA 00(CONTEXT)/01(CONTENT)을 작성 | 출력 규약 `templates/core/framework/docs/agent/plan-interview.md`, 사용처 `sage-plan/SKILL.md` |
| `.sage/knowledge_scan.md` | 로컬 | 개발 착수 전 Obsidian vault에서 관련 선행지식을 조회한 스캔 리포트. PDCA 00의 prior-knowledge 입력 | `sage.commands.knowledge._run_scan`, `_write_scan_report` |
| `.sage/loop_audit.jsonl` | **커밋** | Loop A(적대적 Phase 05 리뷰) 라운드 감사의 **정본**. open/round/close와 결정을 append하고 run별 strict hash-chain과 시퀀스 무결성을 검증. 신규 blocking 정책2의 활성 Critical 목록·확인 receipt·최종 결정 결속도 이 정본에 기록. vault 대시보드는 파생 뷰 | `sage/commands/review_loop.py`, `scripts/sage_harness/hooks/runtime/loop_audit.py` |
| `.sage/loop_audit.jsonl.lock` | 로컬 | Loop Audit writer의 OS 소유 프로세스 lock sidecar. install이 배치하는 `SAGE LOCAL STATE` gitignore 블록으로 제외하며, 프로세스 종료 후 파일이 남아도 권한이나 감사 증거가 아니다 | `loop_audit._audit_lock`, `sage.commands.install._render_local_profile_gitignore` |
| `.sage/fast_cycle.jsonl` | **커밋** | Fast Cycle open/review/close/abort 정본. 실제 risk, Fast level, 사유, 최소 라운드, 렌즈, 00 hash, Loop run과 05/06 결속을 run별 strict hash-chain으로 기록하며 로컬 hook과 서버 authority가 검증 | `sage fast-cycle`, `scripts/sage_harness/hooks/runtime/fast_cycle_audit.py` |
| `.sage/fast_cycle.jsonl.lock` | 로컬 | Fast 감사 writer의 OS lock sidecar. 감사나 권한이 아니며 wildcard ignore에 남음 | `fast_cycle_audit`, `loop_audit._audit_lock` |
| `.sage/acceptance-waivers.jsonl.lock` | 로컬 | **Windows 에서만** 생기는 acceptance waiver 대장의 `msvcrt` 잠금 sidecar. POSIX 는 `.sage` 디렉터리 자체를 잠가 이 파일이 없다. 감사나 권한이 아니며 wildcard ignore에 남음 | `acceptance_waiver._nt_lock` |
| `.sage/retro_audit.jsonl` | 로컬 | Loop C(`sage retro --check`) 성공 증거의 append-only 로컬 감사(9-C v1). `sage retro --check`가 통과할 때마다 `{run_id, note_path, digest, ts}`를 기록 — Stop 훅(`retro_gate` 정책)이 같은 워킹카피에서 이 기록으로 "이 사이클이 실제로 check를 통과했는지" 사후 확인한다. 개인 vault 절대경로와 재검증할 수 없는 digest를 공유 저장소에 남기지 않도록 기본 무시한다. `pdca.retro.report_gate_enforce`가 off면 기록만 남고 아무것도 검사하지 않는다 | `sage/commands/retro.py::_check_note` → `scripts/sage_harness/hooks/runtime/retro_audit.py` |
| `.sage/override.jsonl` | **커밋** | 게이트 임시 우회(`sage override`)의 append-only 감사 로그. 사유·TTL과 함께 사후 추적, 만료 시 자동 회수 | `sage.commands.override` |
| `.sage/acceptance-waivers.jsonl` | **커밋** | 정확한 L3 Cycle-Stem(한글 포함)과 필수 인수 ID의 명시적 `NOT TESTED` 유예. grant/use/revoke와 reason/scope/remaining evidence/confirmed_by를 append-only로 기록하며 malformed/중복/충돌은 fail-closed | `sage/commands/acceptance_waiver.py` → `scripts/sage_harness/hooks/runtime/acceptance_waiver.py` |
| `.sage/context/snapshots/<stem>/*.json` | 로컬 | 완료 phase의 profile/manifest/exact Cycle-Stem 문서 경로·hash를 결속한 cross-session 정본 packet. 문서 본문은 포함하지 않음 | `sage context snapshot` |
| `.sage/context/restored/*.md` | 로컬 | packet과 현재 source를 모두 검증한 뒤 생성되는 resume briefing. 재생성 가능한 파생물 | `sage context restore` |

1.3.11의 신규 blocking run은 `loop_open.critical_p2_policy_version: 2`로 정책을 고정합니다.
기존 round receipt의 `critical_inventory`는 활성·종결 목록을, `critical_confirmation`은 완전한 기준
라운드와 후속 확인의 coverage를 보존합니다. 사이드카의 5필드 origin과 최종 claim@round 결속으로
다음 라운드의 빈 목록이나 낡은 사용자 답변이 활성 Critical을 지우지 못하게 합니다.

새 저장 위치나
추적 정책은 만들지 않으며 legacy·`all`·전 P2 차단 기록과 예산/상한은 그대로 유지합니다.
필드와 명령은 [CLI 레퍼런스](cli-reference.md#리뷰와-루프)를 따릅니다.

기존 설치에서 `.sage/retro_audit.jsonl`이 이미 추적 중이면 새 ignore 규칙만으로 index에서 빠지지
않습니다. `sage install`의 경고를 확인한 뒤 프로젝트 루트에서 다음을 실행합니다:

```bash
git rm --cached -- .sage/retro_audit.jsonl
```

이 명령은 로컬 파일을 보존하지만 기존 Git 이력은 바꾸지 않습니다. 과거 경로 제거가 필요하면 별도
이력 재작성 여부를 팀에서 판단해야 합니다. portable retro 노트를 의도적으로 공유하는 프로젝트는
`# <<< SAGE LOCAL STATE` **뒤에**, 관리 블록 밖에서 `!/.sage/retro_audit.jsonl`을 추가할 수
있습니다. 관리 블록 안의 규칙은 다음 install에서 교체되고, 블록 앞의 예외는 뒤에 오는 `/.sage/*`에
다시 가려집니다.

`context/snapshots`는 세션/host handoff용 정본이라 팀에서 필요하면 예외를 추가해 추적할 수 있고,
`context/restored`는 언제든 다시 만들 수 있는 파생물입니다. 기본 정책은 둘 다 로컬입니다.

서버 권위 attestation은 로컬 `.sage/` 정본이 아니다. 보호된 CI가 `sage authority attest`의 stdout을
짧은 수명의 job artifact로 전달하고, 같은 base/head/diff/cycle/risk 결속을 `sage authority gate`에서
검증한다. 프로젝트 로컬 override/waiver audit은 이 판정의 입력에서 제외된다.

Fast Cycle에서는
예외적으로 head Git tree의 `fast_cycle.jsonl`과 결속된 `loop_audit.jsonl`을 regular UTF-8 blob으로
읽어 strict chain, clean terminal, stem, plan hash, 라운드·렌즈 영수증, 05 marker를 검증합니다.
working tree나 vault dashboard는 서버 권위 입력이 아닙니다.

### 1.1 활성 우회 권한 — 저장소 밖

| 위치 | 우선순위 |
|---|---|
| `$SAGE_STATE_HOME/grants/<repo-key>.jsonl` | 1 (명시 지정 — 테스트·운영) |
| `$XDG_STATE_HOME/sage/grants/<repo-key>.jsonl` | 2 |
| `%LOCALAPPDATA%\sage\state\grants\<repo-key>.jsonl` | 3 (Windows) |
| `~/.local/state/sage/grants/<repo-key>.jsonl` | 4 (기본) |

`<repo-key>`는 저장소 루트의 **realpath** 와 **워킹카피 정체성**을 합친 SHA-256 입니다.

- realpath 정규화가 없으면 symlink 경유 접근이 같은 저장소를 두 키로 갈라 발급한 grant 가 안
  보입니다.
- 경로만 쓰면 반대로 서로 다른 저장소가 같은 키를 공유합니다. 저장소를 지우고 같은 경로에 다른
  저장소를 만들면 이전 grant 를 물려받습니다(CI 워크스페이스처럼 경로를 재사용하는 환경에서 실제로
  발생합니다). 워킹카피 정체성은 `.git/sage/state-id` 마커이며 clone·커밋으로 전파되지 않습니다.
  상위 저장소까지 거슬러 찾으므로 모노레포에서 하위 디렉터리를 root 로 잡아도 부모의 `.git/`을
  씁니다.

  도구 전용 하위 폴더를 쓰는 것은 `.git/lfs/`·`.git/annex/`와 같은 생태계 관례입니다. 어떤
  git 저장소에도 속하지 않는 디렉터리만 `.sage/instance-id`를 쓰며, 이 경우 clone/commit 경로 자체가
  없습니다.

**fail-closed 두 가지.** 우회는 권한이므로 위치를 확신할 수 없으면 권한을 만들지 않습니다.

- 상태 경로가 **저장소 안**을 가리키면 거부합니다. 통과시키면 grant 가 커밋돼 다른 clone 에서 우회가
  활성화됩니다 — 이 분리가 막으려는 바로 그 상태입니다.
- 홈을 해석할 수 없으면(HOME 미설정 + pwd 항목 부재) 폴백하지 않고 거부합니다. 예측 가능한 공용
  위치(temp 등)로 물러서면 그 경로에 유효한 grant 를 **미리 심어두는 것만으로** 우회 권한이
  생깁니다. 이 경우 `SAGE_STATE_HOME`을 절대경로로 지정하세요.

이력과 권한을 나누는 이유는 방향이 반대이기 때문입니다 — 이력(`override.jsonl`)은 **공유돼야** 하고
권한은 **공유되면 안 됩니다**. 0.9.73 까지는 권한도 `.sage/tmp/grants.jsonl`로 저장소 안에 있었고,
설치 프로젝트에는 이를 무시하는 규칙을 넣는 코드가 없어 기본값이 '추적'이었습니다. 커밋되면 다른
개발자의 clone 에서 우회가 활성화됐습니다. 무시 규칙으로 막는 대신 **전파 경로 자체를 없앴습니다**.

현재 위치는 `sage override --list`가 출력합니다. `.sage/tmp/`를 지워도 리셋되지 않습니다. 구 경로에
남은 파일은 읽지 않습니다 — TTL 상한 24h 라 이전 grant 는 하루 안에 모두 만료됩니다.

---

## 2. `<root>/<host>/logs/` — 세션 단위 hook 기록

hook 어댑터가 세션 실행 중 남기는 기록입니다. host 디렉토리(`.claude` 또는 `.codex`) 아래 `logs/`에
모입니다 (`hook_runtime.run_capture_declared_risk`, `run_post_tool_logger`,
`run_stop_compliance_report`).

| 파일 | 역할 | 생성 코드 |
|---|---|---|
| `session-<date>.jsonl` | `post-tool-logger`가 도구 실행마다 변경 분류(파일·op)를 append. 컴플라이언스 리포트의 원천 데이터 | `hook_runtime.run_post_tool_logger`, `post_tool_logger_core.decide` |
| `compliance-<date>.md` | `stop-compliance-report`가 세션 종료 시 그날 session JSONL을 집계해 만든 컴플라이언스 리포트 | `hook_runtime.run_stop_compliance_report` |
| `declared-risk-<sid>.json` | `capture-declared-risk`가 유저 선언 작업 위험레벨을 세션별로 포착. pre-implementation-gate가 판정에 참조 | `hook_runtime.run_capture_declared_risk`, `io_claude.read_declared_level`, `io_codex.read_declared_level` |

이 파일들은 **세션 범위의 실행 기록**으로, `.sage/` 정본과 달리 매 세션·일자마다 갱신됩니다.

---

## 3. Obsidian vault — 최종 지식노트

`knowledge_capture.vault_path`(+ `note_convention.folder`, 기본 `wiki`)로 결정된 vault에 최종
지식노트를 남깁니다 (`sage.commands.knowledge._kc_gate`,
`sage.commands._vault.vault_target`). **오직 write-back 계열만** vault에 쓰는 단일 쓰기경로이며,
`vault_path`가 비면 이 단계는 skip됩니다.

| 산출물 | 역할 | 생성 코드 |
|---|---|---|
| write-back TECH 노트 | PDCA 완료 후 산출 지식을 vault에 적재. 태그는 vault 작성가이드(AGENT_GUIDE/CLAUDE/GEMINI.md)를 읽어 결정하고 CLI `--tags`로 덮어쓸 수 있음(하드코딩 아님) | `sage.commands.knowledge._write_or_append_note` |
| `TECH - <name> loop audit.md` | Loop A 대시보드. 프로젝트당 1페이지로 close마다 갱신되며 `.sage/loop_audit.jsonl`의 파생 뷰. run별 retro 링크 열 포함 | `sage.commands.review_loop._write_vault_dashboard` |
| `TECH - <name> fast cycle audit.md` | 프로젝트별 Fast Cycle 파생 대시보드. profile에서 켠 경우 close/abort 뒤 갱신되며 정본은 `.sage/fast_cycle.jsonl` | `sage fast-cycle show --vault`, `sage/commands/fast_cycle.py` |
| `TECH - <name> retro <stem> <date>.md` | Loop C 회고 human-gate 노트. `approved:false`로 생성 — 사람이 승인(`approved:true`)하기 전엔 absorb되지 않으며 자동 반영되지 않음. 관련 loop audit로의 역링크 포함. `<stem>`은 `--feature` > 유일한 05 문서명 > run_id 순으로 정해짐. 같은 날 같은 stem의 **다른 run**이 회고를 남기면 뒤 노트는 `… <date> <run_id>.md`로 분리 생성(앞 run의 노트를 재사용해 완료 게이트를 통과하는 것을 막음). 대시보드 링크는 파일명이 아니라 frontmatter `run_id` 기준 | `sage/commands/retro.py` `_write_vault_note` |
| `log.md`·index 링크 | 노트 생성 시 vault의 history-hub `log.md`와 index에 `- <date> [[note]] - title` 한 줄을 멱등 append | `sage.commands.knowledge._append_log_once`, `_append_link_once` |

파일명은 `note_convention`을, 태그는 vault 작성가이드를 따르므로 vault마다 관례가 달라도 그에 맞춰
생성됩니다.

---

## 4. `<root>/sage/asset_overrides/` — CORE 오버레이

CORE 부트스트랩 자산(6 에이전트·13 스킬)은 `sage install`이 손으로 배포하고 `--force`가 덮어씁니다.
그 CORE 렌더를 **직접 고치는 대신** 프로젝트 로컬 오버레이로 커스터마이즈하는 자리입니다.

| 산출물 | 역할 | 생성 코드 |
|---|---|---|
| `sage/asset_overrides/agents/<id>.md` | 특정 CORE 에이전트에 프로젝트 지침을 덧대는 오버레이. CORE 렌더가 존재 시 먼저 적용하되 AGENT_GUIDE·phase·리뷰·검증 게이트를 완화할 수 없음 | 경로 안내 `sage.commands.absorb._overlay_hint` |
| `sage/asset_overrides/skills/<id>.md` | 특정 CORE 스킬에 대한 동일 성격 오버레이 | 동일 |

핵심 성질:

- **install이 ship하지 않음** → `sage install --force`가 CORE를 덮어써도 오버레이는 **보존**됩니다.
- **absorb가 후보를 안내** — retro/loop 산출로 에이전트·스킬 개선이 필요하면 CORE 직접수정 대신 이
  경로를 제시합니다. 단 hook은 결정론이라 오버레이 파일만으로 실행 동작이 바뀌지 않습니다(hook
  변경은 spec 경유).

공급 방식은 대상에 따라 다릅니다. 허용된 worker 4종은 공유 원문을 물리 렌더에 합성하며 개인
원문은 역할별 packet으로 전달합니다. root 스킬 7종(`sage-cycle`, `sage-plan`, `sage-team`,
`sage-review`와 cycle/plan/team의 Fast 판)은 공유·개인 원문 모두 문맥 catalog로 전달합니다.
소유가 확인된 root 스킬의 이전 관리 overlay span은 설치·sync에서 제거하고 원문은 보존합니다.

개인 원문은 `sage/asset_overrides.local/`에 두며 Git·공유/전역 렌더·manifest에 싣지 않습니다.
표준 2개/Fast 4개 출처의 순서와 크기 제한은 [문맥 공급 계약](ARCHITECTURE.md#대상별-overlay-문맥-공급)을 따릅니다.

기존 `sage/conventions/*.md` + convention-checker 패턴을 자산 전반으로 일반화한 것입니다.

---

## 5. spec 생성물 + manifest — `sage generate`

`sage generate`가 spec(SSOT) → 런타임 설정 파일을 배치하고, 무결성 스탬프를 남깁니다. 어떤 kind가
어디로 가는지는 자산 종류에 따라 갈립니다.

| kind | 산출물 위치 |
|---|---|
| `hook` | `settings.json`/`hooks.json` + 런타임 shim |
| `agent` | `.claude/agents/`·`.codex/agents/` |
| `skill` | `.claude/skills/`·`.codex/skills/` |
| `mcp` | `.mcp.json`(claude)·`.codex/config.toml`(codex) |

- **`docs/sage_harness/.manifest.json`** — 생성 산출물의 hash 스탬프 정본. `sage validate`가 이
  스탬프와 실제 파일을 대조해 drift·staleness를 적발하고, write-guard가 직접수정을 차단하는 근거
  (`sage.commands.generate._gen_hook_locked`, `_gen_mcp`,
  `generated_artifact_write_guard_core`).

이 경로들은 **spec→생성→검증→차단 폐루프**의 산출측이며, spec
자체(`docs/sage_harness/{hooks,agents,skills,mcps}/{id}.md`)는 생성물이 아니라 사람이 쓰는
SSOT입니다. 자세한 게이트·신뢰 경계는 [ARCHITECTURE.md](ARCHITECTURE.md) 참조.

---

## 6. 지울 때 — 소유권이 곧 분류다

`sage uninstall`은 위 산출물을 네 갈래로 나눕니다. 기준은 **SAGE가 만들었다는 증거**이지 내용이 현재
번들과 같은지가 아닙니다 — 같은 내용을 사용자가 직접 만들었을 수도 있고, 그 둘을 구별할 수 없다는
사실이 이 명령이 조심하는 이유입니다 (`sage.uninstall_plan._project_actions`).

| 분류 | 붙는 조건 | 대표 대상 |
|---|---|---|
| `DELETE` | 증거 셋 중 하나 — SAGE 전용 namespace 안·manifest가 배치를 기록·파일 자체에 SAGE marker | `sage/`·`.sage/`·`docs/sage_harness/`·`scripts/sage_harness/`·manifest가 기록한 framework 배포본 |
| `STRIP` | 공유 파일이라 SAGE 블록만 걷어냄 | `settings.json`·`hooks.json`·`.gitignore` |
| `PRESERVE` | 소유권을 증명하지 못하거나 사용자가 고친 사본 | 드리프트한 전역 skill 사본·내용이 번들과 다른 배포본 |
| `BLOCK` | 읽거나 판정할 수 없어 손대지 않음 | 손상된 설정·소유권 불명 경로 |

`PRESERVE`와 `BLOCK`은 **write target 목록에 절대 들어가지 않습니다** — 실행 층이 열어도 되는 경로는
`DELETE`와 `STRIP` 뿐입니다 (`UninstallPlan.write_targets`).

**`.sage/`는 통째로 `DELETE`입니다.** 커밋 대상인 감사
4종(`override.jsonl`·`acceptance-waivers.jsonl`·`loop_audit.jsonl`·`fast_cycle.jsonl`)도 작업
트리에서 사라지고, 남는 것은 Git 이력뿐입니다. 감사 기록을 보존해야 한다면 제거 전에 커밋되어 있어야
합니다.

**예외 하나 — 영수증은 잔재보다 오래 삽니다.** 손대지 못한 host 설정이 남아 있으면
`docs/sage_harness/`는 `uninstall.receipt_retained_for_residual`로 보존됩니다. manifest는 무엇이
설치됐는지에 대한 유일한 증거이고, 잔재를 남긴 채 그것을 지우면 다음 실행이 그 파일이 왜 거기 있는지
증명할 방법을 잃습니다 (`sage.uninstall_plan._project_actions`).

실제 목록은 host·scope·프로젝트 위치·`CODEX_HOME`에 따라 달라지므로 `sage uninstall --check`가 내는
목록이 정본입니다. 자동 제거 지원 범위와 두 종류의 거부 화면은 [CLI 레퍼런스](cli-reference.md)에
있습니다.

## 검증 근거는 기존 문서에 기록

요구 출처는 기존 Phase 01 본문/셀에, 기대값·관측값·실행 범위·누락 근거는 Phase 03/04와 리뷰 패킷에 기록합니다. 별도 DB·새 감사 파일·새 acceptance 상태를 추가하지 않습니다. `NO_EVIDENCE`/`UNKNOWN` 원문은 evidence/notes이며 인수 상태값은 기존 어휘를 유지합니다. 프로젝트 소유 runner의 설치 보존 조건은 [CLI 레퍼런스](cli-reference.md#프로젝트-소유-검증-runner)를 따릅니다.

## 계획 검토 원시 결과 (1.3.9)

선택형 sage plan-review는 새 .sage/plan-reviews/ JSON에 입력 경로·hash·bytes와 최종/부분 응답·사용량·통제·변경 정보를 저장합니다. CLI가 돌려준 output_path를 사용하며 기존 결과를 덮어쓰지 않습니다. 이 원시 결과는 Git 제외 로컬 상태이고 Phase05 감사나 승인 기록이 아닙니다. 비공개 경로·응답이 들어갈 수 있으므로 공개 문서에는 검토한 요약만 남깁니다. [CLI](cli-reference.md#구현-전-계획-맥락-검토)·[검증 기록](plan_docs/06/egm-plan-review.md)을 참고하세요.

## 사용자 중단 감사 (1.3.12)

`review-loop abort`는 새 감사 파일 대신 기존 `.sage/loop_audit.jsonl`에 `loop_close`·`result: BLOCKED`·`reason: USER_STOPPED`를 append합니다. `cancellation`에는 계약 버전, 사용자 사유·확인자·확인 토큰, 마지막 이벤트 hash와 완료 라운드가 들어갑니다. 기존 지적·사용량·사이클 상한은 보존하며 장부에 사유·확인자를 표시합니다. 새 terminal은 legacy 이력에서도 정상 chain이 필요합니다. CLI·CI·압축 복구는 이를 승인으로 읽지 않습니다.

Fast 감사는 별도 정본을 유지합니다. 살아 있는 동일 사이클 리뷰가 있으면 Fast close/abort가 기록을 추가하지 않고 거부합니다. 리뷰 중단 뒤 Fast 중단을 재시도하며 두 파일을 자동으로 함께 종료하지 않습니다. 패키지/프로젝트 자산을 함께 upgrade하고 `USER_STOPPED` 이후 구형 reader로 운영하지 마세요.

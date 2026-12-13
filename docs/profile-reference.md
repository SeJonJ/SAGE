# SAGE Profile 레퍼런스

[English](profile-reference.en.md) | [문서 인덱스](README.md)

## 공유 정책과 로컬 capability

- `sage/project-profile.yaml`: 저장소에 커밋하는 팀 정책
- `sage/project-profile.local.yaml`: Git에서 제외되는 현재 머신 capability
- `sage/project-profile.json`: generate가 만든 병합·정규화 결과

로컬 profile은 host/model/vault 경로처럼 머신마다 다른 capability만 소유합니다. risk, PDCA,
review처럼 게이트를 완화할 수 있는 공유 정책은 로컬에서 덮어쓸 수 없습니다.

generate는 compiled profile을 `0600`으로 수렴시킵니다. 이전 버전이 만든 `0644` 파일도 다음
generate에서 소유자 전용으로 강화됩니다. hook 프로세스가 다른 UID로 실행되는 CI/컨테이너에서는 같은
UID로 실행하거나 명시적인 파일 전달 방식을 구성해야 하며, 권한을 넓혀 공유하는 방식은 지원 계약이
아닙니다.

로컬 profile은 표시 언어도 소유합니다.

```yaml
interface:
  language: en      # 없으면 ko. ko | en 두 값만 허용
```

이 값은 공유 profile·compiled `project-profile.json`·manifest·profile hash 어디에도 들어가지
않습니다. 언어는 머신 capability와 같은 성격이라 로컬에만 남습니다. 한 번만 다르게 실행하려면 하위
명령 앞에 전역 `--lang`을 붙입니다(`sage --lang en validate`). 우선순위는 `--lang` → local profile →
`ko`이며, hook은 `--lang`을 받지 않아 local profile과 기본값만 따릅니다. 잘못된 값은 `ko`로 되돌리고
`sage validate`가 설정 실패로 보고하지만, 게이트 판정과 종료코드는 바뀌지 않습니다.

## 최소 흐름

최초 작성은 `sage-init`, 이미 설정된 프로젝트에 합류할 때는 `sage-init-local`을 사용합니다.

```bash
# runtime.installed_hosts에 맞춰 claude, codex, both 중 선택
sage generate --kind hook --write --target codex
sage validate --kind all
sage doctor --profile sage/project-profile.yaml
```

## 주요 섹션

### 프로젝트와 버전

```yaml
sage:
  required_version: "1.3.5"

project:
  name: "weatherapp"
  prefix: "weatherapp"
```

`required_version`은 프로젝트 자산을 해석해야 하는 exact SAGE 버전입니다.
installed/generated/runtime 버전과 다르면 doctor, validate, SessionStart가 진단합니다.

### Runtime과 cross-model

```yaml
runtime:
  active_host: auto
  installed_hosts: [claude, codex]

options:
  cross_model: true

cross_model:
  reviewer: { host: codex, model: gpt-5.6-terra }
  effort: xhigh
```

`active_host: auto`는 현재 실행 환경에서 host를 감지합니다. Phase 05 cross-model review는 실제
active host를 제외한 runtime을 선택합니다. 해석 결과 교차 리뷰가 켜진 상태에서 peer CLI가 미가용이면
정책이 `required`인지 `recommended`인지와 무관하게 BLOCKED입니다.

공유 정책과 로컬 설정을 해석한 결과가 유효한 `options.cross_model` 값이 됩니다.

| `cross_model.policy` | 활성화 기준 |
|---|---|
| `required` | 항상 활성화. 로컬 `cross_model.enabled: false`로 완화 불가 |
| `recommended` | 기본 활성화. 로컬 `cross_model.enabled: false`로 해제 가능 |
| `off` | 항상 비활성화 |
| 생략 | 로컬 `cross_model.enabled` 우선, 없으면 공유 `options.cross_model` 사용 |

따라서 템플릿의 `options.cross_model: false`여도 `policy: recommended`이고 로컬 opt-out이 없으면
교차 리뷰가 켜집니다. `team.core.reviewer.cross_model`은 기존 프로필 호환을 위해 허용하는 무동작
필드이며, 리뷰 모드나 폴백을 설정하지 않습니다. 기존 프로필에서 이 블록은 제거해도 됩니다.

최상위 `cross_model.on_unavailable`은 peer 미가용 시의 처리이며 `block`만 허용됩니다. 커밋되는
정책 파일에 상시 완화를 두지 않기 위해서입니다. `required`가 아닌 정책에서 지정된 peer 실패를
같은 runtime 리뷰로 대신 시도하려면 해당 호출에
`sage cross-check --packet-file <packet> --on-peer-failure same-runtime`을 명시합니다. peer부터
다시 호출하며, 폴백은 호출당 최대 한 번입니다. 성공해도 강등으로 기록하고, `required`에서는 허용하지
않습니다. `effort`는 peer CLI에 넘길 추론 강도이고 미설정이면 `high`입니다. 허용되는 실패 사유와
실행·측정 방식은 [교차 리뷰](cross-review.md)에 있습니다.

### Risk

```yaml
risk:
  l0_pass_globs: ["docs/**"]
  l1_path_globs: ["frontend/**"]
  l2_path_globs: ["backend/**"]
  l3_filename_globs: ["*payment*", "*auth*"]
  l2_content_keywords: ["transaction"]
  l3_content_keywords: ["PrivateKey", "chargeCard"]
  plan_glob: "plan_docs/**/*.md"
  l3_review_strategy: "claude_grep_first"
```

경로, 파일명, 내용, 사용자 선언 중 가장 높은 tier가 effective risk입니다. Governed cycle은 같은
stem의 Phase 00에 정확히 하나의 `Risk Level: L1`, `L2`, `L3` 선언이 필요하며 현재 변경보다 낮으면
먼저 Phase 00을 상향해야 합니다.

`l3_review_strategy`는 **L3가 리뷰 가능해지기 위한 필수 값**입니다(`claude_grep_first` |
`codex_feature_signal` | 프로젝트 커스텀 모듈명). 비어 있으면 L3 독립 리뷰가 안전하게 BLOCK되므로,
"L3인데 리뷰가 통과 안 된다"는 문제는 대개 이 값 누락이 원인입니다.

### Phase 00 Done Criteria

```yaml
pdca:
  base_plan:
    done_criteria_gate: advisory  # off | advisory | enforce
```

키 부재나 `off`는 기존 동작을 유지합니다. `advisory`는 Phase 00의 완료 기준 구조, 3상태 항목, 재계획
revision, 영향 phase 재실행, 최신 Phase 05 승인 결속 문제를 경고하되 진행을 허용합니다. `enforce`는
같은 문제를 phase 전환·APPROVED·Phase 06 경계에서 차단합니다. 정상적인 01~04의 미완료 `[ ]`는
차단하지 않습니다. 신규 Phase 00은 `Done-Criteria-Revision: 1`에서 시작하며, 기준 문구나 범위가
바뀌면 revision과 사유·영향 phase를 기록합니다. 이 shared 정책은 `sage-init`과
`sage-profile-modify`가 수집하고 `sage-init-local`은 수정하지 않습니다.

### 선택형 계획 맥락 검토

1.3.9에 포함되는 선택 기능입니다.

```yaml
pdca:
  plan_review:
    enabled: false
    levels: [L2, L3]
```

부재 시 OFF인 공유 정책입니다. `enabled`는 boolean, `levels`는 중복 없는 비어 있지 않은
L2/L3 부분집합입니다(부재 시 `[L2, L3]`). 알 수 없는 키는 오류이며 로컬에서 덮어쓸 수 없습니다.
표준/Fast 계획 스킬은 기존 검사를 마친 뒤 구현 승인 전에 해당 실제 위험도에서 1회 호출합니다.
기존 Phase05/승인/gate는 바뀌지 않습니다. timeout/입력 상한은 프로필 키가 아닌
[`sage plan-review` 옵션](cli-reference.md#구현-전-계획-맥락-검토)입니다.

### Review loop (Phase 05)

```yaml
pdca:
  review_loop:
    enabled: false
    lenses: { L2: [correctness, security], L3: [correctness, security, concurrency] }
    refuters: 2
    refute_threshold: majority
    max_iterations: { L2: 1, L3: 3 }
    max_cycle_rounds: { L2: 3, L3: 5 }
    dry_rounds: 1
    budget_tokens: { L2: 150000, L3: 400000 }
    severity_block: ["P0", "P1"]
    converge_on: all
    termination_enforce: advisory
    report_gate_enforce: advisory
    early_completion:
      enabled: false
      minimum_completed_rounds: 1
```

Phase 05의 find→refute→triage→rework 적대적 반복 루프입니다. 기본은 꺼져 있습니다. `lenses`가 각
라운드에서 찾을 관점, `refuters`가 라운드당 반박자 수(모든 finding 을 한 번에 판정하고, 과반이 반박해야 기각 — 동률은 생존), `max_iterations`가 라운드 상한,
`dry_rounds`가 "신규 발견 0"이 몇 라운드 연속이면 수렴으로 볼지입니다.
`max_cycle_rounds`는 같은 사이클의 모든 run 을 합친 라운드 상한입니다. 닿으면 `sage review-loop next`가
`ASK`로 사용자에게 계속·잔여 승인·멈춤을 묻습니다. 키가 없어도 기본값(L3 5 · L2 3)이 적용됩니다.
`converge_on`은 수렴 기준입니다. 기본 `all`은 생존 지적이 0 이어야 수렴합니다. `blocking`(opt-in)은
차단 지적 — P0·P1(항상)과 그 밖의 `severity_block` 심각도, 판단 안 된 크리티컬 P2 — 이 0 이면 비차단 잔여를 기록하고
`CONVERGED_RESIDUAL`로 승인하며, 그 승인은 보증 저하 `REDUCED_BY_POLICY`로 남습니다. 크리티컬 P2 는
자동으로 고치지 않습니다. 신규 blocking CLI run은 내부 정책2로 열립니다. P0/P1과 다른 자동 재작업 차단이
0인 완전한 라운드 뒤 완전한 확인 라운드 1회를 수행한 후 최종 미해결 목록을 묻습니다. 새 P0/P1은 재작업으로
돌아가며 새 Critical만으로 확인을 반복하지 않습니다. 신규 발견 dedup과 이전 활성 Critical 재검토를 구분하고
5필드 origin을 이월합니다. 중간에는 Critical 사용자 응답을 요구하지 않습니다. 최종 `ASK CRITICAL_P2`에서
표시된 `--claim <claimprefix>@<finalroundhashprefix>`(12@12, round prefix 최소 12)를 복사해 기존
`decide --finding`으로 항목마다 결정합니다. 부분 결정은 나머지 ASK를 유지하며 승인/임의 다음 라운드를 열지
않습니다. fix는 해결 증거가 아니므로 재검증하고, accept는 같은 origin·주장·영향에만 적용합니다. 확인 전
상한에서는 partial 목록·미검증 범위를 보고하고 BLOCKED BUDGET_ITER/CYCLE_CAP으로 닫을 수 있습니다.
Fast 하한과 예산/상한은 면제·자동 연장하지 않습니다. 버전 없는 legacy run은 즉시 ASK와 plain claim prefix를
유지하며 소급 변환하지 않습니다. 새 사용자 설정은 없습니다. 분류는 `critical_p2`(소문자 id
목록)로 바꿀 수 있고, 없으면 `unauthenticated_crash`·`exposure_or_traversal`·`wrong_content_served`·
`deploy_breakage`·`security_setting_regression`·`silent_data_corruption` 여섯 개입니다. 두 키는 run 을 열 때의
값이 그 run 끝까지 적용됩니다. `blocking`은 **실험적**입니다 — 리뷰를 덜 하게 만드는 규칙이라, 실제 L3
사이클에서 결함을 놓치지 않는지 확인하기 전까지는 기본값으로 바꾸지 않습니다.
정책2의 이월 Critical 수정확인만 `status: fixed`와 `critical_review.resolution`을 사용합니다.
정확한 사용자 fix 결정·변경 근거·고유 검증자의 엄격 과반이 필요하며, 단순 fix 선택이나 부수효과 설명만으로
자동 해소하지 않습니다. 근거가 없으면 활성으로 보존해 최종 판단을 받습니다. 일반 finding/legacy는 유지합니다.
감사-only 승인도 close 직전 공통 verdict를 검산합니다. [수정확인 입력·검산 계약](cli-reference.md)을 따르십시오.

`termination_enforce`/`report_gate_enforce`는 `off | advisory | enforce`이며, `enforce`는 06 작성을
실제로 차단합니다. 표준 사이클의 정식 절차이고, 명시적으로 허용된 L2/L3에서만 쓰는 축약판은 아래
Fast Cycle입니다.

`early_completion`은 사용자의 명시적 승인으로 수렴 전에 루프를 닫을 수 있게 하는 옵트인이며 기본은
꺼짐입니다. 블록 자체가 없으면 꺼진 것으로 읽습니다. `minimum_completed_rounds`는 엔진 하한이 1이고
프로젝트가 올릴 수만 있습니다 — 0을 허용하면 "리뷰 0라운드 승인"이 설정 한 줄로 열립니다. 이
옵트인은 게이트를 **느슨하게** 하는 방향이라, 판정 토큰은 `APPROVED`를 유지하되 Phase 05가
`Review-Assurance: REDUCED_BY_USER_AUTHORIZATION`을 함께 적어 나중에 읽는 사람과 CI 권위가 수렴
승인과 구분할 수 있게 합니다. **설정을 켠 것은 개별 실행의 승인이 아닙니다** — 사유·승인자·확인
토큰은 close 시점에 사용자가 직접 줍니다.

### Fast Cycle

```yaml
pdca:
  fast_cycle:
    enabled: false
    reason_required: true
    minimum_rounds: { L2: 1, L3: 1 }
    minimum_lenses: { L2: 2, L3: 2 }
    lenses:
      L2: [correctness, error_handling, convention]
      L3: [correctness, security, data_integrity, concurrency]
    standard_transition:
      enabled: false
```

Fast Cycle은 L2/L3의 별도 축약 절차이며 일반 override가 아닙니다. `enabled`는 공유 정책이고 기본값은
false입니다. `reason_required`는 true로 고정되며 완화할 수 없습니다. 최소 라운드는 1 이상, 최소
렌즈는 2 이상이어야 하고 각 후보 목록은 최소 수 이상이어야 합니다. 실행자는 `sage-cycle-fast`에서
Fast level·렌즈 수·한 줄 사유를 모두 입력합니다. 실제 Risk Level은 composite 00에 별도로 남고 Fast
level이 이를 낮추지 않습니다. `sage-init`과 `sage-profile-modify`가 이 공유 설정을 대화로
수집합니다.

`standard_transition`은 이미 진행 중인 Standard Cycle을 `sage fast-cycle convert`로 Fast 계약에 넘길
수 있게 하는 별도 옵트인이며 기본은 꺼짐입니다. 블록이 없으면 꺼진 것으로 읽습니다. 켜면 composite
계획 없이도 Fast 리뷰 최소치에 도달할 수 있으므로, 문서가 아니라 감사 레코드가 그 run이 어떻게
Fast로 들어왔는지에 대한 유일한 증거가 됩니다. 전환은 문서를 쓰지 않고, 전환된 run은 감사에 남은
phase 목록이 담고 있는 pre-implementation phase만 면제받습니다. **설정을 켠 것은 개별 전환의 확인이
아닙니다** — `--confirm FAST-CONVERTED`·사유·승인자는 전환 시점에 사용자가 직접 줍니다.

### Components

```yaml
components:
  - id: backend
    paths: ["backend/**"]
    runtime_models: { claude: opus, codex: gpt-5.6-terra }
  - id: frontend
    paths: ["frontend/**"]
```

Components는 implementer roster와 ownership routing에 사용됩니다. `sage generate --kind roster`가
`implementer-<component>` spec을 생성합니다.

### Phase 04 체크리스트 스캔

```yaml
checklist_scan_targets:
  - label: "03 implementation"
    glob: "plan_docs/03-implementation/**/*.md"
    is_impl: true
  - label: "backend plan"
    glob: "backend/plan_docs/*.md"
```

각 항목은 `label`과 project-relative `glob`이 필수이며 `is_impl`은 선택 boolean입니다. 절대경로,
UNC/rooted 경로, Windows drive-relative 경로(`C:private/*.md`), `..` 세그먼트와 제어문자는
거부됩니다. 실제 매치도 realpath로 다시 검사하므로 symlink를 통해 저장소 밖 문서를 읽을 수 없습니다.
이전 버전에서 잘못된 항목이 조용히 무시됐다면 새 버전의 `sage generate`는 기존 산출물을 보존하고
FAIL합니다. profile을 수정한 뒤 다시 생성하세요.

### Team runtime

```yaml
team:
  core:
    leader:
      enabled: true
      runtime: { model: opus, effort: xhigh }
    reviewer:
      enabled: true
      runtime: { model: opus }
```

변경 후 `sage install --force`를 실행하면 Claude CORE agent frontmatter에 model과 effort가
재배포됩니다. Codex agent 파일은 같은 필드를 실행 설정으로 해석하지 않으므로 validate가 무동작
설정을 경고합니다.

### Governance 문서

```yaml
governance_docs:
  - { doc: "docs/architecture.md", label: "시스템 아키텍처" }
  - { doc: ".github/SECURITY.md", label: "보안 정책" }
```

각 항목은 프로젝트 상대경로와 80자 이하 한 줄 label입니다. 경로 포인터만 `AGENT_GUIDE.md`의 관리
블록에 렌더되며 risk trigger는 포함하지 않습니다. 변경 후 `sage sync-overlays`를 실행합니다.

### 지식 캡처

```yaml
knowledge_capture:
  vault_path: "/path/to/obsidian/vault"
  provider: obsidian
  scan_before_dev: true
  update_after_dev: true
  fast_cycle_dashboard: false
  note_convention:
    folder: "wiki"
    required_structure: {}
```

`vault_path`가 비면 vault 기능은 비활성입니다. write-back 깊이는 Phase 00 risk tier를 따르며 L2/L3는
배경, 설계결정, 변경, 검증, 재발방지를 포함하는 심층 노트를 요구합니다.
`fast_cycle_dashboard: true`이면 Fast run 종료·중단 뒤 vault에 프로젝트별 파생 dashboard를
갱신합니다. 감사 정본은 항상 `.sage/fast_cycle.jsonl`이며 dashboard 실패는 이미 기록된 종료를
되돌리지 않습니다.

### Feedback

```yaml
feedback:
  enabled: false
  block_release: false
  record: false
  record_target: auto
```

활성화하면 소스의 `sage-feedback ::` 마커를 추적합니다. `block_release`는 CI가
`sage feedback --release-gate`를 호출할 때 미해결 blocking marker로 릴리즈를 차단합니다.

### Verification

```yaml
verification:
  commands:
    build: "npm run build"
    test: "npm test"
    lint: "npm run lint"
  acceptance:
    enabled: true
    require_for_risk: [L2, L3]
    statuses: [PASS, FAIL, "NOT TESTED", N/A]
    unresolved_statuses: [FAIL, "NOT TESTED"]
    report_gate_by_risk: { L2: advisory, L3: enforce }
    waiver: { enabled: true }
```

검증 명령은 프로젝트가 소유합니다. SAGE는 profile과 phase 문서에 선언된 명령·증거를 연결하지만,
프로젝트별 build system을 추측하지 않습니다.

`acceptance`는 요구사항별 수용 증거 매트릭스입니다. 빌드·테스트가 통과해도 "사용자가 요청한 기능이
실제로 동작한다"는 별개로 증명해야 한다는 전제 위에 있습니다. 기본 `enabled: true`이고
`require_for_risk`에 포함된 위험도는 Phase 04에서 각 요구사항에 `PASS/FAIL/NOT TESTED/N/A`를
기록해야 합니다. `report_gate_by_risk`는 `unresolved_statuses`(기본 FAIL·NOT TESTED)가 남아있을 때
06 작성을 막을지 결정하며, **L3는 profile만으로 advisory로 낮출 수 없습니다.** 예외가 필요하면
`waiver`로 사이클·요구사항 ID가 정확히 일치하는 명시적 CLI grant만 사용합니다 — 조용한 통과는
없습니다.

`waiver`를 사용하는 프로젝트는 1.3.13부터 한글 `Cycle-Stem`과 Fast 합본의 필수 ID를 [발급 명령](cli-reference.md#인수-면제-발급)에 지정할 수 있습니다.

### 기타 게이트 토글

| 키 | 기본값 | 의미 |
|---|---|---|
| `pdca.cycle_binding_visibility` | `gated` | 게이트 **통과** 줄에 결속 cycle stem을 어디까지 표기할지. `gated`는 판정 줄이 생기는 경우(L2/L3 통과·WARN)에만. `all`은 L1·L0 통과에도 한 줄을 내보낸다 — 장수 브랜치에서 오결속을 눈으로 잡을 때 켜되, 편집마다 한 줄이 쌓인다. 결속 증거 자체는 이 설정과 무관하게 `.sage/override.jsonl`에 남는다 |
| `pdca.retro.report_gate_enforce` | `off` | `sage retro --check` 실행 여부를 Stop 훅이 사후 확인. `enforce`는 세션당 최대 1회 BLOCK |
| `pdca.writeback.depth_review_gate` | `off` | L2/L3 write-back 노트가 host self-review를 거쳤다는 자기선언(`Depth-Self-Review: performed`)을 Stop 훅이 확인 |
| `conventions` | `[]` | 스택별 컨벤션 문서 포인터. `[{ scope, stack, doc, file_globs }]` |
| `context_management.compaction` | `enabled: true` | 세션 압축 시 보존할 항목(`architectural_decisions`, `open_bugs` 등)과 최대 스냅샷 크기 |
| `hooks.register` | `[claude]` | 어느 host에 hook을 등록할지. cross-model 프로젝트는 `[claude, codex]` |

`context_management.compaction.enabled`는 단계별 snapshot 보존을 제어합니다. Phase04→05에서 수동 `/compact`나 `계속` 입력을 기다리게 하는 옵션이 아닙니다. 압축 시점은 호스트 런타임에 맡기며, 자동 압축 뒤 현재 workflow·문서·검증된 snapshot으로 이어갑니다. 손상·stale 자료나 기존 ASK/BLOCKED는 계속 중단 사유입니다.


## Runner 결과와 소유권

`verify-changes.sh`의 PASS는 실행한 check의 성공이며 전체 요구의 통과가 아닙니다. 0개 실행·profile 부재는 `NO_EVIDENCE`, 명령 실패는 FAIL입니다. 기존 exit는 성공·생략 0, 명령 실패 1, profile이 있는 상태의 잘못된 level 2를 유지합니다. 필수 증거 부재는 해당 ID의 `NOT TESTED`로, 원문 관측은 evidence/notes에 기록합니다. `verification.project_local_script`가 `sage_harness/verify-changes.sh` 또는 구 선언 `scripts/verify-changes.sh`이고 대상 파일이 있으면 force 설치도 보존합니다. 공유 YAML에는 `/` 표기를 사용하세요. Windows는 두 지원 경로의 native 표기도 인식하며 임의 경로 정규화는 하지 않습니다.

복구 조건·단독 계획 확인·Windows 셸 제한은 [압축 복구 절차](context-recovery.md)를 따릅니다.

## 종료 판정과 사용자 중단 (1.3.12)

정책2 `blocking`(전 P2 차단 경로 제외)의 판정·조기 완료 자격은 run 시작 당시 cfg/risk를 사용합니다. 실행 중 반복·토큰 상한이나 `early_completion`을 편집해도 같은 run의 `next`와 `close`가 갈라지지 않습니다. `termination_enforce`와 Done Criteria는 현재 설정·증거를 확인합니다. legacy·`all`·전 P2 차단의 기존 threshold 의미는 유지합니다.

`USER_STOPPED`는 새 설정이나 조기 승인 옵션이 아니라 `review-loop abort`의 미승인 종료 사유입니다. 사용자 사유·확인이 필요하며 0라운드·CONTINUE·ASK·STOP 대기에서도 중단할 수 있습니다. 지적·누적 라운드/토큰·사이클 상한은 초기화하거나 연장하지 않습니다. Fast 최소 라운드와 명시 렌즈는 해당 open에 결속됩니다. [명령과 호환 갱신](cli-reference.md)을 따르세요.

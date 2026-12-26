# 압축 후 재작업 스냅샷 선택 — 개발 인계 (1.3.14)

[#54](https://github.com/SeJonJ/SAGE/issues/54)의 복구 경계 오선택을 수정했습니다. [macOS·Windows 검증](docs/plan_docs/04/compact-reentry-snapshot-selection.md), [독립 cross-review](docs/plan_docs/05/compact-reentry-snapshot-selection.md), [완료 보고](docs/plan_docs/06/compact-reentry-snapshot-selection.md)를 확인하세요.

## 이전 인계 — 1.3.13 당시 기록

# 한글 사이클·Fast 합본 인수 면제 발급 — 개발 인계 (1.3.13)

[#52](https://github.com/SeJonJ/SAGE/issues/52)의 두 발급 결함을 수정했습니다. [완료 보고](docs/plan_docs/06/acceptance-waiver-grant.md)와 [macOS·Windows 검증](docs/plan_docs/04/acceptance-waiver-grant.md)을 확인하세요.

## 이전 인계 — 1.3.12 당시 기록

# 리뷰 종료·사용자 중단 복구 — 개발 인계 (1.3.12)

2026-12-05 사용자 지시로 문서 갱신→커밋/PR→CI 확인/main 병합→릴리즈/위키 갱신을 진행합니다. #50의 구현·독립 QA/리뷰와 macOS/Linux/Windows 명시 범위 검증을 마쳤으며, [완료 보고](docs/plan_docs/06/review-termination-abort.md)에 인계합니다. 아래 1.3.11 인계는 당시 기록이며 현재 미커밋·미배포 상태를 뜻하지 않습니다. 현재 출하 결과는 PR·tag workflow·공개 패키지에서 확인합니다.

## 이전 인계 — 1.3.11 당시 기록

# Critical P2 최종 일괄 판단 — 개발 완료 인계

> [!important] 최종 인계 — Phase06 종료 (2026-12-01)
> 구현·독립 검토·이번 변경 관련 검증 및 Phase06 기록을 완료했다. Windows Claude P1 흐름과 Codex Critical-only→확인→최종 ASK까지 실제 모델 근거가 있다. Codex 준비부터 Windows 종료 확인까지17분21초, 재시작/리뷰 재호출0이다. 추가 제품 수정은 없다.
> 최신 patch: E/candidate-phase06-complete.patch.
>
> 결속: E/phase06-closure-20261201/completion.json. 상태는 DEVELOPMENT_COMPLETE_NOT_RELEASED이며 미커밋 작업트리는 보존한다. 아래 날짜별 부분/차단 기록은 과거 이력이다.


> [!note] 당시 기록 Windows 실제 모델 검증 (2026-11-30)
> Claude 일반 진입 통과·P1 재작업 부분검증(원본 러너 FAIL, 재시험 refuter 미실행). 원본 러너 FAIL/이전 Mac 러너 PASS 증거 보정·Codex 사전 sandbox 차단은 마지막 부록과 windows-live-20261130/report.md를 따른다. 제품 코드 추가 수정은 없다.

> [!note] 당시 기록 추가시험 (2026-11-30)
> 일반 진입·P1 재작업: Claude 두 건 PASS, Codex 두 건 BLOCKED. 세부는 이 문서 마지막 부록과 native-review-20261130/report.md를 따른다. Windows 실모델은 사용자 준비 전까지 보류다.


> [!note] 당시 기록 인수 후보 — 2026-11-29 Windows 후속
> source7 제품24파일 SHA `fac12a6462a03ffefa2c20a712c644f2545e0d23d33b9bbec14bbb300608ddaf`. 제품runtime은source6와같고 testfixture2곳만Windows이식성을보완했다. Windows선별1346PASS/7skip, 신규Critical258PASS/skip0.
>
> 최신미커밋patch는evidence의 `candidate-with-windows.patch`, 결속은 `windows-final-delivery.json`이다. 아래source6 수치는11월28일당시기록이며 후속상세는마지막Windows부록을따른다.

상태: **개발·명시된 macOS 제품검증·독립 QA/리뷰 완료, 미커밋·미배포 후보**.

- Issue: https://github.com/SeJonJ/SAGE/issues/48 (open).
- 식별자: `critical-p2-final-review`, branch `fix/critical-p2-final-review`.
- base/HEAD: `51259cb7bd57f0d3ee7f5b950c4e355db53ceb6e` (v1.3.10).
- MacBook Pro · `/Users/sejon/project/sage_project_worktree/critical-p2-final-review`.
- 제품23파일 source6 manifest SHA256: `a54ffff83bf713caa5cd6c39ce9e163be497d2ba7150d85273d4b371be00e303`.
- [완료 보고](docs/plan_docs/06/critical-p2-final-review.md), [최종 QA](docs/plan_docs/04/critical-p2-final-review.md), [독립 검토](docs/plan_docs/05/critical-p2-final-review.md).
- 영구 설계: Obsidian `SAGE - Phase05 Critical P2 최종 일괄 판단 설계 (26.11.28)` revision5. [snapshot](docs/superpowers/specs/2026-11-28-critical-p2-final-review-design.md), [실행 계획](docs/superpowers/plans/2026-11-28-critical-p2-final-review.md).

## 구현과 경계

신규 blocking run은 P0/P1·Critical 이외 차단 해결 뒤 완전 확인1회→최종 미해결 일괄 판단으로 진행한다. Critical 자동수정 금지·명시 origin이월·기각/일반화 과반·최종 claim@round 결정·partial 결정·정확한 fix권한과 실제 fixed검증을 유지한다. legacy/all/전P2차단·caps/token/Fast 최소·승인 자격은 유지한다. 과거 terminal을 매번 복제하지 않고 확인 이력으로 사용해 후속 B/C 판단이 고착되지 않는다.

엔진 비도그푸딩: 00~06 문서·독립 QA/리뷰를 차용했고 개발 중 SAGE 자체 gate/audit를 자기 승인 권위로 쓰지 않았다. CLI는 격리 fixture/설치 후보 제품시험에만 사용했다.

## 검증

- 신규43 PASS/skip0. 최종 전체4,280 cases·118groups·exit0, 비skip4,266/skip14.
- wheel6·설치policy/fixed·양host CORE6hashpair·auditCI·Py310syntax11·diff-check PASS.
- QA AC01~16 제품fixture/설치후보 기술수용, native review LOCAL_CANDIDATE_ACCEPTABLE·남은must-fix0.
- 원 R1 P2 및 QA갭의 RED/수정/독립 재검증을 형제 증거 폴더에 보존. 앞선 준비273건·중간green/의도중단을 최종green으로 대체하지 않았다.

## 미실행과 재개

실모델 무입력/무편집·실제 host compact·Windows native·Py310fullruntime은 NOT_TESTED. GitHub CI·commit/push/PR/merge/release·사용자 설치본 반영 미수행. 사용자 최종 인수·배포 승인과 개발 후보 적합을 구분한다.

전체 제품 변경과 신규 `test_critical_p2_final_review.py`, 00~06 및 준비/인계 문서는 **미커밋 working tree**다. 다음 지시가 오면 같은 후보의 최종 hash·기준 SHA·범위를 먼저 대조한다. 증거는 MacBook Pro · `/Users/sejon/project/sage_project_worktree/critical-p2-final-review-evidence/`의 source6/final-postcheck/full6/qa-final6/review에 있다. 영구 정본 raw는 `{VAULT}/raw/sage/2026-11-28-critical-p2-final-review/`다.

## 현재 추가 검증 — 2026-11-29

Windows11의Python3.10/3.11/3.12 선별 검증 완료: 신규Critical258 PASS/skip0, 최종유효1353cases(1346PASS/7skip). 시험준비2곳만YAML경로직렬화·LFbyte작성으로보완했고제품runtime/CORE/정책은source6와동일하다. source7제품24 SHA fac12a6462a03ffefa2c20a712c644f2545e0d23d33b9bbec14bbb300608ddaf, wheel7SHA d11140e7833fe5cd95d6204646119546e37ad61bda072db026fe8d8d8e7a9e94.

Mac영향100/Windows영향300/설치후보검증·추가독립검토PASS. 상세는동일stem04/06의11월29일부록·형제evidence/windows-20261129-001017/report.md를따른다.

상단source6/WindowsNOT_TESTED는11월28일완료당시기록이다. 최신미커밋인수후보는source7이며기존candidate.patch는역사로두고 candidate-with-windows.patch 및 windows-final-delivery.json을사용한다. 전체Windows회귀·실모델/hostcompaction·GitHubCI/통합/릴리즈/사용자전역설치는여전히미실행이다.

## 2026-11-29 실모델 후속 — Codex 한정 통과 / Claude 기록 차단

최신 인수 patch는 형제 evidence의 `candidate-with-real-model.patch`, 최종 파일 결속은 `real-model-20261129/final-delivery.json`이다. 기존 Windows/source6 patch와 결속은 당시 기록으로 보존한다. 제품 source7 24파일은 그대로이며 이번 인수 차이는 검증·인계 문서 갱신이다.

사용자 요청으로 Mac의 실제 Claude/Codex 구독 CLI를 실행했다. source7 제품24파일과 wheel7은 변경하지 않았다. 실제 모델 검사를 전체 NOT_TESTED로만 표기하던 상태에서 다음 범위로 세분한다.

- **Codex SCOPED_PASS:** 합성 R1의 Critical A/B만 남은 상태에서 시작 프롬프트1·후속 사용자 입력0으로 실제 FIND/REFUTE 두 세션 COMPLETE→A 근거 기각→확인 R2 기록→최종 B만 ASK→최종 질문을 확인했다. 소스/profile/CORE 변경·사용자 결정·close·Phase06는 없다. run rl-7d82c3e0cf87, 최종 hash b0f7108384e0d1576cef91c15af0f0024b088101c2f41756ee1499ae2ac2e8ea.
- **Claude BLOCKED_WRITES:** 실제 FIND/REFUTE는 A 기각·B 지지로 COMPLETE였으나 JSON sidecar 쓰기가 CLI 권한 검사(expansion obfuscation)에서 거부됐다. 감사는 R1/CONTINUE에 남아 있어 확인 R2·최종 ASK/전체 흐름은 미검증이다. 이 결과를 통과나 SAGE Critical 중간 ASK 재발로 해석하지 않는다.
- 초기 어댑터 read 누락·상태 명령 echo 권한·상속 host marker 충돌·native Write 거부와 후속 실행을 모두 별도 원본으로 보존했다. coordinator6·실제 완료 reviewer6세션의 측정합 new_input321889/output39524/cache2345209를 남겼다. preflight에서 reviewer spawn 전 차단된 usage unknown1건을 0으로 대체하지 않는다.
- 범위는 Mac·correctness1/refuter1·합성 R1/실제 R2·명시 CORE/시험 어댑터다. 전체 실모델00~06, native hook 자동발견·host compact, Windows 실제 모델·전체Windows회귀는 미검증이다. 기존 Windows 선별1353 cases는 별도 완료 근거로 유지한다.
- 상세: MacBook Pro · /Users/sejon/project/sage_project_worktree/critical-p2-final-review-evidence/real-model-20261129/report.md, evaluation-summary.json, manual-review.json, candidate-binding.json. 위키 별도 정본은 SAGE - Phase05 Critical P2 실모델 검증 결과 (26.11.29)다. commit/push/통합/배포·사용자 전역 설치 변경은 없다.

## 2026-11-30 Claude 실모델 재검증 — 한정 범위 통과

11월29일 Claude의 JSON쓰기 차단 후 사용자 재시험 요청으로, 시험용 report-only MCP 도구를 준비하고 새 소비 fixture에서 재검증했다. 셸 JSON/heredoc 대신 filename/content를 구조화 인자로 전달하며 source/profile/audit를 직접 쓸 수 없다. 오프라인10검사와 실제 세션의 단일 MCP 연결/첫 JSON 저장을 확인했다. SAGE 제품 코드·CORE·프로필·전역 권한/설치는 변경하지 않았다.

- **CLAUDE_SCOPED_PASS_AFTER_STRUCTURED_REPORT_WRITER**: 시작 프롬프트1·후속 사용자 입력0·coordinator1/FIND1/REFUTE1·자동 재시도0. 149.15초에 CONTINUE→실제 두 리뷰 COMPLETE→A refuted→확인 R2 기록→최종 B만 ASK→B fix/accept 질문을 관측했다. 권한 거부0이다.
- run rl-4de7c7e9b15c, 최종 hash 271d2fc3b8202654f3265c035d98f7e1b3e4abf79cdf19ca477cbfaff2e3441d. R1/R2 두 유효 round, confirmation complete=True, active B1/terminal A1. 실제 record 명령은1회 성공했다. 모델이 근거 없는 preexisting/exposure 필드를 기록 전에 스스로 제거해 두 번 저장한 것을 추가 round나 CLI 거부로 세지 않는다.
- 원문·origin·실제 반박표가 일치하고 소스/profile/CORE·감사 prefix 불변이다. 사용자 decide/close/APPROVED/Phase06는 없다. 실제 reviewer의 사용량은9762, coordinator 포함 추가 측정 new+output90980/cache624640이다. 이전 실패 포함 누적 측정 new+output452393/cache2969849와 과거 preflight unknown1건을 보존했다.
- source7 제품24파일 mismatch0·wheel7 SHA d11140e7833fe5cd95d6204646119546e37ad61bda072db026fe8d8d8e7a9e94 불변. 11월29일 Codex의 한정 통과와 별개로 Claude도 동일 시나리오를 확인했으며 과거 실패를 삭제하지 않는다.
- **범위**: Mac, L2/correctness1/refuter1, 합성 R1·실제 R2, 명시 CORE와 시험용 MCP 저장이다. 최초 발견부터 전체 실모델 round, 전체00~06·native hook/자동발견·compact·Windows 실모델·cross-model/Fast·사용자 인수/배포는 검증하지 않았다.
- 상세는 MacBook Pro · /Users/sejon/project/sage_project_worktree/critical-p2-final-review-evidence/real-model-20261130-claude-structured/report.md, result.json, manual-review.json, usage.json, candidate-binding.json이다. 별도 위키 정본은 SAGE - Phase05 Critical P2 Claude 재검증 결과 (26.11.30). 엔진/위키 commit/push·통합/릴리즈·사용자 전역 설치는 미수행이다.

최신 문서 포함 인수 patch는 형제 evidence의 `candidate-with-claude-recheck.patch`, 결속은 `real-model-20261130-claude-structured/final-delivery.json`이다. 기존 patch·과거 실패는 당시 기록으로 보존한다.

## 2026-11-30 일반 진입·P1 재작업 실모델 추가 검증

사용자 요청1·2를 실제 모델로 실행했다. 미리 만든 findings/run 없이 새 소비 프로젝트에 정상 설치하고 프로젝트 CORE·등록 훅·일반 도구로 시작했다. 전용 report-writer MCP나 시험 adapter는 없다. 각 시도는 최초 요청1·후속 사용자 입력0이다.

| 검사 | Claude | Codex |
|---|---|---|
| 1. 최초 발견부터 일반 Phase05 진입 | PASS — R1 기준·R2 확인 후 F1 최종 ASK | BLOCKED — 3round의 미확인1이 남아 BUDGET_ITER, 최종 ASK 미완료 |
| 2. P1+Critical → P1만 수정 → Critical-only 확인 | PASS — R1 동시 발견·P1 수정/4test PASS → R2 기준 → R3 확인·F2 ASK | BLOCKED — FIND의 P1/P2 원문 후 refuter context 시작 실패, 완료 round0·P1 미수정 |

Claude 두 건은 Critical 소스 불변, 실제 최종 NEXT 일치, 중간 질문0·사용자 decide/close/승인/소비Phase06 없음이다. P1 함수는 실제 KeyError에서 Catalog 반환으로 바뀌었다. 일반 Write/Edit·실제 post-write hook으로 보고서를 남겼다. 모든 CORE 지시 준수를 증명한 것은 아니며 영어 중간 메시지 같은 부가 불일치를 보고서에 남겼다.

Codex의 일반 진입은 실제 6CLI 검토 뒤 확인 불완전 상태에서 정확히 STOP/BLOCKED close했다. 독립 원문은 sandbox 파일 열람 오류를 보고했지만 footer tool_calls=0이므로 OS 원인을 재현 확정하지 않는다. P1 사례의 refuter 실패는 stderr의 `collab spawn failed / no rollout found`로 확인했다. 부모는 `--ephemeral`로 실행했으며 이것과 native context 실패의 인과 A/B는 미수행이다. Critical 정책 때문에 중간 ASK한 결과와 구분한다.

P1 사례는 실제 native05 post-write 관찰, 일반 사례는 shell 쓰기라 apply_patch matcher의05로그 미관찰이다. task-private 정상 훅 신뢰 UI/로그인셸 PATH 사전조건 보완 전 두 중단 시도도 보존했다. 전역 설정/설치나 우회 flag 변경은 없다.

측정: coordinator4+사전조건 중단2, 별도 CLI reviewer14, Claude native Agent3(whole modelUsage에 포함). 이번 new_input538537/output90324/cache9206695; 이전 실패 포함 누적 측정 new+output1081254/cache12176544. 과거 preflight unknown1건을 0으로 만들지 않는다. budget의 host 추정과 API 실측·구독 청구는 구분한다.

source7 제품24파일 mismatch0·wheel7 불변. **3번 Windows 실모델은 사용자 준비 안내 전까지 보류했으며 이번 실행0**이다. 전체 모델00~06·compact·cross-model/Fast·전체Windows·통합/배포·사용자 인수는 이번 범위 밖이다. 제품 코드/CORE/oracle·사용자 전역 설치 변경0, 엔진/위키 commit/push/PR/merge/release는 미수행이다.

보고: MacBook Pro · /Users/sejon/project/sage_project_worktree/critical-p2-final-review-evidence/native-review-20261130/report.md, results.json, usage.json, product-binding.json 및 각 `.evidence/manual-review.json`·실제 원문/감사. 영구 위키: [[SAGE - Phase05 Critical P2 일반 진입·P1 재작업 실모델 검증 (26.11.30)]]. Codex의 두 검사를 전체 통과로 주장하지 않는다.

## 2026-11-30 Windows 실제 모델 후속 검증

사용자는 “수정”을 Windows 테스트라는 뜻으로 정정했다. SAGE 제품 코드는 수정하지 않았다. 시험 전용 CLI/수집 스크립트·프로필 직렬화만 보완했으며 효과 없는 시험 폴더 ACL 가설 변경은 되돌렸다. source7 제품24파일 mismatch0·wheel7 불변이다.

- Windows11/Python3.12.10에서 **Claude 일반 진입**: 실제 최초 FIND → R1 Critical-only 기준 → R2 확인 → F1 최종 ASK, 시작 요청1·후속 사용자 입력0·Critical 코드 불변을 확인했다.
- **Claude P1 원본 시험**은 P1만 수정하고 R2 기준/R3 확인·F2 ASK까지 갔지만 필수 러너가 FAIL이었다. 정상 전체 workflow 통과로 세지 않는다. 직접 실행4tests는 PASS였다.
- 원인: 시험 프로필의 긴 명령이 YAML plain scalar에서 두 물리 줄로 접혔고, 설치 러너 awk가 첫 줄만 읽었다. 동일 YAML 객체·명령값의 한 줄 직렬화 대조에서 실제4tests/build/lint PASS를 확인했다. 원본 실패·profile/source/audit는 보존했다.
- **환경 보정 후 Claude P1 새 소비 시험** (`windows-p1-profile-format-check`): 사전 러너 실제3tests PASS 후, 실제 R1(P1+Critical) → P1만 수정·필수 러너 실제4tests/build/lint PASS → R2 Critical-only 기준 → R3 확인·F2 최종 ASK 동작을 관찰했다. 그러나 부모가 별도 반박자 없이 자기 세션에서 반박했다고 명시했다(native subagent0, CLI FIND3만 관찰).

  CORE의 별도 refuter 요구가 충족되지 않았으므로 전체 P1 workflow/독립 검토 통과로 세지 않는다. 전용 adapter/MCP·합성 findings/run은 없고 기존 시험 cap을 연장하지 않은 별도 격리 재시험이다.
- **Codex 실제 모델은 NOT RUN**: 모델 전의 native `codex sandbox`가 runner pipe-in 15000ms timeout으로 실패했다. SAGE를 import하지 않는 Python print 명령에서도 발생했다. OS 근본 원인은 미확정이다. 기존 elevated 선택을 유지했고 수동 전역 ACL·sandbox mode·우회 flag를 조작하지 않았다. 기본 진단의 read-ACL refresh/helper staging은 로그로 관찰했고 전체 OS ACL 전후 비교는 미실행이다. 시험 OAuth 사본 두 개는 삭제했다.
- **이전 Mac 기록 보정**: Mac native P1 러너의 PASS도 접힌 명령의 Python 첫 줄만 실행한 값이었다. 해당 PASS를 build/test/lint 전체 실행 증거로 보지 않는다. 별도 unittest4 PASS·실제 P1 함수 복원·Critical 루프 관찰은 유지한다. 제품 엔진 자체의 기존 독립 회귀 결과와 이 소비 러너 증거를 구분한다.
- 이번 Windows 측정 new+output536189/cache8955672, 이전 실패 포함 누적 측정 new+output1617443/cache21132216; 과거 preflight unknown1건 유지. native Agent는 whole modelUsage에 포함해 중복 합산하지 않는다. CLI 비용/감사 추정 budget을 실제 청구·hard API cap으로 해석하지 않는다.
- 기존 Windows 선별1353cases·신규Critical258PASS는 이전 별도 근거다. 이번 범위는 actual Claude Phase05 세 소비 시도이며 전체 Windows/모델00~06·compact·cross-model/Fast·모든CORE 준수·사용자 인수/통합/릴리즈는 포함하지 않는다. 제품코드/전역 CLI설치 변경0, 전역 CLI·Codex설정 해시는 실제 사후 대조했다.

보고: MacBook Pro · /Users/sejon/project/sage_project_worktree/critical-p2-final-review-evidence/windows-live-20261130/report.md, manual-review.json, usage.json, product-binding.json, received/ 실제 원문/감사와 원본/재시험 archive·manifest. Windows 원본은 GamingDesktop · D:\dev\sage-critical-p2-live-20261130.

영구 정본 [[SAGE - Phase05 Critical P2 Windows 실모델 검증 (26.11.30)]]. 엔진/위키 commit/push·PR/merge/release는 미수행이다.

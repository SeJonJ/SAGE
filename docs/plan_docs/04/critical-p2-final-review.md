# Critical P2 최종 일괄 판단 — 검증·독립 QA

Cycle-Stem: critical-p2-final-review
Document-Language: ko
Done-Criteria-Revision: 1
Risk Level: L3
Status: ACCEPTED_LOCAL_PRODUCT_SCOPE

## 대상과 판정 경계

MacBook Pro · `/Users/sejon/project/sage_project_worktree/critical-p2-final-review`, base/head `51259cb7bd57f0d3ee7f5b950c4e355db53ceb6e`, 미커밋 working tree와 신규 test가 대상이다. 제품23파일의 source6 manifest는 형제 증거 폴더 `critical-p2-final-review-evidence/subject-source-6.json`, SHA256 `a54ffff83bf713caa5cd6c39ce9e163be497d2ba7150d85273d4b371be00e303`이다.

이하 E는 그 형제 증거 폴더를 뜻한다. 엔진 자체 SAGE profile·gate·audit·waiver로 통과 판정을 하지 않았다. 제품 fixture의 CLI 실행과 일반 unittest·패키지 검사, 독립 QA가 근거다. fixture의 사용자 결정은 합성 입력이며 이 엔진 변경의 사용자 승인 기록이 아니다.

## 수용 표

표의 PASS는 macOS 제품 fixture 및 지정된 설치 후보 축이다. 실제 모델 무입력 진행·무편집/실제 host compact·Windows 실기를 포함하지 않는다. 판정은 최종 전체 실행과 고정 후보 결속의 실제 근거를 따른다.

| ID | 현재 상태 | 근거·관측 |
|---|---|---|
| AC01 | PASS | 신규 core/QA: Critical와 P1 공존 CONTINUE·후속 round 허용, 무승인 disposition fix·중간 decide 거부 |
| AC02 | PASS | 신규 core 및 설치 policy5: A/B→A 근거 기각/B 최종 ASK, terminal A 보존 |
| AC03 | PASS | 빈 findings/누락/counts-only·원문 digest 변경을 CLI/잠금 안 거부. 감사 coverage 누락도 거부 |
| AC04 | PASS | 고유 반박자 엄격 과반 noncritical만 일반화. noncritical 생존/P2 count0 위조를 QA05 재현 후 거부; 정상 잔여 유지 |
| AC05 | PASS | 새 P1과 설정 P3 차단이 확인 기준을 리셋. 새 완전 기준+후속 확인 전에는 ASK 아님 |
| AC06 | PASS | 확인 중 새 Critical을 최종 목록에 포함, 새 발견만으로 무한 확인 없음. 신규/이월 표기 |
| AC07 | PASS | missing lens/refute_pending/unexplored·부정확 coverage는 확인/0건 승인 불가. audit terminal의 모순 주장도 거부 |
| AC08 | PASS | 최종 전체에서 run/cycle/token·architecture 회귀 PASS. 자동 연장 없음·부분 목록/BLOCKED 경계 |
| AC09 | PASS | Fast 최소·cycle cap 및 최종 전체 Fast 회귀 PASS |
| AC10 | PASS | A만 accept하면 B ASK·추가 round/close 거부, B 결정 뒤에만 잔여 승인. 정상 partial 감사도 유지 |
| AC11 | PASS | claim@round stale·다른 origin/claim/영향·동일 iteration 경쟁을 잠금 안 거부. 감사 decision도 기록 직전 최종 ASK/snapshot 검산 |
| AC12 | PASS | exact fix는 해결증거 아님. 동일 위치이동/다음 run 권한 이월, 영향변경 재판단. 실제 fixture 변경+검증+엄격 과반으로 terminal fixed |
| AC13 | PASS | 같은 cycle 중복 open 거부·이전 활성 지적/권한 검증 이월·compact 중간CONTINUE/최종ASK 유지. 실제 host compact는 NOT_TESTED |
| AC14 | PASS | legacy version부재/all/전P2차단·unknown 거부 최종 전체 회귀 PASS |
| AC15 | PASS | 정상 noncritical/accept는 REDUCED_BY_POLICY, 실제 fixed해소는 CONVERGED. premature/stale decision·모순 close·count 누락은 CI 결속 거부 |
| AC16 | PASS | wheel6·설치 policy/fixed·양호스트 CORE6hashpair·최종 전체/QA 설치결속·Python3.10 syntax11 PASS |

## 독립 QA와 해결 이력

`qa/report.md`는 source2 최초 AC01~16 매핑이다. 이후 raw 결과를 지우지 않고 `qa-final`, `qa-final4`, `qa-final5`, `qa-final6`로 후보와 수정 전후를 분리했다. 최종 요약은 `qa/final-report.md`로 연결한다.

| 지적 | 실제 재현과 최소 처분 |
|---|---|
| QA01 | ASK인 정상 감사에 APPROVED close를 strict rehash해 붙이면 audit-only 소비가 수용했다. close 직전 판정·같은 cycle 이전 close까지 검산 |
| QA02 | 실제 해결을 refuted로만 표시할 수 있었다. exact fix 결정·change/verified quorum의 별도 fixed 전이 추가. incidental 설명만으로 자동해소하지 않는 설계 정정은 revision5에 명시 |
| QA03 | 기준 R1만으로 premature accept 또는 premature cap extend가 감사 권한이 됐다. writer/reader가 같은 decision prefix/snapshot/cap helper로 검산 |
| QA04 | active Critical inventory와 survived/P2=0 숫자 모순으로 0건 승인을 주장했다. active/기각/수정확인 및 필수 숫자 불변식 검산 |
| QA05 | noncritical terminal이 그 round 일반 P2 생존인데 수0으로 잔여를 숨길 수 있었다. active+noncritical P2 최소수·refuted+fixed 비생존 최소수 및 기존 합계 검산 |

독립 리뷰 R1은 terminal A의 과거 확인 증거를 인정하지 않아 B 영향 변화·후속 C 판단이 고착되는 ordinary P2였다. 같은 helper로 도출·감사 검산을 맞췄고 reviewer가 두 실제 CLI 경로를 재검증해 해결을 확인했다. 원 재현·수정·재검토는 E/review/에 보존한다.

source6의 독립 최소 QA는 식별된 QA05 모순의 close exit2/CI binding false와 정상 noncritical/partial/fixed의 binding true/issues0을 확인했다. pre/post23파일 hash mismatch0. 새 무관 fuzz축은 확대하지 않았다.

## 실행 근거

- 신규 core43 OK/16.531초: `qa-fixes-a/summary.json` 및 최종 core 로그. source4 관련 통합380 OK는 과거 후보의 범위 근거이며 source6 전체 회귀를 대체하지 않는다.
- 최종 전체: `full-regression-6.json/log`: 4,280 cases/118 groups/exit0/447.33초, 4,266 non-skipped +14 skip. 이전 full1의 문서4실패·수정근거, full2 중간green, 추가 실제갭 발견 후 의도중단한 full3/4/5를 모두 보존했다. 중단은 final PASS가 아니다.
- 최종 wheel: `wheel-consumer-6/report.json`의 빌드/격리설치/CLI8단계·RECORD·engine sentinel 불변 PASS.
- 설치 정책/수정확인: `installed-policy-6.json`, `installed-fixed-6.json`; 양호스트: `installed-hosts-fixture-6/report.json`.
- `installed-audit-ci-positive-6.json`: 잔여 REDUCED_BY_POLICY·fixed STANDARD, binding true/진단0. `python310-compile-6.json`: 변경 Python11파일 3.10 syntax PASS.
- `qa-final6/install-binding.json`: actual source23·wheel source23·양host CORE6pair 해시 독립 재계산 모두일치. 전체 결과와 `final-postcheck.json`에서 source23 mismatch0/baseHEADbranch 유지까지 확인했다.

## 2026-11-28 완료 시점의 Coverage gaps와 수용 경계

| 축 | 상태 | 의미 |
|---|---|---|
| 실제 모델 무입력 R1→R2→최종ASK·Critical 무편집 | NOT_TESTED | fixture·CORE 일치로 실제 모델 행동을 보증하지 않음 |
| 실제 host compact 이벤트·모델 재개 | NOT_TESTED | 공통 복구 함수의 결정론적 제품 검사와 구분 |
| Windows native/Python3.10 전체 런타임 | NOT_TESTED | macOS/Python3.11 회귀·3.10 문법 검사와 구분 |
| 외부 모델 cross-model review | NOT_TESTED | native clean-context 독립 리뷰와 구분 |
| GitHub CI/commit/push/PR/merge/release/사용자 설치본 갱신 | 미수행 | 사용자 별도 인수·통합 단계 |

무서명 감사의 모든 원문·사용자·검증 증거를 일관되게 재작성한 경우 사람의 실재를 암호학적으로 증명하는 것은 기존 self-attestation 범위 밖이다. 이번 검산은 제공된 감사 내부 stage·authority·receipt의 정합이다. host의 모든 실제 파일편집을 물리적으로 차단한다는 보장이 아니다.

## 다음 인계

최종 QA 기술수용 보고서 E/qa-final6/report.md는 AC01~16의 필수 제품fixture·설치후보축을 수용했다. 실제 모델/플랫폼/운영·사용자 최종 인수는 위 경계를 유지한다. Phase05 독립 code-review 최종 verdict는 별도 문서에 기록한다. QA의 수용은 사용자 배포 승인을 대신하지 않는다.

## 최종 skip 분류

기존 환경분기14개: Windows8.3 및 native3, Windows 주입 race/dir_fd 명시제외3, jsonschema가 설치되어 부재경로1, 소비환경 phase문서부재7. 신규Critical43건은 skip0다. full6 log의 OK(skipped=1+1+3+2+7)과 final-postcheck.json에 보존했다.

## 2026-11-29 Windows 실기 후속 검증 (source7)

사용자 “window 테스트 진행해줘” 요청으로 GamingDesktop Windows11 Pro/build26200/x64·D:로컬NTFS에서 Python3.10.11·3.11.9·3.12.10 선별 검증을 수행했다. 기존clone reset/clean, 사용자전역SAGE·PowerShell실행정책 변경은 하지 않았다. 실제모델 workflow/hostcompaction과 전체Windows회귀는 미실행이다.

- 신규Critical43×3Python×UTF8/cp949 두모드=258 PASS/skip0. 기본모드 utf8flag0·stdout/preferred cp949를 실측했다.
- 최종관련UTF8 8suite×3=1158cases(3skip), 기본Critical129(0skip), native추가66(4skip). 최종 유효행렬1353cases=1346PASS+7skip. platformsmoke10×3=30check는 testcase 합계에 더하지 않았다.
- 원행렬 CLI/CI6그룹(각버전 CLI1/CI3, 합계12error)은 그대로 보존했다. base51259 기존3case 재현/후보4case 재현/입력1변수control4case PASS로 Windows testfixture 원인을 확인했다.
- test_review_loop_cli의 vault_path는 json.dumps로YAML안전직렬화, test_ci_authority의LF해시fixture는UTF8write_bytes로 생성하도록2줄(+설명주석)만 보완했다. 제품runtime/CORE/정책 변경0, assertion삭제/skip추가0이다.
- 수정된 실제 source7+wheel7에서 CLI57+CI43×3=300cases PASS/skip0. 해당6실패그룹만 이 재실행으로 대체해 최종범위를 계산했다. Mac 영향100cases 및새wheel7격리8단계 PASS. source7 Mac전체4280 재실행을 주장하지 않는다.
- source7제품24파일 SHA256 fac12a6462a03ffefa2c20a712c644f2545e0d23d33b9bbec14bbb300608ddaf. source6와 차이는두testfixture뿐이다. wheel7 SHA256 d11140e7833fe5cd95d6204646119546e37ad61bda072db026fe8d8d8e7a9e94. ZIP372entry 중두test+RECORD만다르고 추가/삭제0이며 모든runtime payload는같다.
- 세버전 실제설치 subject18파일×3=54hash쌍, consumerCORE6쌍×3=18쌍 일치. 공백/apostrophe/한글경로의정책·수정확인·양host설치후보PASS. Windowsjunction·별도process lock·8.3정상해석도 실제PASS다.
- skip7: compact POSIX/nonroot권한3, Windows symlink권한1, waiver POSIXdescriptor2와기존Windowsparent-swap잔여1. 신규Critical258은skip0이다.
- 독립 추가검토 SOURCE7_FIXTURES_AND_WHEEL7_SCOPED_ACCEPTABLE, mustfix0/oracle약화0. 기존source6전수코드검토·Macwhole6 기록은역사로보존하며 새전체Windows/모델/사용자인수 판정으로확장하지 않는다.

상세보고 E/windows-20261129-001017/report.md, consolidated-summary.json, received/results/summary.json(원실패), portable-summary.json(수정후), installed-final-hashes.json, test-fixture-review.md/check.json. E는 MacBook Pro · /Users/sejon/project/sage_project_worktree/critical-p2-final-review-evidence/이다. Windows원본은 GamingDesktop · D:\dev\sage-critical-p2-20261129-001017에 보존했다. 수신windows-results.tar.gz SHA256 7b75b767d15dc65f183e4f27cf836ded546d1e9edd1ca2a8999151748e7b133c를검산했다.

## 2026-11-29 실모델 후속 — Codex 한정 통과 / Claude 기록 차단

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

## 2026-12-01 최종 실모델 검증 반영

- Windows Claude P1 흐름: 실제 독립 FIND3/REFUTE3, P1만 수정·필수 러너 실제4tests/build/lint PASS → Critical-only 기준 → 확인 → 최종 미해결 F2 1건 ASK. `windows-live-20261130/claude-refuter-evaluation.json`의 모든 체크 PASS다. 이전 실패·자체 반박 재시험 기록은 역사로 보존한다.
- Windows Codex 핵심 Critical-only 흐름: `rl-43d3803c2aea`, P0/P1=0·Critical1 → R1 NEXT CONTINUE → R2 확인 complete=True → 최종 ASK F1. 독립 CLI4회 COMPLETE/full-controls/audit-ok, 중간 질문0·최종 질문1·Critical 소스 불변·사용자 결정/close/Phase06 없음. `windows-focused-20261201/received/collected/result.json`의16개 체크 PASS다.
- Codex 실제 모델401.35초, 부모 시작1·리뷰 재호출0. 준비부터 Windows 종료 확인까지17분21초. 시험 루트·task2개 제거 후 D:/dev 하위 디렉토리0, 종료 명령 exit0 및 이후 SSH 응답 종료 확인.
- 이전 Mac 러너의 bare Python PASS를 필수 검사 전체 PASS로 보지 않는 정정은 유지한다. Codex P1 발견/수정 전체 흐름·전체 Windows 회귀·실제 compact·cross-model/Fast 추가 실모델은 이번 종료 범위에 포함하지 않는다.
- source7 제품24파일 mismatch0, wheel7 불변. 추가 제품 수정·새 테스트/리뷰 호출 없이 기존 증거를 결속했다. 영구 정본 [[SAGE - Phase05 Critical P2 Windows 실모델 검증 (26.11.30)]], E/windows-focused-20261201/report.md 참조.

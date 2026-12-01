# Critical P2 최종 일괄 판단 — 구현 기록

Cycle-Stem: critical-p2-final-review
Document-Language: ko
Risk Level: L3
Done-Criteria-Revision: 1
Status: IMPLEMENTED_AND_VERIFIED

## 사용자 결정과 실행 경계

- 사용자: “좋아 이제 sage-cycle 기반으로 개발 시작해줘”. Critical-only 후속 확인 1회·최종 일괄 판단·새 P0/P1 수정 복귀를 승인했다.
- 영구 정본 revision5와 동일 stem 00~02를 입력으로 구현한다. 문서와 코드가 다르면 구현 편의를 이유로 범위를 줄이지 않는다.
- SAGE 엔진 비도그푸딩: 00~06 문서 방식·순차 구현·독립 QA/리뷰를 사용하되 개발 중인 CLI/gate/audit를 자기 승인 권위로 사용하지 않는다. 제품 fixture의 CLI 왕복은 허용한다.
- commit/push/PR/merge/release 및 사용자 설치본 갱신은 별도 지시 전 수행하지 않는다.
- 실행: Codex 순차 위임. 설정 모델 프로필이 없는 엔진이므로 모델을 임의 선택하지 않고 native host 상속을 사용한다. 독립 리뷰는 새 문맥으로 수행하며 cross-model 실검증과 구분한다.

## 소스 편집 전 소유권

| 역할 | 소유 파일 | 통합 |
|---|---|---|
| implementer-a | scripts/sage_harness/hooks/runtime/loop_audit.py, review_rounds.py, sage/commands/review_loop.py, 신규 test_critical_p2_final_review.py, 기존 review 회귀 fixture 중 legacy 고정에 필요한 부분, run-all.sh 신규 suite 등록 | 정책 version·inventory·confirmation·CLI/잠금 guard를 한 담당자가 연결 |
| implementer-b (a 이후) | CORE sage-review spec/render, review-protocol, profile 설명, runtime/CLI ko/en 표기 및 필요한 compact_reentry 연결 | a가 확정한 API/receipt를 읽어 동일 동작 설명 |
| root | 03~06 기록, 검증 실행·수정 통합, 위키 정본·로드맵·이슈 상태 | 파일 소유 충돌 없이 순차 진행 |
| QA/reviewer | 읽기 전용 독립 평가·재현·결과 보고 | 소스 직접 수정 없이 root에 finding 전달 |

## 구현 체크리스트

- [x] AC01~09: 미결 Critical 중간 대기 해제·critical-only 기준 round 뒤 완전 확인 1회·상한/Fast 예외.
- [x] AC02~04/07/11/13: origin 기반 이월·명시 반박/재분류·coverage 누락 및 counts-only 방어·감사-only 판정.
- [x] AC10/12/15: 최종 snapshot 결정·partial 결정·수정과 해결 구분·동일 권한 이월·기존 승인 자격.
- [x] AC14: legacy version 부재·all·전 P2 차단 불변. 신규 blocking run만 version2.
- [x] AC16: CORE spec/render/한영 안내·복구·wheel consumer 계약.
- [x] 새 동작의 RED→GREEN 근거를 보존한다.
- [x] 관련 회귀·전체 run-all.sh·Python3.10 문법·격리 wheel 소비자 검증을 수행한다.

## 검증 계획과 기준선

기존 기준선: main51259cb에서 관련 5개 suite 273건, 0실패/0skip. 준비증거 baseline-result.json 참조. 새 기능 검증이 아니다.

실행 증거는 MacBook Pro · `/Users/sejon/project/sage_project_worktree/critical-p2-final-review-evidence/`에 보존한다. TMPDIR도 그 하위다. 전역 python 환경을 바꾸지 않고 기존 Python3.11/PyYAML/jsonschema를 사용한다.

- 신규 suite → 관련 review/compact/CI/Fast/standalone suite → 전체 run-all.sh 순서.
- 독립 bundle/wheel consumer: scripts/ci/check_consumer_integrity.py의 명시 work-dir 사용.
- 실제 모델·Windows native 수용은 fixture와 구분하며 미실행 시 NOT_TESTED로 기록한다. 미측정 비용이 드는 peer 명령을 임의 실행하지 않는다.

## 변경·실행 결과

핵심 3모듈의 구현을 진행 중이다. 첫 3개 CLI 회귀는 GREEN이며 전체 수용/회귀 통과를 뜻하지 않는다. 구현 담당자 최종 결과와 root 독립 실행 근거를 후속 기록한다.

### RED 근거와 진행 중 판단

- `implementer-a/red.log`: 중간 Critical이 있는 실제 CLI의 기대 CONTINUE가 기존 ASK여서 핵심 2개 실패. 원인에 맞는 RED를 확인했다.
- `implementer-a/red-boundaries.log`: 추가 경계 17개 중 refuters2/도착1, 위치이동 결정소실, legacy→v2 지적소실, run 반복상한 후 추가round가 실패했다. 수정 중이며 전체 green으로 표시하지 않는다.
- Ruling: 위치/현재 id는 locator이고 동일 지적의 origin과 구분한다. 단순 줄 이동만으로 사용자 권한을 무효화하지 않는다. 영향 field 결속 검사는 실제 코드 영향 동일성의 완전한 증명으로 과장하지 않는다.
- Ruling: 새 설정이나 bulk CLI를 추가하지 않는다. legacy 테스트는 버전 부재 fixture로 고정하고 신규 CLI default 정책을 별도 테스트한다.

- Ruling: 신규 정책2의 --claim 값에 claimprefix@finalroundhashprefix를 사용한다. 같은 주장의 다른 최종 round에 낡은 사용자 답변을 적용하지 않기 위한 최소 CLI 값 보완이다. legacy plain prefix·기존 명령/옵션은 유지한다. 테스트로 새 final round의 stale 토큰 거부를 확인한다.

- Ruling: 신규 정책2 open은 동일 cycle의 미종료 run이 있으면 잠금 안에서 중복 개설을 거부한다. 최종 판단 대기를 새 run으로 우회하거나 compact 후 중복 개설하지 못하게 하는 AC13 경계다. legacy open 계약과 다른 cycle 동시 실행은 유지한다. 닫힌 이전 run의 지적/권한은 검증 후 이월한다.

### root 통합 소유권 추가 — CI 소비 검사

- 실제 독립 재현: 체인은 유효하지만 정책2 inventory/confirmation이 없는 감사가 CI 보증 판단에서 STANDARD로 읽혔다. 근거 `ci-policy-red-repro.json`.
- root 소유: `sage/ci_authority.py`, `scripts/sage_harness/hooks/tests/test_ci_authority.py`. CI 직접 체인 소비 3경로(보증 결속·Done Criteria·Fast)에 공통 순수 요약의 critical_policy_issues를 연결한다. 핵심 정책을 복제하지 않는다. 기존 계획의 소비자 보완 범위이며 승인 조건을 추가로 완화하지 않는다.

- root CI 보완: 세 직접 소비 경로에 공통 summarize_records의 critical_policy_issues를 연결했다. 신규 CI 회귀는 RED(3 tests/4 assertions 실패) → GREEN, 전체 test_ci_authority 43 tests/OK. 기존 native 핵심 신규 suite도 root 독립 실행 28 tests/OK로 확인했다. 근거 root-ci-red.json/root-ci-green.json/root-core.json. 아직 전체 회귀·wheel·QA/독립 리뷰 전이다.

### 첫 통합 실행과 문서 보완

- 첫 전체 run-all: 4,265 test executions / 118 groups / exit1. 실패4건: 문서 source hash 불일치 2건, EN troubleshooting 실제 출력 예시 1건, 동일 hash 불일치가 드러난 release_readiness 문서 짝 1건. 근거 full-regression-1.json/log.
- b가 한국어 source와 영어 mirror 내용을 맞추고 LF 정규화 SHA256 marker를 갱신한다. `.format` 변수형 예시를 기존 oracle이 literal로 읽는 한계는 이번에 테스트를 바꾸지 않고 실제 고정 stale-token 진단 예시로 처리한다.
- 격리 wheel1: 번들 RECORD·8개 설치/제품 단계 PASS, engine sentinels unchanged. 별도 설치본 정책 probe도 A/B→A 기각/B 최종 ASK→합성 사용자 수용→정책 잔여 close PASS. 합성 제품 승인이지 이 엔진의 승인 권위가 아니다.
- 설치본 감사 원문을 CI 공통 소비 경로에 넣은 양성 검사에서 REDUCED_BY_POLICY/진단0을 확인했다. Python3.10으로 변경 Python11개를 문법 컴파일했다.
- 문서 보완 후 후보 source manifest를 다시 고정하고 전체 run2와 wheel2를 실행한다. 첫 실패를 전체 PASS로 덮어 쓰지 않고 원 로그를 보존한다.

### 독립 QA의 추가 경계와 수정

- QA-01: 유효 round 체인 뒤 미결 Critical을 무시한 APPROVED close를 재hash해 붙였을 때 audit-only 소비가 close를 신뢰했다. 기존 writer는 거부하지만 읽기 전용 승인 경계도 같은 최종 판정을 검산해야 한다. `qa/probe-result.json`으로 재현했으며 a가 공통 검산을 보완한다.
- QA-02: 사용자 fix 권한 후 실제 수정확인도 refuted로만 남길 수 있었다. 수정확인과 기각을 구분하라는 기존 설계에 맞춰 신규 v2 Critical에 한정한 명시 fixed 전이를 추가한다. change·verification 근거, 정확한 fix 권한, 검증 과반이 필요하며 fix 선택만으로 해결되지 않는다. 일반 finding 정책 전체 변경은 포함하지 않는다.
- b가 확정 surface에 맞춰 CORE/protocol/한영 문서를 동기화한다. 최종 소스 재동결 후 전체 회귀·wheel·양 호스트 설치 후보를 다시 확인하며 source2 결과는 후속 변경 완료의 증거로 쓰지 않는다.

### 감사-only 의미 검사 후속 보완

- QA-03: 기준 R1만 있는 감사에 premature accept를 넣으면 기존 reader가 이를 현재 권한으로 읽었다. 실제 최종 ASK였는지 decision 직전 prefix 판정·snapshot/claim/origin/category/sidecar·사유/주체를 검산하도록 writer 계약과 맞춘다. 같은 종류의 premature cycle_cap 연장도 cap 도달/ASK·choice/extend·cap_before/after를 검사한다.
- QA-04: active Critical inventory를 유지하면서 survived/P2 수만0으로 바꾸면 0건 CONVERGED를 주장할 수 있었다. sidecar 원문을 못 읽는 승인 소비에도 active inventory와 severity/receipt의 필수 불변식을 검산한다.
- source3 전체 실행은 추가 실제 갭이 발견된 시점에 task subprocess만 SIGTERM해 의도 중단했다. full-regression-3.json(exit-15), interruption.json을 보존한다. 앞선 green을 최종 수용으로 승격하지 않고 수정후 source4 및 전체 필수 검사로 대체한다.
- 무서명 감사의 모든 원문·외부 증거를 공격자가 일관되게 재작성하는 경우 사람의 실재/진위를 암호학적으로 입증하는 것은 기존 모델의 범위 밖이다. 이번 보완은 제공된 감사 안에서 stage·authority·receipt의 의미 정합을 검산하는 범위다.

- QA-05: terminal noncritical는 해당 round에서 일반 P2 생존이다. active만 검산하면 재분류 후 숫자0으로 잔여를 삭제할 수 있어, active+noncritical의 P2 생존 최소수와 refuted+fixed의 비생존 최소수를 검산했다. accepted+residual 합계 및 필수 confirmation 숫자 타입도 기존 필드로 검산한다. receipt에 없는 disposition/exposure는 추정하지 않는다.
- source4 전체도 QA-05 재현 후 의도 중단했다. source5 제품23파일 SHA256 `19a3189664c069124572de25c6b287b68e83d4791586bc7c822f6e4b0a5c3327`로 동결했다. core41 OK/17.149초. 독립 QA 최소 재검증, fresh native 코드 읽기 검토, 최종 whole5/wheel5를 병행하되 최종 04/05 판정은 모두 확인한 뒤 한다.

### 독립 native 리뷰 R1 — 정상 후속 검토의 고착

- reviewer는 source5 전체23파일을 새 문맥으로 검토하고 pre/post hash일치를 확인했다. ordinary P2 R1: R1 A/B→R2 A기각/B최종ASK→Bfix 뒤 영향변화 또는 신규C 상황에서 과거 baseline A를 매 round 재요구해 CONTINUE가 끝나지 않았다. Critical P2로 분류하지 않았으며 실제 진행 결함이라 수정했다.
- `critical_confirmation_origins` 공통 helper는 같은 cycle에서 마지막 상태가 terminal인 과거 origin을 확인근거로 인정한다. 다시 active가 된 origin은 제외한다. 현재 active 누락은 먼저 거부하며 이번 coverage에는 실제 이번 입력만 남긴다. terminal A를 sidecar에 반복 복제하는 회피는 하지 않았다.
- 도출·audit 검산이 같은 helper를 사용한다. 두 실제 정상경로 RED→GREEN 및 core43 OK/16.531초, Python3.10 문법·diff-check PASS. source6 제품23파일 지문 `a54ffff83bf713caa5cd6c39ce9e163be497d2ba7150d85273d4b371be00e303`로 동결했다. reviewer의 해당finding 재검토 및 최종 whole/wheel6 결과 뒤 수용을 확정한다.
- 검토 해석: 이미 fix가 승인된 B와 새 pending C는 B를 다시 묻지 않고 C만 최종 판단 대상으로 삼는다. 기존 'Critical 이외 차단0/새 Critical만으로 확인구간 무한추가 금지'와 일치하므로 별도 정책 확대를 하지 않는다. C 결정 뒤 기존 B권한으로 fixed 진행 가능성을 독립 재검토한다.

### 최종 source6 검증

- `full-regression-6.json/log`: 4,280 cases / 118 groups / exit0 / 447.33초. 14개는 기존 환경분기 skip이며 실제 실행된 non-skipped는4,266개다. 신규 Critical43은 skip0/PASS.
- skip14: Windows8.3·native3, Windows 주입 race/dir_fd 제외3, jsonschema설치시부재경로1, 소비자 phase문서부재7. 누락을 테스트 통과로 바꾸지 않는다.
- wheel6(8제품단계·RECORD·engine sentinel), 설치policy/fixed/양host6hashpairs, auditCI양성, Python3.10 syntax11, diff-check PASS. 독립 QA가 actual/wheel23파일과 CORE6pair를 재계산했다.
- `final-postcheck.json`: source6 SHA 일치/23mismatch0, branch fix/critical-p2-final-review, HEAD51259cb7 유지. 제품 소스 동결 뒤 추가 수정 없음.
- QA최종기술수용: AC01~16 제품fixture·설치후보축 PASS. native code-review의 최종 적합과 사용자의 인수/배포는 별도다.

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

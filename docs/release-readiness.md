# 릴리스 준비 상태

이 문서는 SAGE 를 릴리스할 수 있는 상태인지 **무엇으로 판단하는가**를 적는다. 판단 결과는 여기 적지
않는다 — 결과는 사이클마다 바뀌고, 바뀌는 값을 문서에 박아 두면 문서가 곧 거짓이 된다. 현재 상태는
POSIX에서는 `python3 scripts/ci/publish_preflight.py`, Windows에서는
`py -3 scripts/ci/publish_preflight.py`로 현재 상태를 확인한다.

이 문서가 한국어 authoring source 이고, [release-readiness.en.md](release-readiness.en.md) 는 그것을
옮긴 영어 mirror 다. 먼저 이 문서를 고치고 mirror 를 맞춘다 — mirror 첫 줄의 `sage-doc-source` hash
가 그 방향을 강제한다.

## 준비 상태는 두 값뿐이다

| 상태 | 뜻 |
|---|---|
| `NOT READY` | 미해결 P0/P1 이 있거나 증거가 서로 어긋난다 |
| `READY_FOR_USER_RELEASE_DECISION` | 증거가 일치하고 독립 검토가 끝났다. **릴리스 여부는 사용자가 정한다** |

`RELEASED`는 이 목록에 없다. 도구는 릴리스 가능 여부까지만 말하고, 실제 릴리스는 사람의 결정이다.
검사 도구가 그 경계를 넘으면 승인이라는 절차 자체가 사라진다.

## 릴리즈 노트 작성 원칙

앞으로 모든 새 릴리즈 노트는 반드시 한글로 작성합니다. 제품명·명령·설정 키 등은 원래 표기를 유지할 수 있습니다. 1.3.9 EGM 릴리즈 노트는 구현 전 계획 맥락 검토 기능만 포함하고, 일반 CI와 배포 전 수동 macOS 검사를 분리한 운영 변경은 제외했습니다. 이후 릴리즈는 각 변경의 사용자 영향을 기준으로 범위를 정합니다. 이 제외는 변경 코드나 검증을 제거한다는 뜻이 아닙니다. 이전 버전의 과거 기록은 소급 번역하지 않습니다.

영어 PR 제목과 CI 항목이 자동으로 들어오지 않도록 태그 push 전에 CHANGELOG를 바탕으로 한글 본문을 확정하고 GitHub Release 초안에 작성합니다. 현재 게시 workflow는 기존 본문을 보존하지만 초안을 자동으로 공개하지는 않습니다. PyPI 게시 성공을 확인한 뒤 해당 초안을 별도로 공개하고 실제 본문이 승인한 한글 노트인지 확인합니다. 자동 생성 노트를 그대로 게시하지 않으며, 노트 준비만으로 배포 승인을 대신하지 않습니다.

## 무엇이 릴리스를 막는가

`publish_preflight.py`의 각 검사는 독립이고 전부 실행된다. 첫 실패에서 멈추면 두 번째 문제를 다음
실행에서야 발견하게 되고, 준비가 한 번에 한 개씩만 진행된다.

| 검사 | 막는 이유 |
|---|---|
| `tag-version` | tag 와 `__version__`이 다르면 사용자가 설치한 것과 tag 가 가리키는 것이 다르다 |
| `version` | `0.0.0` 류 자리표시자로 올리면 되돌릴 수 없다 |
| `pyproject-version` | `pyproject.toml` 과 `__version__`이 다르면 PyPI 에 올라간 버전과 `sage --version` 이 다르다 |
| `catalog` | 한쪽에만 있는 key 는 런타임 fallback 으로 조용히 넘어가고, 사용자가 빈틈을 대신 발견한다 |
| `localization-debt` | 인벤토리가 0 이어도 남은 누출은 따로 센다. 부채를 목록에 적어 뒀다는 사실은 출하 근거가 아니다 |
| `docs-pair` | 한쪽 언어만 갱신된 채 릴리스되면 두 문서가 갈린다 |
| `inventory` | 인벤토리가 코드와 일치하고 catalog 미이관 사용자 표시 literal이 0건이어야 한다. 최신 목록은 완료를 뜻하지 않는다 |
| `upgrade` | 실제 v0.9.84 소비자에 신규 managed CORE 파일과 receipt를 함께 배포해야 한다. 명령·테스트 등록만으로는 충분하지 않다 |
| `mutation` | 추적 파일에 미커밋 변경이 있으면 릴리스 근거의 대상이 어긋난다. 사용자 승인 여부는 별도로 확인한다 |
| Windows 데스크톱 증거 | `publish_preflight`가 대신 세지 않는다. 그 SKU 에서 실제로 돈 기록이 없으면 자동 제거는 미검증이고, 문서가 말하는 지원 범위와 검증한 범위가 갈린다 |

`publish`는 되돌릴 수 없다. PyPI 는 같은 버전을 다시 올릴 수 없고, tag 는 남의 clone 으로 이미
퍼진다. 그래서 이 검사는 "빌드가 되는가"가 아니라 **"아티팩트가 주장하는 것과 저장소가 주장하는 것이
같은가"** 를 본다.


## 1.3.11 Critical P2 변경의 검증 범위

신규 blocking run은 Critical P2 발견 시 중간 사용자 대기 대신 P0/P1 해결 뒤 확인1회·최종 일괄 판단으로 진행합니다. 자동 수정 금지·활성 지적 origin/근거 이월·최종 snapshot 결정 결속·legacy/상한을 유지합니다. 제품 회귀와 Windows 선별 검증, Windows Claude P1 흐름·Codex Critical-only 핵심 실모델 관찰은 [해당 완료 기록](plan_docs/06/critical-p2-final-review.md)에 연결합니다. 같은 제품 payload의 과거 검증과 새 릴리스 commit의 CI·패키지 공급 검증을 구분하며, 릴리스 준비를 이유로 완료된 실모델 시나리오나 전체 Windows 회귀를 반복하지 않습니다.

## 플랫폼 계약

PR의 CI 성공은 해당 commit의 자동 검사를 통과했다는 뜻입니다. 독립 L3 리뷰 승인이나 릴리스
승인을 대신하지 않습니다. 엔진 checkout의 자기 `validate`를 승인 권위로 사용하지 않고,
별도 빌드한 wheel을 새 consumer에 설치해 번들 무결성과 CLI 제품 동작을 확인합니다.
overlay·#36 통합과 후속 복구 후보의 플랫폼 결과·한계는 [검증 기록 인덱스](plan_docs/README.md)에서
확인하고, 현재 commit의 CI 상태는 PR checks와 대조하세요.

`scripts/ci/platform_smoke.py`가 Linux·macOS·Windows 11 데스크톱에서 같은 항목을 확인한다. POSIX
둘은 매 PR 의 hosted matrix 에서 돌고, Windows 는 아래 **self-hosted 전용 job** 에서 돈다.

- 설치
- 한국어·영어 도움말이 서로 다른 화면을 낸다
- local profile 의 언어 설정이 실제로 화면을 바꾼다
- 사이클 문서 언어가 선언되고 Phase 00 에 마커가 기록된다
- `validate`가 문서화된 exit code 로 판정에 도달한다
- hook 진입점이 보고된다
- `PYTHONIOENCODING=ascii`에서 `UnicodeEncodeError`가 나지 않는다
- 신·구 레이아웃에서 등록한 project hook adapter 가 실제 hook 트리를 `/` 구분자로 가리킨다

이 스크립트는 **bash 를 쓰지 않는다.** bash 없는 환경에서 도는지가 검사 대상인데 검사 도구가 bash 를
요구하면, 그 환경은 영원히 미검증으로 남는다.

실패한 플랫폼은 skip 이 아니라 실패로 남는다. 조용한 skip 은 통과로 세어져 플랫폼 하나가 미검증인 채
릴리스에 실린다.

## 일반 CI와 배포 전 macOS 검사

일반 PR/main CI의 제거 검증은 Ubuntu Python3.10·3.11·3.12와 macOS Python3.12의4조합입니다. macOS3.10·3.11의 테스트를 삭제하지 않고 `.github/workflows/macos-compat.yml`의 수동 검사2조합으로 분리했습니다. hook 회귀·패키징·platform smoke·publish preflight와 Windows 승인 조건은 유지합니다. 이 분리는 runner 요청을 줄이며 GitHub의 macOS 용량을 보장하지 않습니다.

workflow가 main에 반영된 뒤 Actions → **macOS compatibility (release precheck)** → **Run workflow**에서 배포할 후보의40자리 소문자 commit SHA를 입력합니다. 두 Python에서 기존 uninstall smoke/race/core를 순차 실행하며 입력 형식과 실제 checkout SHA가 일치해야 검사합니다. maintenance branch/tag 이름이나 짧은 SHA는 거부합니다. 저장소를 쓸 수 있는 유지관리자가 실행하는 절차이며 `contents: read`만 사용합니다.

배포 전에는 일반 CI와 이 수동 검사2개가 모두 같은 후보 commit에서 성공했는지 확인한 뒤 그 commit을 tag로 지정합니다. 이 workflow는 배포하지 않으며 기존 publish workflow가 결과를 자동 조회해 차단하는 새 gate도 아닙니다. main 반영 전에는 새 수동 버튼을 사용할 수 없고, 로컬 스크립트 검증을 GitHub-hosted 실행 성공으로 기록하지 않습니다.

## Windows 증거는 hosted 러너가 만들 수 없다

GitHub-hosted `windows-latest`의 실체는 **Windows Server 2025** 다. 그 러너의 초록은 backend 회귀
증거로 유효하지만 **데스크톱 SKU 증거가 아니다.**

**로그는 이제 둘을 구별한다.** capability 진단·smoke·race smoke·core checks 네 로그가
edition·build·product type·filesystem·process bitness 를 각각 낸다. 그래도 hosted matrix 에서
Windows 를 뺀 이유는 따로다 — 그 값을 읽는 일이 **사람의 단계**로 남기 때문이다. 초록 자체는 두 SKU
에서 똑같이 생겼고, 요약 줄을 되짚지 않으면 구별이 서지 않는다. 실제로 이 사이클에서 Server 러너의
초록을 데스크톱 증거로 읽을 뻔했고, 그때 막은 것은 주석이었다.

그래서 사람이 매번 옳게 읽기를 요구하는 대신, **범위 밖 러너가 데스크톱 증거로 읽힐 자리 자체를
없앴다.** CI 안에서 이 증거를 만드는 자리는 `windows11_uninstall` self-hosted 전용 job 하나다.

| 항목 | 값 |
|---|---|
| 러너 | `[self-hosted, windows, x64, win11, sage-uninstall]` |
| 실행 조건 | 같은 저장소 PR 에 `run-win11-uninstall` 라벨을 **붙이는 사건** (`labeled`) |
| 실행하지 않는 경우 | fork PR·`synchronize`·`opened`·`reopened`·push |
| 실행 전 관문 | `windows_capability_report.py --require-product-support` (모든 native 실행보다 먼저) |
| 실행 항목 | rename probe·capability report·platform smoke(3.12)·uninstall smoke·race smoke·core checks (py 3.10·3.11·3.12) |

라벨은 **상태가 아니라 승인 사건**이다. 라벨이 붙어 있다는 이유로 새 커밋이 자동 실행되지 않으므로,
다음 커밋을 검증하려면 라벨을 떼었다 다시 붙인다. checkout 은 `head.sha`로 고정되고 증거 단계가 실제
트리와 그 값을 대조하므로, **증거와 커밋이 1:1 로 묶인다.**

제거 검사는 `SAGE_UNINSTALL_REQUIRE_PRODUCT_SUPPORT=1` 엄격 모드로 돈다. 정책 거부 1건, 실제 제거
0건, 세 scope 중 하나라도 미실행이면 non-zero 다 — 거부 계약 단언으로 **갈음하는 것 자체가 실패**다.
그 갈음이 열리면 이 job 은 실제 제거를 한 번도 하지 않은 채 증거를 만들었다고 말한다.

**증거는 그 SKU 에서 실제로 돈 기록이다.** 요구 항목은 edition·build·product type·filesystem·process
bitness·실제 removal 수·policy refusal 수·검증 대상 커밋이고, 이 job 은 그 기록을 **반복 가능하게**
만드는 자리다. 같은 항목과 같은 커밋을 남긴 Windows 11 데스크톱 직접 실행 기록도 같은 증거로 센다 —
대체할 수 없는 것은 SKU 이지 실행 방식이 아니다. 어느 쪽 기록도 없으면 그 플랫폼의 자동 제거는
미검증이다.

> **현재 상태 (1.3.4 기준).** 이 job 은 저장소에 등록된 러너가 없어 **실행된 적이 없다** — PR 마다
> `skipped` 이고, 그 결과 전체 CI 가 초록으로 보인다. **그 초록은 "Windows 에서 통과"가 아니라
> "Windows 는 돌리지 않음"이다.** 1.0.0 · 1.1.1 의 Windows 증거는 Windows 11 데스크톱에 SSH 로 접속해
> 같은 스크립트를 직접 실행한 기록이다. 1.2.0 은 Phase 05 리뷰어 프로세스 경로(timeout 시 자식 종료 ·
> 입력을 읽지 않는 리뷰어의 timeout · UTF-8 입출력 · 실제 claude/codex 통제 인자)를 같은 방식으로
> 실행했다. 1.3.0 은 리뷰 라운드 사이드카 저장·경로 봉쇄(symlink 포함)·압축 재진입 문맥과 차단 기준 수렴의
> 새 묶음을 3.10 · 3.11 · 3.12 로 같은 방식으로 실행했다. 이때 함께 돌린 기존 묶음 일부(`test_vault` ·
> `test_generate` · `test_ci_authority` · `test_pre_implementation_gate` 등 23건)는 변경 전 커밋에서도 같은
> 줄로 실패하는 기존 Windows 실패라 후속 과제로 남겼다. 1.3.1 은 Fast 합본 잔여 승인·렌즈 영수증과
> `generate --from-drafts`(무덮어쓰기 게시·되돌림·잠금) 묶음을 포함한 14개 묶음을 3.10 · 3.11 · 3.12 로
> 1.3.0 소스와 나란히 실행했고, 1.3.1 에서만 실패하는 시험은 0 건이었다(버전마다 22 건은 1.3.0 에서도 같은
> 시험이 실패하는 기존 Windows 실패). 링크를 만드는 시험은 Windows 에서 건너뛴다. 1.3.2(세션 위험도 선언 범위)는
> **Windows 실기 없이** 배포했고, 그 확인은 1.3.3 에서 했다. 1.3.3 은 설치한 `sage-hook` 에 claude·codex 입력을 그대로 넣어
> 다른 드라이브의 확인된 밖 면제(1.3.2 분)와 짧은 이름 루트의 경로 경고를 확인했고, 새 시험을 3.10 · 3.11 · 3.12 로 실행했다.
> 같은 때 처음으로 전체 회귀 시험 파일(110개)을 Windows 에서 돌렸다. 처음 센 933/3,699 건은 관리자 권한 SSH 실행과 출력 인코딩
> 강제가 섞여 부풀려진 수였고, 실사용 조건(일반 권한 · 새 임시 폴더 · 인코딩 강제 없음)에서는 main 도 592 건이 실패한다 —
> 대부분 시험이 bash · 심볼릭 링크 권한 · UTF-8 출력을 가정한 이식성 문제이고, 거기서 찾은 제품 결함 두 건(설치 잠금 폴더 권한 ·
> Windows context snapshot)은 1.3.4 에서 고쳤다. 시험 이식성은 별도 이슈(#28)로 다룬다. 1.3.4 는 작업 스케줄러로
> 일반 권한 · 인코딩 강제 없이, 관리자가 만든 1.3.3 잠금 폴더가 남은 상태에서 install · generate · upgrade · uninstall 과
> context snapshot · restore 를 1.3.3 과 나란히 실행했고, 관련 시험 다섯 파일에서 1.3.4 에서만 실패하는 시험은 0 건이었다.
> 그때 드러난 uninstall 임시 보관소 잔여(1.3.3 에도 있음)는 #30 으로 따로 다룬다.
> **Windows 검증은 SSH 수동 실기로 한다**(Windows PC 가 상시 켜져 있지 않아 self-hosted 러너를 등록하지 않는다). 릴리스 전에
> 경로 · 파일 입출력 · 인코딩 · 하위 프로세스 · hook 진입점 · install/upgrade/uninstall 을 건드린 변경이면 이 실행을 사람이 챙긴다.

## 릴리스 후보를 만드는 방법

실험용 version 은 **임시 source copy 에서만** 바꿉니다. 실제 출하에서는 사용자 릴리스 승인 뒤
`pyproject.toml`·`sage/__init__.py`·`templates/project-profile.yaml`의 버전을 함께 갱신해 커밋합니다.
승인 전 실험용 stamp를 저장소에 남기면 후속 판정이 그것을 실제 버전으로 읽습니다.

```bash
# 저장소를 건드리지 않는 후보 빌드
git archive HEAD | (mkdir -p /tmp/sage-candidate && tar -x -C /tmp/sage-candidate)
# /tmp/sage-candidate 안에서만 version 을 바꾸고 빌드한다
```

`publish_preflight.py`의 `mutation` 검사는 미커밋 변경을 차단합니다. 사용자 승인 여부를 대신 판정하지는 않습니다.

## downgrade

자동 downgrade 는 없다. `sage upgrade --apply`가 남긴 backup 으로 복구한다. 보고서는
`.sage/upgrades/<run-id>.json`에 있고 Git 이 추적하지 않는다.

되돌리는 절차를 도구에 넣지 않은 이유는 upgrade 가 소유하지 않는 파일까지 함께 되돌려야 안전한
경우가 있기 때문이다. 무엇을 되돌릴지는 그 프로젝트의 상태를 아는 사람이 정한다.

## 1.3.8의 검증 근거 해석

이번 변경의 macOS 전체 회귀와 Windows 11 대상 검증은 [Q00 적용 완료 기록](plan_docs/06/q00-evidence-adoption.md)에 구분해 기록합니다. Windows 실기기 Python 3.10/3.11/3.12의 runner·설치·소유권 검증은 전체 Windows 회귀나 자동 제거의 새 전면 검증이 아닙니다. PR CI의 Windows self-hosted skip도 실기기 PASS로 바꾸지 않습니다. 릴리즈·PyPI 게시 결과는 tag workflow와 공개 배포물로 별도 확인합니다.

## 1.3.9 EGM 게시 이력

선택형 계획 맥락 검토의 [개발 cycle](plan_docs/06/egm-plan-review.md)은 종료됐으며 E01~E12와 독립 Phase05를 확인했습니다. 1.3.8에는 포함되지 않았으며 [1.3.9로 게시했습니다](https://github.com/SeJonJ/SAGE/releases/tag/v1.3.9). 개발 당시 검토 입력과 릴리즈 commit은 구분합니다. 태그 전에 해당 commit의 문서·패키지·CI·수동 macOS 근거를 대조하고 실제 게시 성공은 GitHub Release와 PyPI에서 별도로 확인합니다.

## 1.3.10 연속 실행·압축 복구 후보

[검증 기록](plan_docs/06/compact-continuity.md)은 정상 Phase04→05 대기 제거와 자동 압축 후 workflow 복구의 개발 근거를 구분합니다. macOS·Windows의 실제 모델 관측은 제한된 fixture의 결과이며 전체00~06/Fast·전체 Windows 회귀 통과가 아닙니다. Windows 예제 리뷰의 APPROVED는 엔진/릴리스 승인이 아닙니다. 최종 commit의 일반 CI·수동 macOS 검사, 독립 wheel 소비자 검사와 사용자 출하 승인 후 태그·게시를 진행합니다.

## 1.3.12 종료·중단 변경의 검증 범위

[완료 기록](plan_docs/06/review-termination-abort.md)은 macOS 전체 회귀, Linux 선별 회귀, Windows 11 Python3.10/3.11/3.12의 파일 잠금·CLI·양host 설치 후보 검증을 구분합니다. Windows 전체 스위트나 실제 모델의 고의 실패 관찰은 아닙니다. 구현 후보와 릴리즈의 버전·문서 변경을 별도 결속하고, 최종 commit의 CI·수동 macOS 검사·fresh wheel 및 공개 배포물을 확인합니다. 이미 검증한 runtime의 모델 시나리오를 새로 수행했다고 기록하지 않습니다.

## 1.3.13 인수 면제 발급 검증 범위

[Phase 04](plan_docs/04/acceptance-waiver-grant.md)는 macOS와 Windows 11의 격리 설치 후보에서 발급·조회·설치 훅을 확인한 결과와 기존 Fast 전환 테스트의 Windows 제약을 담습니다. 호스트별 훅은 테스트 입력으로 실행했습니다. 최종 패키지 검증은 공개 배포물의 해시와 새 환경 설치 결과로 확인합니다.

## 1.3.14 압축 복구 검증 범위

[#54](https://github.com/SeJonJ/SAGE/issues/54)의 재작업·열린 리뷰·종료 직후·정상 상위 경계를 macOS와 Windows 11 설치 후보에서 검증했습니다. 실제 자동 압축과 합성 훅 입력, 회귀 시험의 범위는 [Phase 04](plan_docs/04/compact-reentry-snapshot-selection.md)에 구분했습니다. 같은 후보의 외부 코드 검토와 최종 배포물 확인은 [완료 기록](plan_docs/06/compact-reentry-snapshot-selection.md)에서 추적합니다.

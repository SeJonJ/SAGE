# compact-continuity 기초 계획 (Phase00)

Cycle-Stem: compact-continuity
Document-Language: ko
Risk Level: L3
Done-Criteria-Revision: 1
- 대상: SAGE bug #46 / 기초 코드 c1bd670 (v1.3.9)
- 정본: 무중단 사이클과 자동 압축 복구 설계 revision 4 (design-final, ssot)
- 작성: Claude (Phase00~02 계획 전용). Phase03 이후는 Codex 담당.

## 1. 문제 정의
- sage-cycle이 QA(04) 완료 뒤 항상 멈추고 /compact 또는 계속 입력을 요구한다.
- 원인: 중립 spec `templates/core/skills/sage-team.md`와 CORE render `templates/core/framework/.claude/skills/sage-team/SKILL.md`의 Phase05 entry가 end the turn ... and wait를 지시한다.
- 압축 후 안내 `hook.compact.next`가 `/sage-team` 재호출에 고정되어 기획(00~02) 중 압축도 team 재선택을 유도한다.
- compact_reentry 안내 렌더에 입력 안전(제어문자·경로 탈출·인자 인용) 결함과 병합 초과 시 복구 신호 누락 가능성이 있다.
- `compaction.enabled=true`(기본값)는 snapshot 보존도 제어하므로 false 전환은 해법이 아니다.

## 2. 목표
1. QA 완료 근거를 04에 기록하고 enabled일 때 04 snapshot을 만든 뒤 사용자 입력 없이 sage-review로 진행한다.
2. 00~06 완료 경계 snapshot과 결정 발생 시 현재 문서 즉시 기록을 유지한다.
3. 압축 후 직전 SAGE workflow를 먼저 확인하고, 그 workflow 안에서 현재 문서 evidence로 재개 지점을 판정한다.
4. 기존 verification FAIL/BLOCKED, review ASK, 모호 cycle, 손상·stale snapshot, 예산·반복 상한은 중단 사유로 유지한다.
5. 압축은 승인·검증·Fast 전환 권한이 아니다.

## 3. 범위
- 포함: sage-team/sage-cycle/sage-plan/sage-review 중립 spec과 CORE render, `compact_reentry.py`, `hook_runtime.py`, i18n ko/en, profile-reference ko/en, 관련 회귀 테스트.
- 비범위: compaction 기본값 변경, SAGE의 호스트 압축 API 호출·threshold 제어, 새 영구 workflow 상태 DB·결정론 라우터, 별도 closed-run 자동 라우터, Fast 자동복구 수용, Windows/PowerShell native 수용, 사용자 전역 skill·settings 변경.
- 기록 전 결정·진행 중 메모는 자동 복구 대상이 아니며 재확인·재작업할 수 있다.

## 4. 운영 경계와 위험 (L3 근거)
- 양 호스트 SessionStart hook 출력 계약(단일 JSON, 2048바이트)과 승인·게이트 의미를 변경한다.
- 오구현 시 stale snapshot 통과, 비-SAGE 작업 탈취, ASK 무시, review run 중복 개설 위험이 있다.
- 실제 자동 압축 native 관측이 필요하며 mock으로 대체할 수 없다.
- 사용자 확인 사항: 엔진 비도그푸딩(SAGE CLI/hook/audit를 자기 승인 권위로 쓰지 않음), 구현은 SAGE 외부 PDCA로 수행.
- 커밋·push·PR·merge·release·사용자 설치본 갱신은 이번 승인 범위가 아니다.

## 5. Done Criteria
각 항목의 체크는 Phase06에 기록한 근거와 한정 검증 범위를 따른다. 단위 회귀만으로 실제 native 수용이나 전체 라이프사이클 수용을 주장하지 않는다.

- [x] AC01 enabled=true 정상 04→05에서 사용자 continue 없이 sage-review가 시작된다. 검증: 설치 후보 CORE 계약 검사 + 실제 호스트 bounded probe.
- [x] AC02 00~06 완료 경계 snapshot과 결정 즉시 기록이 유지되고, 05 rework round 종료·bound 문서 수정 직후 다음 작업 전에 마지막 실제 완료 경계 snapshot이 갱신된다. 검증: snapshot/restore 기존 회귀 + 신규 회귀 + 설치 후보 검사.
- [x] AC03 00~02 진행 중 압축 뒤 team으로 잘못 진입하지 않는다. 단독 sage-plan은 기존 구현 진행 사용자 확인을 유지하고, 승인된 sage-cycle은 추가 입력 없이 team으로 넘어간다. 검증: planning 상태 fixture + 실제 호스트 probe.
- [x] AC04 03~05 진행 중 압축 뒤 현재 evidence로 재개하며 중복 단계·중복 review run·중복 worker dispatch가 없고, ASK는 계속 사용자 결정을 기다린다. 비-SAGE 작업은 기존 cycle 파일만으로 탈취하지 않는다. 검증: 열린 run/다른 cycle/ASK/비-SAGE 회귀 + bounded probe.
- [x] AC05 06의 closing anchor가 모두 충족되면 재실행하지 않고 완료 상태만 보고하며, 부분 완료면 미완료 closing 작업만 잇는다. 검증: 완료·부분완료 fixture.
- [x] AC06 모호 cycle·손상·stale snapshot·gate 실패를 승인하지 않으며, snapshot이 존재하면 부재 경로로 우회하거나 삭제·재생성하지 않는다. 검증: 기존 negative 회귀 유지 + 신규.
- [x] AC07 KO/EN 출력, 양 호스트 단일 JSON, 2048바이트 한도, 엔진 독립성, 입력 검증(제어문자·경로 탈출·비정상 run_id 거부, 합법 한글·공백 stem 유지), compact 병합 실패 fallback과 baseline rc 보존이 유지된다. 검증: compact_reentry/overlay 회귀.
- [x] AC08 사용자 전역 skill·settings·threshold가 변경되지 않는다. 검증: 실행 전후 파일 경계·hash 비교.
- [x] AC09 소스 중립 spec, CORE render, 신규 wheel 설치본이 일치한다. 검증: 독립 wheel consumer 검사.
- [x] AC10 macOS에서 Claude와 Codex 각각 격리 consumer의 실제 자동 압축 후 무인 재개가 관측된다. 실제 native 이벤트·모델·session·명령·출력을 보존한다. mock source=compact 주입이나 강제 수동 compact만으로 PASS 불가하며, 미관측 시 NOT_TESTED 또는 FAIL로 기록하고 전체 기능 수용 완료를 주장하지 않는다. 한 번의 관측을 모든 phase·Fast·Windows 수용으로 확대하지 않는다.

## 6. Done Criteria Revision Log
| Rev | 날짜 | 변경 | 근거 |
|---|---|---|---|
| 1 | 2026-11-27 | AC01~AC10 최초 정의 | 설계 정본 revision 4 (Codex 자체 리뷰 1회, 독립 Claude R1·R2 처분 반영) |

## 검증 해석 (2026-11-28)
- 각 체크는 06의 수용 근거와 명시한 한정 fixture/계약/회귀 범위를 뜻한다. 전체phase native 보장을 뜻하지 않는다.
- 전체 실제기능00~06 E2E, 모든 rework/closing state, Fast/Windows/PowerShell 수용은 미검증이다.

## 출하 승인·검증 범위 보충 (2026-11-28)
- 위 운영 경계의 커밋/PR/merge/release 비승인은 최초 계획 시점의 기록이다. 이후 사용자가 문서·위키 정리→커밋/PR→CI 확인→머지/릴리스를 명시 승인하여 1.3.10 출하를 진행한다. 사용자 설치본 갱신은 여전히 포함하지 않는다.
- AC05 체크는 closing 계약과 정적 안내/기존 gate 회귀의 범위다. 완료·부분06에서 미완료 작업만 선택하는 실제 모델 행동과 전체 closing 전상태는 NOT_TESTED로 유지한다.
- 최초 비범위였던 Windows는 후속 지시로 실제 자동압축 후 기획 복구와 QA→독립 toy 리뷰 APPROVED를 한정 확인했다. 전체 Windows/PowerShell 수용으로 확대하지 않는다.
- 출하 재리뷰에서 손상 선언/감사 실패 뒤 '없음' 안내가 함께 나오는 진단 모순2건을 보완했다. 보완 전 새 assertion3건 실패→보완 후 compact28건 PASS. 공개 범위는 docs/plan_docs/06/compact-continuity.md 참조.

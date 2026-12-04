#!/usr/bin/env bash
# SAGE hook 전체 회귀 테스트 — Python write guard + reverse_extract hook.
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$HERE/../../../.." && pwd)"
export PYTHONPATH="$PROJECT_ROOT${PYTHONPATH:+:$PYTHONPATH}"

# override 권한 캐시는 저장소 밖 상태 디렉터리에 산다. 파일별 setUpModule 격리에만 기대면
# 그걸 모르는 새 테스트가 개발자의 실제 ~/.local/state 를 오염시킨다(10-e 구현 중 실제로 발생).
# 스위트 전체를 임시 디렉터리로 묶어 신규 테스트도 자동으로 격리되게 한다(codex 1R §5).
SAGE_STATE_HOME="$(mktemp -d)"
export SAGE_STATE_HOME
trap 'rm -rf "$SAGE_STATE_HOME"' EXIT
rc=0

echo "### 0. verification runner execution evidence"
python3 "$HERE/test_verify_changes.py" || rc=1

echo "### 1. generated-artifact write guard"
python3 "$HERE/test_generated_artifact_write_guard.py" || rc=1

echo ""
echo "### 1b. bilingual documentation structure"
python3 "$HERE/test_documentation.py" || rc=1

echo ""
echo "### 2. capture-declared-risk reverse_extract 폐루프"
python3 "$HERE/test_capture_declared_risk.py" || rc=1

echo ""
echo "### 3. post-tool-logger reverse_extract 폐루프 (structural + profile_bound)"
python3 "$HERE/test_post_tool_logger.py" || rc=1

echo ""
echo "### 4. pre-phase4-checklist-gate reverse_extract 폐루프 (IO-bound gate, 2단계 pure core)"
python3 "$HERE/test_pre_phase4_checklist_gate.py" || rc=1

echo ""
echo "### 5. pre-implementation-gate reverse_extract 폐루프 (부분추출 + unresolved 전략슬롯)"
python3 "$HERE/test_pre_implementation_gate.py" || rc=1

echo ""
echo "### 5a. deterministic Cycle-Stem binding"
python3 "$HERE/test_cycle_binding.py" || rc=1

echo ""
echo "### 5a2. cycle stem 선언 통로 (EH-7 장수 브랜치 오안내 + 선언 감사)"
python3 "$HERE/test_cycle_stem_declaration.py" || rc=1

echo ""
echo "### 5a2b. 세션 위험도 선언 범위 (#23 — 확인된 밖·마무리 요약·Fast 종료 run·선언 ≥ 미선언)"
python3 "$HERE/test_declared_risk_scope.py" || rc=1

echo ""
echo "### 5a2c. 코드 블록 닫힘·확인 안 된 밖 경로 경고·선언 등급 순서 검증"
python3 "$HERE/test_gate_followups.py" || rc=1

echo ""
echo "### 5a3. 사이클 선언 통로 (.sage/cycle.json — root 해석 + 우선순위 + 가드 + 배선)"
python3 "$HERE/test_cycle_state.py" || rc=1

echo ""
echo "### 5a4. 사이클 선언 사용성 (set/create + 생명주기 배선 + 문서)"
python3 "$HERE/test_cycle_usability.py" || rc=1
echo ""
echo "### 5a5. Fast Cycle 통합 계약 (profile/audit/CLI/gate/skills)"
python3 "$HERE/test_fast_cycle.py" || rc=1

echo ""
echo "### 5b. exact cycle/domain L3 review strategy"
python3 "$HERE/test_cycle_domain_review.py" || rc=1

echo ""
echo "### 6. stop-compliance-report reverse_extract 폐루프 (부분추출 + policy_delta 보존)"
python3 "$HERE/test_stop_compliance_report.py" || rc=1

echo ""
echo "### 7. reverse_extract_agent (agent typed claim 자동도출)"
python3 "$HERE/test_reverse_extract_agent.py" || rc=1

echo ""
echo "### 8. conformance_lint (agent/skill 렌더 부합 결정론 검사)"
python3 "$HERE/test_conformance.py" || rc=1

echo ""
echo "### 9. auto_approve_decision (sage asset-check 승인 UX — auto_approve_safe_default)"
python3 "$HERE/test_asset_check.py" || rc=1

echo ""
echo "### 10. sage change 라우터 (자연어 의도 → generate/absorb)"
python3 "$HERE/test_change_router.py" || rc=1

echo ""
echo "### 11. reviewer_resolution (cross-model peer CLI 직접 탐지)"
python3 "$HERE/test_reviewer_resolution.py" || rc=1

echo ""
echo "### 11b. sage review / cross-check (Phase 05 same-runtime / cross-model 직접 호출)"
python3 "$HERE/test_phase05_review.py" || rc=1

echo ""
echo "### 11c. Phase 05 peer 프로세스 (비용 통제·부분 결과·사용량·감사·폴백)"
python3 "$HERE/test_peer_process.py" || rc=1

echo ""
echo "### 11d. optional plan-context review"
python3 "$HERE/test_plan_review.py" || rc=1

echo ""
echo "### 12. validate 안전성 (오염 manifest test 경로 차단)"
python3 "$HERE/test_validate_safety.py" || rc=1

echo ""
echo "### 13. extract_agent 드라이버 (재현 가능 진입점, 독립)"
python3 "$HERE/test_extract_driver.py" || rc=1

echo ""
echo "### 14. manifest_util (manifest 공용 헬퍼)"
python3 "$HERE/test_manifest_util.py" || rc=1

echo ""
echo "### 16. sage absorb (직접수정→spec patch 제안)"
python3 "$HERE/test_absorb.py" || rc=1

echo ""
echo "### 15. sage install (부트스트랩)"
python3 "$HERE/test_install.py" || rc=1

echo ""
echo "### 18. sage generate (hook 등록 산출물 + manifest 스탬프)"
python3 "$HERE/test_generate.py" || rc=1

echo ""
echo "### 18b. sage-hook 콘솔 엔트리포인트 (bash 비의존 hook 실행 — root/core-dir 해석)"
python3 "$HERE/test_hook_entry.py" || rc=1

echo ""
echo "### 17. reverse_extract_skill (skill typed claim 자동도출)"
python3 "$HERE/test_reverse_extract_skill.py" || rc=1

echo ""
echo "### 19. _resources (번들 리소스 경로 해석 — 패키징/재배치)"
python3 "$HERE/test_resources.py" || rc=1

echo ""
echo "### 20. sage doctor (profile 로드 실패 원인 구분)"
python3 "$HERE/test_doctor.py" || rc=1

echo ""
echo "### 21. 런타임 스모크 (어댑터 subprocess × 합성 인스턴스 — PDCA 강제 생존/예외 표면화, Pattern A 가드)"
python3 "$HERE/test_runtime_smoke.py" || rc=1

echo ""
echo "### 22. golden-instance e2e (install→generate→validate→설치 shim 구동 전체 파이프라인 폐루프)"
python3 "$HERE/test_golden_instance_e2e.py" || rc=1

echo ""
echo "### 23. asset_paths 단일 로케이터 (generate/validate/absorb 경로 수렴 — P2-6, 옛 조립식 동치)"
python3 "$HERE/test_asset_paths.py" || rc=1

echo ""
echo "### 24. hook_runtime / io_* 단위 (R1 어댑터 런타임 추출 — 입력추출/snapshot/전략F8b/렌더채널)"
python3 "$HERE/test_hook_runtime.py" || rc=1

echo ""
echo "### 25. contract_version_of (R3 계약버전 강제 — core.CONTRACT_VERSION 정규식 읽기, import 부작용 0)"
python3 "$HERE/test_contract_version.py" || rc=1

echo ""
echo "### 25b. project hook lifecycle (10-i 통합 등록·양 host dispatch·원자성)"
python3 "$HERE/test_project_hook_lifecycle.py" || rc=1

echo ""
echo "### 25c. project hook spec 계약 (판정 code · binding 위반 분리)"
python3 "$HERE/test_project_hook_contract.py" || rc=1

echo ""
echo "### 26. profile_validate (R2 profile 스키마+의미검증 — 오타키 FAIL/전략부재 FAIL/미정의phase FAIL, P0-2)"
python3 "$HERE/test_profile_validate.py" || rc=1

echo ""
echo "### 26b. shared/local profile layering (정책 완화 차단 + capability projection)"
python3 "$HERE/test_profile_layers.py" || rc=1

echo ""
echo "### 26c. project SAGE version contract (required/install/generate/runtime axes)"
python3 "$HERE/test_version_contract.py" || rc=1

echo ""
echo "### 27. validate conformance 배선 (P1-4 agent/skill 폐루프 — render 누락 required claim/금지위반 → validate FAIL)"
python3 "$HERE/test_validate_conformance.py" || rc=1

echo ""
echo "### 28. override_audit (P1-5 게이트 BLOCK 합법 우회 — TTL 만료 자동회수/게이트스코프/append-only 감사)"
python3 "$HERE/test_override_audit.py" || rc=1

echo ""
echo "### 29. claims_codec (P2-7 YAML 단일화 — claims_to_yaml↔load_claims_yaml round-trip, pyyaml 무관 동일)"
python3 "$HERE/test_claims_codec.py" || rc=1

echo ""
echo "### 30. gen_roster (EH-1 동적 컴포넌트 파생 — profile.components→implementer-<comp> spec, 폴백/create-only/dry-run)"
python3 "$HERE/test_gen_roster.py" || rc=1

echo ""
echo "### 31. gen_mcp (MCP 4번째 kind — spec md→.mcp.json+config.toml managed-block, 시크릿 거부/staleness/소유권/단일-target)"
python3 "$HERE/test_gen_mcp.py" || rc=1

echo ""
echo "### 32. mcp shadow pilot (ChatForYou 실 codegraph+obsidian fixture e2e — 라이브 무변경)"
python3 "$HERE/test_mcp_shadow_pilot.py" || rc=1

echo ""
echo "### 33. kind invariants (N-R2 메타 박제 — mcps 경로 손조립 0/계약버전 스탬프·STALE/스키마 닫힘)"
python3 "$HERE/test_kind_invariants.py" || rc=1

echo ""
echo "### 34. loop_audit (Loop A strict run별 hash-chain — locked append, 손상 fail-closed)"
python3 "$HERE/test_loop_audit.py" || rc=1

echo ""
echo "### review termination and explicit user stop (#50)"
python3 "$HERE/test_review_abort.py" || rc=1

echo "### 35. review-loop CLI (Loop A 감사 SAGE-owned 진입점 — 어휘/짝 강제, 음수거부, cfg 스냅샷, 무결성)"
python3 "$HERE/test_review_loop_cli.py" || rc=1

echo ""
echo "### 36. retro (Loop C process-absorb — 증거수집+distiller 제시, 자동반영 없음, 루트탐색/필터/무결성)"
python3 "$HERE/test_retro.py" || rc=1

echo ""
echo "### 37. vault (S5 Obsidian 옵션 — show --vault 대시보드 / retro --vault human-gate, vault_path 마스터게이트)"
python3 "$HERE/test_vault.py" || rc=1

echo ""
echo "### 38. messages SSOT (io_claude/io_codex 공유 게이트/컴플라이언스 문구 통일 — 5-3)"
python3 "$HERE/test_messages.py" || rc=1

echo ""
echo "### 39. bootstrap gate (profile 미부트스트랩 시 generate BLOCK / validate WARN — 강제 진입점)"
python3 "$HERE/test_bootstrap_gate.py" || rc=1

echo ""
echo "### 40. knowledge (Obsidian scan/write-back — vault 게이트, 노트 조립, 인덱스/로그 멱등)"
python3 "$HERE/test_knowledge.py" || rc=1

echo ""
echo "### 41. overlay lint (project overlay 구조/금지 검사)"
python3 "$HERE/test_overlay_lint.py" || rc=1

echo ""
echo "### 41a. overlay classify/materialize/sync (합성 자격 (a)/(b)/(c) + FB23 재분류 + backing 적대적 우회 증명)"
python3 "$HERE/test_overlay_classify.py" || rc=1
python3 "$HERE/test_overlay_reclassification_backing.py" || rc=1
python3 "$HERE/test_overlay_common.py" || rc=1
python3 "$HERE/test_overlay_materialize.py" || rc=1
python3 "$HERE/test_sync_overlays.py" || rc=1

echo ""
echo "### 41b. routing block (FB25 profile 유래 라우팅 블록 — trigger 미렌더/앵커 불변/drift/shared-only)"
python3 "$HERE/test_routing_block.py" || rc=1

echo ""
echo "### 42. retro_audit (Loop C --check 성공 증거 append-only 감사 — ok/missing/skipped 상태전이)"
python3 "$HERE/test_retro_audit.py" || rc=1

echo ""
echo "### 43. retro_gate (retro 게이트 enforce 판정 BLOCK/WARN — report_gate_enforce 정책)"
python3 "$HERE/test_retro_gate.py" || rc=1

echo ""
echo "### 43a. writeback_depth_gate (L2/L3 심층 노트 self-review 자기선언 게이트 — depth_review_gate 정책)"
python3 "$HERE/test_writeback_depth_gate.py" || rc=1

echo ""
echo "### 44. acceptance waiver (risk policy + exact L3 grant/use/revoke audit)"
python3 "$HERE/test_acceptance_waiver.py" || rc=1

echo ""
echo "### 45. install transaction (preflight-first + rollback + lock/CAS)"
python3 "$HERE/test_install_transaction.py" || rc=1

echo ""
echo "### 46. protected CI authority (base/head max-risk + exact evidence + attestation)"
python3 "$HERE/test_ci_authority.py" || rc=1

echo ""
echo "### 46a. Phase 00 Done Criteria (3-state parser + revision + local/server approval binding)"
python3 "$HERE/test_done_criteria.py" || rc=1

echo ""
echo "### 47. manual double-host (desired/actual/active host + opposite reviewer)"
python3 "$HERE/test_runtime_hosts.py" || rc=1

echo ""
echo "### 47b. 실행 host 판별 + active_host auto (cross-check 리뷰어 자기선택 차단)"
python3 "$HERE/test_host_detection.py" || rc=1

echo ""
echo "### 48. host model catalog/routing (provenance + component/reviewer selection)"
python3 "$HERE/test_model_catalog.py" || rc=1
python3 "$HERE/test_model_routing.py" || rc=1

echo ""
echo "### 49. context snapshot/restore (phase binding + compaction consumer + manual host handoff)"
python3 "$HERE/test_context.py" || rc=1

echo ""
echo "### 50. sage-feedback markers (language-agnostic token scan + git-tracked scope + profile gate)"
python3 "$HERE/test_feedback.py" || rc=1

echo ""
echo "### 51. skill interview coverage (EH-18 — sage-init/sage-profile-modify/bootstrap-authoring drift guard)"
python3 "$HERE/test_skill_interview_coverage.py" || rc=1

echo ""
echo "### 52. adapter stdin contract (EH-14 — adapter 실행 테스트가 stdin 을 닫는지 정적 검사)"
python3 "$HERE/test_adapter_stdin_contract.py" || rc=1

echo ""
echo "### 53. runner inventory (디스크의 모든 test 파일이 실행망에 있거나 사유와 함께 제외됐는지)"
python3 "$HERE/test_runner_inventory.py" || rc=1

echo ""
echo "### 54. build identity (source hash 안정성 + install stamp + content drift 진단)"
python3 "$HERE/test_build_identity.py" || rc=1

echo ""
echo "### 55. profile compile (domain 물질화 + trigger 계약 + 무효 profile 불변성)"
python3 "$HERE/test_profile_compile.py" || rc=1

echo ""
echo "### 56. resource hygiene (핸들을 놓지 않는 open 정적 검사 — ResourceWarning 재발 차단)"
python3 "$HERE/test_resource_hygiene.py" || rc=1

echo ""
echo "### 57. language policy asset (정본·설치본·영수증·논리경로 4축 고정)"
python3 "$HERE/test_language_policy_asset.py" || rc=1

echo ""
echo "### 58. language context (우선순위·공유산출물 격리·채널/exit·catalog 정합)"
python3 "$HERE/test_language_context.py" || rc=1

echo ""
echo "### 59. localization inventory (사용자 표시 literal 목록이 코드와 어긋나지 않는지)"
python3 "$HERE/test_localization_inventory.py" || rc=1

echo ""
echo "### 60. hook locale (엔진 비의존 독립 실행 + 두 도메인 분리·정합)"
python3 "$HERE/test_hook_locale.py" || rc=1

echo ""
echo "### 61. cycle document language (Phase 00 정본 · state 미러 · legacy 해석)"
python3 "$HERE/test_document_language.py" || rc=1

echo ""
echo "### 62. 소비 프로젝트 locale e2e (설치본 host 2 × locale 2 동일 판정)"
python3 "$HERE/test_locale_consumer_e2e.py" || rc=1

echo ""
echo "### 63. sage upgrade (읽기 전용 진단 · 트랜잭션 적용 · 멱등 · 소유 경계)"
python3 "$HERE/test_upgrade.py" || rc=1

echo ""
echo "### 64. 릴리스 증거 게이트 (플랫폼 smoke 계약 · publish preflight 차단)"
python3 "$HERE/test_release_readiness.py" || rc=1

echo ""
echo "### 65. 언어 중립 판정 계약 (hook 경로 code/key · 도메인별 렌더)"
python3 "$HERE/test_diagnostics_contract.py" || rc=1

echo ""
echo "### 66. 소비 프로젝트 scope e2e (Codex global/project-local/dual 실제 doctor 판독)"
python3 "$HERE/test_clean_consumer_scope_matrix.py" || rc=1

echo ""
echo "### 67. 소비 프로젝트 문서 본문 언어 e2e (실제 설치 shim, AC20·24·25 Claude-host 축)"
python3 "$HERE/test_document_prose_consumer_e2e.py" || rc=1

echo ""
echo "### 68. Phase 00 Risk 선언 파서 단일 정본 (헤더 한정 · 오류 종류 · 저장소 corpus)"
python3 "$HERE/test_risk_declaration.py" || rc=1

echo ""
echo "### 69. Fast CLI profile 검증 root 정합 (validate/Fast 판정 일치)"
python3 "$HERE/test_fast_cycle_root.py" || rc=1

echo ""
echo "### 70. Standard→Fast 명시 전환 (opt-in · preflight · 문서 무변환 · opener 정규화)"
python3 "$HERE/test_fast_convert.py" || rc=1

echo ""
echo "### 71. 사용자 승인 리뷰 조기 완료 (severity 영수증 · 거부 목록 · 보증 저하 결속)"
python3 "$HERE/test_review_early_close.py" || rc=1

echo ""
echo "### 72. project hook runtime API 호환성 결정표 (순수 판정)"
python3 "$HERE/test_runtime_api.py" || rc=1

echo ""
echo "### 73. 진단 severity·복구 계약 (code 소유 · 금지 명령 · 결정적 정렬)"
python3 "$HERE/test_recovery_contract.py" || rc=1

echo ""
echo "### 74. runtime API preflight 가 core import 앞에 선다 (양 host 실제 entrypoint)"
python3 "$HERE/test_runtime_api_preflight.py" || rc=1

echo ""
echo "### 75. sage status / sage explain (읽기 전용 · gate parity · 허용 미보증 · locale 독립)"
python3 "$HERE/test_status_explain.py" || rc=1

echo ""
echo "### 76. 운영성 재작업 (판정 전 core import · gate readiness · cycle mode · 모든 BLOCK 의 Next · oracle 이빨)"
python3 "$HERE/test_operability_rework.py" || rc=1

echo ""
echo "### 77. sage audit show (읽기 전용 · lock 비접촉 · 보증 미과장 · 경로 비노출 · locale 독립)"
python3 "$HERE/test_audit_show.py" || rc=1

echo ""
echo "### 78. no-vault Golden E2E (격리 HOME·상태홈 · 정상 OFF ↔ 설정 오류 분리 · sentinel 불변)"
python3 "$HERE/test_no_vault_golden_e2e.py" || rc=1

echo ""
echo "### 79. sage uninstall (소유권 증명 · 계획 밖 거부 · scope 격리 · 통합 rollback)"
python3 "$HERE/test_uninstall.py" || rc=1

echo ""
echo "### 80. hook standalone 계약 (엔진 패키지 없이 선다 · AST 금지 · 경로 추정 폴백 0)"
python3 "$HERE/test_hook_standalone_contract.py" || rc=1

echo ""
echo "### 81. 레이아웃 판정·쓰기 경계 (sentinel 기준 · 공존 fail-closed · 제자리 갱신)"
python3 "$HERE/test_layout_contract.py" || rc=1

echo ""
echo "### 82. 레이아웃 이행 (재생성·검증 후 증명된 것만 제거 · 사용자 코드 차단 · 전환 소유권)"
python3 "$HERE/test_layout_migration.py" || rc=1

echo ""
echo "### 83. Phase 05 리뷰 규칙 1단계 (사이드카·사이클 상한 ASK·decide·CYCLE_CAP·상한 잔여 승인·장부)"
python3 "$HERE/test_review_cycle_rules.py" || rc=1

echo ""
echo "### 84. 압축 직후 SessionStart 재진입 문맥 (compact 에서만 · 양 host wire · 모호 사이클 미선택 · 엔진 비의존)"
python3 "$HERE/test_compact_reentry.py" || rc=1

echo ""
echo "### 85. Phase 05 리뷰 규칙 2단계 (차단 기준 수렴·크리티컬 P2 결정·잔여 승인 보증 저하·변경 전 결함·Fast 최소 라운드)"
python3 "$HERE/test_review_blocking_convergence.py" || rc=1

echo ""
echo "### 85a. Critical P2 final review policy 2 (inventory, confirmation, final snapshot)"
python3 "$HERE/test_critical_p2_final_review.py" || rc=1

echo ""
echo "### 86. personal overlay consumer behavior"
python3 "$HERE/test_overlay_local.py" || rc=1
python3 "$HERE/test_overlay_delivery.py" || rc=1
python3 "$HERE/test_overlay_runtime_delivery.py" || rc=1
python3 "$HERE/test_overlay_recovery.py" || rc=1

echo ""
if [[ "$rc" == "0" ]]; then echo "✅ ALL HOOK TESTS PASS"; else echo "❌ FAILURES"; fi
exit "$rc"

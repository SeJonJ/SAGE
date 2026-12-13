"""CLI for explicit, exact-scope L3 acceptance waivers."""
import glob
import ntpath
import os
import sys
from pathlib import Path

from sage import _resources, asset_paths
from sage.diagnostics import Diagnostic
from sage.i18n import language_of, render_issue, tr


def _runtime_modules_or_report(args):
    """런타임 모듈을 싣고, 실을 수 없으면 진단 한 줄을 남기고 None 을 돌려준다.

    import 실패를 그대로 올리면 사용자는 traceback 만 보고 원인을 환경 문제로 읽는다. 대장을 못
    쓰는 상태라는 것과 게이트 쪽은 계속 막힌다는 것을 말하고, 원문 예외는 검색할 수 있게 붙인다.
    """
    try:
        return _load_runtime_modules()
    except ImportError as exc:
        diagnostic = Diagnostic("acceptance_waiver.runtime_unavailable",
                                evidence=f"{type(exc).__name__}: {exc}")
        print("[sage acceptance-waiver] " + render_issue(language_of(args), diagnostic),
              file=sys.stderr)
        return None


def _load_runtime_modules():
    hooks = os.path.join(_resources.sage_root(), "scripts", "sage_harness", "hooks")
    runtime = os.path.join(hooks, "runtime")
    for path in (runtime, hooks):
        if path not in sys.path:
            sys.path.insert(0, path)
    import acceptance_waiver as aw
    import cycle_binding
    import pre_implementation_gate_core as gate_core
    return aw, cycle_binding, gate_core


def register(sub, context):
    p = sub.add_parser("acceptance-waiver", help=tr(context, "cli.acceptance_waiver.acceptance_waiver"))
    actions = p.add_subparsers(dest="action", metavar="<action>")
    actions.required = True

    grant = actions.add_parser("grant", help=tr(context, "cli.acceptance_waiver.grant"))
    grant.add_argument("--cycle-stem", required=True,
                       help=tr(context, "cli.acceptance_waiver.cycle_stem"))
    grant.add_argument("--acceptance-id", required=True)
    grant.add_argument("--reason", required=True)
    grant.add_argument("--scope", required=True)
    grant.add_argument("--remaining-evidence", required=True)
    grant.add_argument("--confirm-user", required=True,
                       help=tr(context, "cli.acceptance_waiver.confirm_user"))
    grant.add_argument("--ttl", default="24h", help=tr(context, "cli.acceptance_waiver.ttl"))
    grant.add_argument("--root", default=None)
    grant.set_defaults(func=_run_grant)

    listing = actions.add_parser("list", help=tr(context, "cli.acceptance_waiver.list"))
    listing.add_argument("--root", default=None)
    listing.set_defaults(func=_run_list)

    revoke = actions.add_parser("revoke", help=tr(context, "cli.acceptance_waiver.revoke"))
    revoke.add_argument("--waiver-id", required=True)
    revoke.add_argument("--reason", required=True)
    revoke.add_argument("--confirm-user", required=True)
    revoke.add_argument("--root", default=None)
    revoke.set_defaults(func=_run_revoke)


def _root(args):
    return os.path.abspath(args.root or os.getcwd())


def _load_profile(root):
    path = os.path.join(root, "sage", "project-profile.yaml")
    try:
        import yaml
        with open(path, encoding="utf-8") as fh:
            profile = yaml.safe_load(fh)
    except Exception as exc:
        raise ValueError(f"project profile load failed: {type(exc).__name__}: {exc}")
    if not isinstance(profile, dict):
        raise ValueError("project profile must be a mapping")
    acceptance = ((profile.get("verification") or {}).get("acceptance") or {})
    if not isinstance(acceptance, dict) or ((acceptance.get("waiver") or {}).get("enabled") is not True):
        raise ValueError("verification.acceptance.waiver.enabled=true is required")
    return profile


def _phase_docs(root, profile, phase_id, stem, cycle_binding):
    pdca = profile.get("pdca") or {}
    phase = next((p for p in (pdca.get("phases") or [])
                  if isinstance(p, dict) and str(p.get("id") or "") == phase_id), None)
    if phase is None:
        return []
    pattern = (phase or {}).get("glob") or ""
    if (not isinstance(pattern, str) or not pattern or os.path.isabs(pattern)
            or ntpath.isabs(pattern) or ntpath.splitdrive(pattern)[0]
            or ".." in pattern.replace("\\", "/").split("/")):
        raise ValueError(f"safe Phase {phase_id} glob is required in pdca.phases")
    docs = []
    for path in glob.iglob(os.path.join(root, pattern), recursive=True):
        if cycle_binding.path_stem(path) != stem:
            continue
        relative = os.path.relpath(path, root).replace(os.sep, "/")
        if asset_paths.escapes_root(root, path):
            raise ValueError(f"Phase {phase_id} document escapes project root: {relative}")
        if not os.path.isfile(path):
            continue
        errors = "surrogateescape" if phase_id == "00" else "ignore"
        content = Path(path).read_text(encoding="utf-8", errors=errors)
        docs.append({"path": relative, "content": content})
    return docs


def _assert_required_acceptance(root, profile, cycle_stem, acceptance_id):
    from sage.fast_cycle_contract import virtual_phase_docs

    _, cycle_binding, gate_core = _load_runtime_modules()
    docs = _phase_docs(root, profile, "01", cycle_stem, cycle_binding)
    base_plans = _phase_docs(root, profile, "00", cycle_stem, cycle_binding)
    # Select by filename before parsing to surface a mismatched Cycle-Stem declaration.
    virtual, issues = virtual_phase_docs(base_plans)
    if issues:
        raise ValueError(f"Fast composite Phase 00 unreadable: {issues[0]}")
    fast_docs = virtual.get("01", [])
    if fast_docs:
        original, error = cycle_binding.select_document(base_plans, cycle_stem)
        if error:
            raise ValueError(f"Fast composite Phase 00 unreadable: {error}")
        try:
            original["content"].encode("utf-8")
        except UnicodeError as exc:
            raise ValueError(f"Fast composite Phase 00 unreadable: invalid UTF-8 in {original['path']}") from exc
    docs.extend(fast_docs)
    selected, error = cycle_binding.select_document(docs, cycle_stem)
    if error:
        raise ValueError(f"Phase 01 exact cycle selection failed: {error}")
    matrix = gate_core._acceptance_matrix(selected.get("content") or "")
    if matrix["invalid"] or matrix["duplicates"]:
        raise ValueError("Phase 01 acceptance matrix is malformed or duplicated")
    if acceptance_id not in matrix["required"]:
        raise ValueError(f"{acceptance_id!r} is not an exact required acceptance ID for cycle {cycle_stem!r}")


def _require_compatible_hook(root):
    """Check the managed readers before appending a stem older readers reject."""
    trusted = Path(_resources.hooks_src_dir())
    assets = ("runtime/acceptance_waiver.py", "cycle_binding.py")
    candidates = (asset_paths.legacy_hooks_dir(root), asset_paths.hooks_dir(root))
    manifest = os.path.join(root, "docs", "sage_harness", ".manifest.json")
    active = [path for path in candidates if asset_paths.layout_is_active(path, root)]
    if not active and (os.path.lexists(manifest) or any(
            os.path.lexists(os.path.join(path, asset_paths.SENTINEL_REL)) for path in candidates)):
        raise ValueError("installed waiver runtime is incomplete; "
                         "run sage upgrade --check and then sage upgrade --apply")
    for core in active:
        for relative in assets:
            installed = Path(core, relative)
            if (asset_paths.escapes_root(root, str(installed)) or not installed.is_file()
                    or installed.read_bytes().replace(b"\r\n", b"\n")
                    != (trusted / relative).read_bytes().replace(b"\r\n", b"\n")):
                raise ValueError("installed waiver runtime does not match the package; "
                                 "run sage upgrade --check and then sage upgrade --apply")


def _run_grant(args):
    root = _root(args)
    modules = _runtime_modules_or_report(args)
    if modules is None:
        return 2
    aw, _, _ = modules
    ttl = aw.parse_ttl(args.ttl)
    if ttl is None or ttl > aw.MAX_TTL_SECONDS:
        print("[sage acceptance-waiver] --ttl must be positive and at most 24h", file=sys.stderr)
        return 2
    try:
        profile = _load_profile(root)
        stem = aw.normalize_cycle_stem(args.cycle_stem)
        _assert_required_acceptance(root, profile, stem, args.acceptance_id)
        if not aw.legacy_reader_accepts_stem(stem):
            _require_compatible_hook(root)
        record = aw.grant(root, stem, args.acceptance_id, args.reason, args.scope,
                          args.remaining_evidence, args.confirm_user, ttl_seconds=ttl)
    except (ValueError, OSError) as exc:
        print(f"[sage acceptance-waiver] grant rejected: {exc}", file=sys.stderr)
        return 2
    print(record["waiver_id"])
    print(f"cycle={record['cycle_stem']} acceptance={record['acceptance_id']} expires={record['expires_at']}")
    print(f"audit={aw.audit_path(root)} attestation={record['attestation']}")
    return 0


def _run_list(args):
    root = _root(args)
    modules = _runtime_modules_or_report(args)
    if modules is None:
        return 2
    aw, _, _ = modules
    summary = aw.audit_summary(root)
    if not summary["valid"]:
        print("[sage acceptance-waiver] invalid audit: " + "; ".join(summary["issues"]), file=sys.stderr)
        return 2
    print(f"audit={aw.audit_path(root)} active={len(summary['active'])}")
    for grant in summary["active"]:
        print(f"{grant['waiver_id']} cycle={grant['cycle_stem']} acceptance={grant['acceptance_id']} "
              f"expires={grant['expires_at']} confirmed_by={grant['confirmed_by']}")
    return 0


def _run_revoke(args):
    root = _root(args)
    modules = _runtime_modules_or_report(args)
    if modules is None:
        return 2
    aw, _, _ = modules
    try:
        record = aw.revoke(root, args.waiver_id, args.reason, args.confirm_user)
    except (ValueError, OSError) as exc:
        print(f"[sage acceptance-waiver] revoke rejected: {exc}", file=sys.stderr)
        return 2
    if record is None:
        print(f"[sage acceptance-waiver] active waiver not found: {args.waiver_id}", file=sys.stderr)
        return 2
    print(f"revoked {args.waiver_id}")
    return 0

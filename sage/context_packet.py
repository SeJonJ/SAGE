"""Integrity-bound PDCA context packets for explicit cross-session resume."""
from __future__ import annotations

import copy
from datetime import datetime, timezone
import glob
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import stat
import tempfile
from typing import Any, NamedTuple

import yaml

from sage import _resources
from sage.asset_paths import points_elsewhere
from sage.runtime_hosts import active_host, configured_hosts, profile_issues as runtime_profile_issues
from sage.diagnostics import Diagnostic


# v2: cycle 에 document_language 를 실는다. 복원된 세션이 이어서 쓸 언어를 packet 이 나르지
# 않으면 host 가 자기 기본값으로 쓰고, 사이클 절반이 다른 언어가 된다 — 그 시점에 사이클 문서
# 언어 게이트가 사용자가 하지 않은 선택 때문에 차단한다.
SCHEMA_VERSION = 2
DOCUMENT_LANGUAGES = ("ko", "en")
DEFAULT_MAX_SNAPSHOT_BYTES = 1024 * 1024
MIN_MAX_SNAPSHOT_BYTES = 1024
MAX_MAX_SNAPSHOT_BYTES = 8 * 1024 * 1024
PRESERVE_SOURCES = {
    "architectural_decisions": ("02",),
    "open_bugs": ("04", "05"),
    "file_ownership": ("03",),
    "pending_verifications": ("03", "04", "05"),
}


class ContextError(ValueError):
    """A controlled fail-closed error for snapshot or restore input."""


def profile_issues(profile: dict[str, Any] | None) -> list[tuple[str, str]]:
    """Validate context settings without depending on optional jsonschema."""
    if not isinstance(profile, dict):
        return []
    context = profile.get("context_management")
    if context is None:
        return []
    if not isinstance(context, dict):
        return [("FAIL", Diagnostic("context.not_mapping", section="context_management"))]
    issues = []
    unknown = sorted(set(context) - {"compaction"}, key=str)
    if unknown:
        issues.append(("FAIL", Diagnostic("context.unknown_keys",
                                          section="context_management", keys=unknown)))
    compaction = context.get("compaction")
    if compaction is None:
        return issues
    if not isinstance(compaction, dict):
        return issues + [("FAIL", Diagnostic("context.not_mapping",
                                             section="context_management.compaction"))]
    unknown = sorted(set(compaction) - {"enabled", "preserve", "max_snapshot_bytes"}, key=str)
    if unknown:
        issues.append(("FAIL", Diagnostic("context.unknown_keys",
                                          section="context_management.compaction", keys=unknown)))

    enabled = compaction.get("enabled")
    if not isinstance(enabled, bool):
        issues.append(("FAIL", Diagnostic("context.enabled_not_bool")))

    preserve = compaction.get("preserve")
    if not isinstance(preserve, list):
        issues.append(("FAIL", Diagnostic("context.preserve_not_list")))
    else:
        if enabled is True and not preserve:
            issues.append(("FAIL", Diagnostic("context.preserve_empty")))
        if any(not isinstance(item, str) or item not in PRESERVE_SOURCES for item in preserve):
            issues.append(("FAIL", Diagnostic("context.preserve_unsupported",
                                              allowed=sorted(PRESERVE_SOURCES))))
        if len(preserve) != len(set(item for item in preserve if isinstance(item, str))):
            issues.append(("FAIL", Diagnostic("context.preserve_duplicated")))

    limit = compaction.get("max_snapshot_bytes", DEFAULT_MAX_SNAPSHOT_BYTES)
    if (isinstance(limit, bool) or not isinstance(limit, int)
            or limit < MIN_MAX_SNAPSHOT_BYTES or limit > MAX_MAX_SNAPSHOT_BYTES):
        issues.append(("FAIL", Diagnostic("context.snapshot_bytes_range",
                                          minimum=MIN_MAX_SNAPSHOT_BYTES,
                                          maximum=MAX_MAX_SNAPSHOT_BYTES)))
    return issues


def _config(profile: dict[str, Any]) -> dict[str, Any]:
    issues = profile_issues(profile)
    if issues:
        raise ContextError(issues[0][1])
    compaction = ((profile.get("context_management") or {}).get("compaction") or {})
    if compaction.get("enabled") is not True:
        raise ContextError("context snapshot is disabled: context_management.compaction.enabled=true is required")
    return {
        "preserve": list(compaction["preserve"]),
        "max_snapshot_bytes": compaction.get("max_snapshot_bytes", DEFAULT_MAX_SNAPSHOT_BYTES),
    }


def _profile_contract(profile: dict[str, Any]) -> dict[str, Any]:
    project = profile.get("project")
    if not isinstance(project, dict):
        raise ContextError("project profile project section must be a mapping")
    failures = [message for severity, message in runtime_profile_issues(profile) if severity == "FAIL"]
    if failures:
        raise ContextError(f"project profile runtime contract failed: {failures[0]}")
    return project


def _canonical(value: Any) -> bytes:
    try:
        encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    except (TypeError, ValueError, OverflowError) as exc:
        raise ContextError("context-bound profile and packet values must be JSON-compatible") from exc
    return encoded.encode("utf-8")


def _digest(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def _root_path(root: str | os.PathLike[str]) -> Path:
    path = Path(root).expanduser().absolute()
    if not path.is_dir():
        raise ContextError(f"project root is not a directory: {path}")
    return path.resolve(strict=True)


def _is_link(path: Path) -> bool:
    """symlink 이거나 Windows junction 인가. `is_symlink()` 는 junction 을 놓친다."""
    return path.is_symlink() or points_elsewhere(str(path))


def _assert_confined(root: Path, path: Path, label: str) -> None:
    try:
        relative = path.absolute().relative_to(root)
    except ValueError as exc:
        raise ContextError(f"{label} escapes project root: {path}") from exc
    current = root
    for part in relative.parts:
        current = current / part
        if current.exists() or current.is_symlink():
            if _is_link(current):
                raise ContextError(f"{label} uses a symlink path: {current}")
    if path.exists() and not path.resolve(strict=True).is_relative_to(root):
        raise ContextError(f"{label} resolves outside project root: {path}")


# Windows 는 폴더를 `os.open` 으로 열 수 없고 `dir_fd` 도 없다. 부모 fd 를 따라 내려가는 읽기가
# 첫 줄에서 실패해 Windows 의 context snapshot·restore 가 항상 거부됐다. 그래서 Windows 는 경로로
# 열고 열기 전후의 파일 identity 를 대조한다. 시험이 이 분기를 POSIX 에서도 돌릴 수 있도록 모듈
# 상수로 둔다.
_WINDOWS_OPEN = os.name == "nt"


def _open_by_parent_fd(root: Path, relative: Path, path: Path, label: str,
                       limit: int) -> tuple[int, os.stat_result]:
    """POSIX: 루트부터 부모 fd 에 결속해 한 단계씩 내려간다 — 조상 교체 경쟁을 막는다."""
    directory_fd = None
    try:
        directory_flags = (os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
                           | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0))
        directory_fd = os.open(root, directory_flags)
        for part in relative.parts[:-1]:
            next_fd = os.open(part, directory_flags, dir_fd=directory_fd)
            os.close(directory_fd)
            directory_fd = next_fd

        leaf = relative.parts[-1]
        before = os.stat(leaf, dir_fd=directory_fd, follow_symlinks=False)
        if not stat.S_ISREG(before.st_mode):
            raise ContextError(f"{label} is not a regular file: {path}")
        if before.st_size > limit:
            raise ContextError(f"{label} exceeds byte budget ({before.st_size} > {limit})")
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0)
        return os.open(leaf, flags, dir_fd=directory_fd), before
    finally:
        if directory_fd is not None:
            os.close(directory_fd)


def _open_by_path(root: Path, path: Path, label: str, limit: int) -> tuple[int, os.stat_result]:
    """Windows: 경로로 연다. 열기 전 `lstat` 과 열린 `fstat` 의 identity 대조가 사이 교체를 잡는다.

    남는 틈: 조상 확인과 `lstat` 사이에 조상을 링크로 바꿨다가 읽은 뒤 재확인 전에 되돌리면 밖의
    파일을 읽는다. 같은 사용자 권한이 밀리초 창을 맞춰야 하는 경쟁이라 받아들인다(알려진 한계).
    """
    before = os.lstat(path)
    if _is_link(path) or not stat.S_ISREG(before.st_mode):
        raise ContextError(f"{label} is not a regular file: {path}")
    if before.st_size > limit:
        raise ContextError(f"{label} exceeds byte budget ({before.st_size} > {limit})")
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOINHERIT", 0)
    return os.open(path, flags), before


def _windows_report(stage: str, relative: Path, exc: BaseException) -> str:
    """이슈 보고에 붙일 한 줄. 사용자 이름·프로젝트 이름이 든 절대 경로는 넣지 않는다."""
    errno_value = getattr(exc, "errno", None)
    return (f"[report: os={platform.system()} {platform.version()}; "
            f"python={platform.python_version()} {platform.machine()}; stage={stage}; "
            f"error={type(exc).__name__}"
            + (f" errno={errno_value}" if errno_value is not None else "")
            + f"; path={relative.as_posix()}]")


def _read_regular(root: Path, path: Path, label: str, limit: int) -> bytes:
    _assert_confined(root, path, label)
    try:
        relative = path.absolute().relative_to(root)
    except ValueError as exc:
        raise ContextError(f"{label} escapes project root: {path}") from exc
    if not relative.parts:
        raise ContextError(f"{label} must name a file below project root: {path}")

    fd = None
    stage = "open"
    try:
        if _WINDOWS_OPEN:
            fd, before = _open_by_path(root, path, label, limit)
        else:
            fd, before = _open_by_parent_fd(root, relative, path, label, limit)
        stage = "read"
        opened = os.fstat(fd)
        if not stat.S_ISREG(opened.st_mode):
            raise ContextError(f"{label} is not a regular file: {path}")
        if (opened.st_dev, opened.st_ino) != (before.st_dev, before.st_ino):
            raise ContextError(f"{label} changed during secure open: {path}")
        if opened.st_size > limit:
            raise ContextError(f"{label} exceeds byte budget ({opened.st_size} > {limit})")
        chunks = []
        total = 0
        while total <= limit:
            chunk = os.read(fd, min(65536, limit + 1 - total))
            if not chunk:
                break
            chunks.append(chunk)
            total += len(chunk)
        if total > limit:
            raise ContextError(f"{label} exceeds byte budget ({total} > {limit})")
        after = os.fstat(fd)
        if (after.st_size, after.st_mtime_ns, after.st_ctime_ns) != (
                opened.st_size, opened.st_mtime_ns, opened.st_ctime_ns):
            raise ContextError(f"{label} changed while being read: {path}")
        if _WINDOWS_OPEN:
            # 읽는 동안 조상이 링크로 바뀐 채 남아 있으면 읽은 것을 쓰지 않는다.
            stage = "recheck"
            _assert_confined(root, path, label)
        return b"".join(chunks)
    except ContextError:
        raise
    except OSError as exc:
        message = f"{label} secure read failed: {path}: {exc}"
        if _WINDOWS_OPEN:
            message += " " + _windows_report(stage, relative, exc)
        raise ContextError(message) from exc
    finally:
        if fd is not None:
            os.close(fd)


def _load_profile(root: Path) -> tuple[dict[str, Any], bytes]:
    path = root / "sage" / "project-profile.yaml"
    raw = _read_regular(root, path, "project profile", MAX_MAX_SNAPSHOT_BYTES)
    try:
        profile = yaml.safe_load(raw.decode("utf-8"))
    except Exception as exc:
        raise ContextError(f"project profile load failed: {type(exc).__name__}: {exc}") from exc
    if not isinstance(profile, dict):
        raise ContextError("project profile must be a mapping")
    return profile, raw


def _semantic_profile(profile: dict[str, Any]) -> dict[str, Any]:
    semantic = copy.deepcopy(profile)
    runtime = semantic.get("runtime")
    if isinstance(runtime, dict):
        runtime.pop("active_host", None)
        runtime.pop("host", None)
    return semantic


def _document_language(root: Path, stem: str, explicit: str | None) -> str | None:
    """이 사이클의 문서 언어. 명시값 > `.sage/cycle.json` 미러 > 미선언(None).

    미선언을 `ko` 로 채우지 않는다. 채우면 마커 이전 사이클과 한국어를 고른 사이클이 같은 값이
    되고, 복원된 세션은 사용자가 하지 않은 선택을 확정으로 받는다.

    미러의 stem 이 다르면 남의 사이클 값이므로 쓰지 않는다.
    """
    if explicit in DOCUMENT_LANGUAGES:
        return explicit
    try:
        record = _cycle_state().read_declaration_record(str(root))
    except Exception:
        return None
    if record.stem != stem or record.document_language not in DOCUMENT_LANGUAGES:
        return None
    return record.document_language


def _cycle_binding():
    hooks = os.path.join(_resources.sage_root(), "scripts", "sage_harness", "hooks")
    import sys
    if hooks not in sys.path:
        sys.path.insert(0, hooks)
    import cycle_binding
    return cycle_binding


def _cycle_state():
    hooks = os.path.join(_resources.sage_root(), "scripts", "sage_harness", "hooks")
    import sys
    for path in (os.path.join(hooks, "runtime"), hooks):
        if path not in sys.path:
            sys.path.insert(0, path)
    import cycle_state
    return cycle_state


def _safe_glob(pattern: Any) -> str:
    if (not isinstance(pattern, str) or not pattern.strip() or os.path.isabs(pattern)
            or ".." in pattern.replace("\\", "/").split("/")):
        raise ContextError(f"unsafe PDCA phase glob: {pattern!r}")
    return pattern


def _phase_contract(profile: dict[str, Any], completed_phase: str) -> tuple[list[dict[str, Any]], int]:
    pdca = profile.get("pdca")
    phases = pdca.get("phases") if isinstance(pdca, dict) else None
    if not isinstance(phases, list) or not phases:
        raise ContextError("profile pdca.phases is required for context snapshot")
    normalized = []
    seen = set()
    for item in phases:
        if not isinstance(item, dict):
            raise ContextError("each pdca phase must be a mapping")
        phase_id = str(item.get("id") or "")
        if not phase_id or phase_id in seen:
            raise ContextError(f"invalid or duplicate PDCA phase id: {phase_id!r}")
        seen.add(phase_id)
        normalized.append({"id": phase_id, "glob": _safe_glob(item.get("glob"))})
    try:
        index = next(i for i, item in enumerate(normalized) if item["id"] == str(completed_phase))
    except StopIteration as exc:
        raise ContextError(f"completed phase is not declared in profile: {completed_phase!r}") from exc
    return normalized, index


def _load_phase_docs(root: Path, phases: list[dict[str, Any]], completed_index: int,
                     stem: str, limit: int) -> list[dict[str, Any]]:
    binding = _cycle_binding()
    total = 0
    selected = []
    for item in phases[:completed_index + 1]:
        docs = []
        for raw_path in sorted(glob.glob(str(root / item["glob"]), recursive=True)):
            path = Path(raw_path).absolute()
            try:
                relative = path.relative_to(root).as_posix()
            except ValueError as exc:
                raise ContextError(f"phase glob escaped project root: {path}") from exc
            if binding.path_stem(relative) != stem:
                continue
            remaining = limit - total
            if remaining < 0:
                raise ContextError("phase documents exceed context byte budget")
            raw = _read_regular(root, path, f"phase {item['id']} document", remaining)
            total += len(raw)
            try:
                content = raw.decode("utf-8")
            except UnicodeDecodeError as exc:
                raise ContextError(f"phase {item['id']} document must be UTF-8: {relative}") from exc
            docs.append({"path": relative, "content": content, "raw": raw})
        if not docs:
            raise ContextError(f"phase document missing through completed boundary for "
                               f"Cycle-Stem {stem!r}: {item['id']}")
        doc, error = binding.select_document(docs, stem)
        if error:
            raise ContextError(f"phase {item['id']} exact cycle selection failed: {error}")
        selected.append({
            "phase": item["id"],
            "path": doc["path"],
            "sha256": _digest(doc["raw"]),
            "size": len(doc["raw"]),
        })
    return selected


def _manifest_binding(root: Path, limit: int) -> dict[str, Any]:
    path = root / "docs" / "sage_harness" / ".manifest.json"
    if not path.exists() and not path.is_symlink():
        return {"path": "docs/sage_harness/.manifest.json", "present": False, "sha256": None}
    raw = _read_regular(root, path, "manifest", limit)
    return {"path": "docs/sage_harness/.manifest.json", "present": True, "sha256": _digest(raw)}


def _ensure_directory(root: Path, relative: str, label: str) -> Path:
    path = root
    for part in Path(relative).parts:
        path = path / part
        if path.exists() or path.is_symlink():
            if _is_link(path) or not path.is_dir():
                raise ContextError(f"{label} uses an unsafe existing path: {path}")
        elif _WINDOWS_OPEN:
            # Windows 에서 0o700 은 「만든 주체만」 ACL 이 된다 — 관리자로 처음 만들면 같은
            # 사용자의 일반 권한이 그 아래에 쓰지 못한다. 프로젝트 폴더의 상속 ACL 을 받는다.
            path.mkdir()
        else:
            path.mkdir(mode=0o700)
    _assert_confined(root, path, label)
    return path


def _atomic_write(path: Path, data: bytes) -> None:
    fd, temp_path = tempfile.mkstemp(prefix=".sage-context-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, path)
    finally:
        try:
            os.unlink(temp_path)
        except FileNotFoundError:
            pass


def _created_at(value: str | None) -> str:
    if value is None:
        return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ContextError(f"created_at must be ISO-8601 UTC: {value!r}") from exc
    if parsed.tzinfo is None or parsed.utcoffset() != timezone.utc.utcoffset(parsed):
        raise ContextError(f"created_at must be ISO-8601 UTC: {value!r}")
    return parsed.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def create_snapshot(root: str | os.PathLike[str], cycle_stem: str, completed_phase: str,
                    *, created_at: str | None = None,
                    document_language: str | None = None) -> dict[str, Any]:
    """Create a corruption-detecting packet bound to live repository sources at restore."""
    project_root = _root_path(root)
    profile, profile_raw = _load_profile(project_root)
    project = _profile_contract(profile)
    config = _config(profile)
    binding = _cycle_binding()
    stem = binding.normalize_stem(cycle_stem)
    if stem is None:
        raise ContextError(f"invalid Cycle-Stem: {cycle_stem!r}")
    phases, completed_index = _phase_contract(profile, str(completed_phase))
    docs = _load_phase_docs(project_root, phases, completed_index, stem, config["max_snapshot_bytes"])
    manifest = _manifest_binding(project_root, config["max_snapshot_bytes"])
    full_profile_hash = _digest(profile_raw)
    semantic_profile_hash = _digest(_canonical(_semantic_profile(profile)))
    next_phase = phases[completed_index + 1]["id"] if completed_index + 1 < len(phases) else None
    payload = {
        "project": {
            "name": str(project.get("name") or ""),
            "prefix": str(project.get("prefix") or ""),
        },
        "cycle": {"stem": stem, "completed_phase": str(completed_phase), "next_phase": next_phase,
                  "document_language": _document_language(project_root, stem, document_language)},
        "runtime": {"active_host": active_host(profile), "installed_hosts": configured_hosts(profile)},
        "profile": {
            "path": "sage/project-profile.yaml",
            "sha256": full_profile_hash,
            "semantic_sha256": semantic_profile_hash,
        },
        "manifest": manifest,
        "phase_docs": docs,
        "compaction": config,
    }
    core = {"schema_version": SCHEMA_VERSION, "created_at": _created_at(created_at), "payload": payload}
    digest = _digest(_canonical(core))
    snapshot_id = "ctx-" + digest.split(":", 1)[1][:16]
    envelope = {**core, "snapshot_id": snapshot_id, "integrity_sha256": digest}
    data = json.dumps(envelope, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n"
    if len(data) > config["max_snapshot_bytes"]:
        raise ContextError(f"snapshot packet exceeds byte budget ({len(data)} > {config['max_snapshot_bytes']})")
    directory = _ensure_directory(project_root, f".sage/context/snapshots/{stem}", "snapshot directory")
    path = directory / f"{completed_phase}-{snapshot_id}.json"
    _assert_confined(project_root, path, "snapshot path")
    _atomic_write(path, data)
    return {"path": str(path), "snapshot_id": snapshot_id, "envelope": envelope}


def _expect_mapping(value: Any, label: str, keys: set[str]) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != keys:
        raise ContextError(f"malformed context packet {label}")
    return value


def _load_packet(root: Path, snapshot_path: str | os.PathLike[str], limit: int) -> tuple[dict[str, Any], Path]:
    path = Path(snapshot_path).expanduser()
    if not path.is_absolute():
        path = root / path
    path = path.absolute()
    managed = root / ".sage" / "context" / "snapshots"
    try:
        path.relative_to(managed)
    except ValueError as exc:
        raise ContextError(f"snapshot must be inside managed snapshot directory: {managed}") from exc
    raw = _read_regular(root, path, "snapshot packet", limit)
    try:
        packet = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        raise ContextError(f"snapshot packet JSON is invalid: {type(exc).__name__}") from exc
    packet = _expect_mapping(packet, "envelope", {
        "schema_version", "created_at", "snapshot_id", "payload", "integrity_sha256",
    })
    if packet["schema_version"] not in (1, SCHEMA_VERSION):
        raise ContextError(f"unsupported context packet schema_version: {packet['schema_version']!r}")
    core = {key: packet[key] for key in ("schema_version", "created_at", "payload")}
    digest = _digest(_canonical(core))
    expected_id = "ctx-" + digest.split(":", 1)[1][:16]
    if packet["integrity_sha256"] != digest or packet["snapshot_id"] != expected_id:
        raise ContextError("context packet integrity verification failed")
    payload = _expect_mapping(packet["payload"], "payload", {
        "project", "cycle", "runtime", "profile", "manifest", "phase_docs", "compaction",
    })
    cycle_keys = ({"stem", "completed_phase", "next_phase"}
                  if packet["schema_version"] == 1
                  else {"stem", "completed_phase", "next_phase", "document_language"})
    cycle = _expect_mapping(payload["cycle"], "cycle", cycle_keys)
    if packet["schema_version"] == 1:
        # v1에는 문서 언어가 없다. legacy를 한국어 선택으로 위조하지 않고 미선언으로 읽는다.
        cycle["document_language"] = None
    if cycle["document_language"] is not None and cycle["document_language"] not in DOCUMENT_LANGUAGES:
        raise ContextError("malformed context packet cycle")
    binding = _cycle_binding()
    if (not isinstance(cycle["stem"], str) or binding.normalize_stem(cycle["stem"]) != cycle["stem"]
            or not isinstance(cycle["completed_phase"], str) or not cycle["completed_phase"]
            or (cycle["next_phase"] is not None
                and (not isinstance(cycle["next_phase"], str) or not cycle["next_phase"]))):
        raise ContextError("malformed context packet cycle")
    expected_path = managed / cycle["stem"] / f"{cycle['completed_phase']}-{packet['snapshot_id']}.json"
    if path != expected_path:
        raise ContextError("context packet path does not match its cycle, phase, and snapshot id")
    return packet, path


def _verify_profile_binding(profile: dict[str, Any], raw: bytes, expected: dict[str, Any]) -> None:
    expected = _expect_mapping(expected, "profile binding", {"path", "sha256", "semantic_sha256"})
    if expected["path"] != "sage/project-profile.yaml":
        raise ContextError("malformed context packet profile path")
    if _digest(raw) == expected["sha256"]:
        return
    if _digest(_canonical(_semantic_profile(profile))) != expected["semantic_sha256"]:
        raise ContextError("profile semantic binding changed since snapshot")


def _verify_manifest_binding(root: Path, expected: dict[str, Any], limit: int) -> None:
    expected = _expect_mapping(expected, "manifest binding", {"path", "present", "sha256"})
    if expected["path"] != "docs/sage_harness/.manifest.json" or not isinstance(expected["present"], bool):
        raise ContextError("malformed context packet manifest binding")
    current = _manifest_binding(root, limit)
    if current != expected:
        raise ContextError("manifest binding changed since snapshot")


def _phase_bindings(docs: Any) -> list[dict[str, Any]]:
    if not isinstance(docs, list) or not docs:
        raise ContextError("malformed context packet phase document bindings")
    seen_phases = set()
    for item in docs:
        item = _expect_mapping(item, "phase document", {"phase", "path", "sha256", "size"})
        if (not isinstance(item["phase"], str) or item["phase"] in seen_phases
                or not isinstance(item["path"], str) or os.path.isabs(item["path"])
                or ".." in item["path"].replace("\\", "/").split("/")
                or isinstance(item["size"], bool) or not isinstance(item["size"], int) or item["size"] < 0):
            raise ContextError("malformed context packet phase document binding")
        seen_phases.add(item["phase"])
    return docs


def _verify_phase_bindings(root: Path, docs: Any, limit: int) -> list[dict[str, Any]]:
    verified = []
    total = 0
    for item in _phase_bindings(docs):
        remaining = limit - total
        raw = _read_regular(root, root / item["path"], f"phase {item['phase']} document", remaining)
        total += len(raw)
        if len(raw) != item["size"] or _digest(raw) != item["sha256"]:
            raise ContextError(f"phase document binding changed since snapshot: {item['path']}")
        try:
            content = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ContextError(f"phase document is not UTF-8: {item['path']}") from exc
        verified.append({**item, "content": content})
    return verified


def _fence(content: str) -> str:
    longest = max((len(match.group(0)) for match in re.finditer(r"~+", content)), default=0)
    return "~" * max(4, longest + 1)


def _render_briefing(packet: dict[str, Any], profile: dict[str, Any], docs: list[dict[str, Any]]) -> str:
    payload = packet["payload"]
    cycle = payload["cycle"]
    from_host = payload["runtime"]["active_host"]
    to_host = active_host(profile)
    by_phase = {item["phase"]: item for item in docs}
    selected_phases = {cycle["completed_phase"]}
    preserve = payload["compaction"]["preserve"]
    lines = [
        "# SAGE Restored Context",
        "",
        f"Snapshot-ID: `{packet['snapshot_id']}`",
        f"Cycle-Stem: `{cycle['stem']}`",
        f"Completed-Phase: `{cycle['completed_phase']}`",
        f"Next-Phase: `{cycle['next_phase'] or 'N/A'}`",
        # 선언이 없으면 줄을 지어내지 않는다. `ko` 로 채우면 "선언한 적 없음"과 "한국어로
        # 선언함"이 같은 화면이 되어, 복원된 세션이 정하지 않은 언어를 확정으로 읽는다.
        f"Document-Language: `{cycle['document_language']}`"
        if cycle["document_language"] else "Document-Language: (not declared)",
        f"Host-Handoff: `{from_host} -> {to_host}`",
        "",
        "This briefing was materialized from an integrity-checked packet and current hash-matched repository files.",
        "It does not restore hidden model conversation state.",
        "",
        "## Preserved Context Index",
        "",
    ]
    for key in preserve:
        phases = [phase for phase in PRESERVE_SOURCES[key] if phase in by_phase]
        selected_phases.update(phases)
        sources = ", ".join(f"{phase}:{by_phase[phase]['path']}" for phase in phases) or "N/A"
        lines.append(f"- `{key}`: {sources}")
    lines.extend(["", "## Bound Source Documents", ""])
    for item in docs:
        if item["phase"] not in selected_phases:
            continue
        fence = _fence(item["content"])
        lines.extend([
            f"### Phase {item['phase']} - `{item['path']}`",
            "",
            f"source_sha256: `{item['sha256']}`",
            "",
            f"{fence}markdown",
            item["content"].rstrip("\n"),
            fence,
            "",
        ])
    return "\n".join(lines).rstrip() + "\n"


def _verified_briefing(project_root, profile, profile_raw, config, packet):
    payload = packet["payload"]
    cycle = payload["cycle"]
    phases, completed_index = _phase_contract(profile, cycle["completed_phase"])
    expected_phases = [item["id"] for item in phases[:completed_index + 1]]
    expected_next = phases[completed_index + 1]["id"] if completed_index + 1 < len(phases) else None
    if cycle["next_phase"] != expected_next:
        raise ContextError("context packet next phase does not match the profile phase boundary")
    _verify_profile_binding(profile, profile_raw, payload["profile"])
    _verify_manifest_binding(project_root, payload["manifest"], config["max_snapshot_bytes"])
    runtime = _expect_mapping(payload["runtime"], "runtime", {"active_host", "installed_hosts"})
    snapshot_hosts = runtime["installed_hosts"]
    if (runtime["active_host"] not in ("claude", "codex")
            or not isinstance(snapshot_hosts, list) or not snapshot_hosts
            or any(host not in ("claude", "codex") for host in snapshot_hosts)
            or len(snapshot_hosts) != len(set(snapshot_hosts))
            or runtime["active_host"] not in snapshot_hosts
            or active_host(profile) not in configured_hosts(profile)
            or set(snapshot_hosts) != set(configured_hosts(profile))):
        raise ContextError("runtime host binding changed or is malformed")
    compaction = _expect_mapping(payload["compaction"], "compaction", {"preserve", "max_snapshot_bytes"})
    if compaction != config:
        raise ContextError("compaction binding changed since snapshot")
    project = _expect_mapping(payload["project"], "project", {"name", "prefix"})
    current_project = profile.get("project") if isinstance(profile.get("project"), dict) else {}
    if project != {"name": str(current_project.get("name") or ""),
                   "prefix": str(current_project.get("prefix") or "")}:
        raise ContextError("project identity binding changed since snapshot")

    docs = _verify_phase_bindings(project_root, payload["phase_docs"], config["max_snapshot_bytes"])
    if [item["phase"] for item in docs] != expected_phases:
        raise ContextError("context packet phase sequence does not match the completed profile boundary")
    binding = _cycle_binding()
    for item, phase in zip(docs, phases[:completed_index + 1]):
        if (not binding.matches_glob(item["path"], phase["glob"])
                or binding.path_stem(item["path"]) != cycle["stem"]):
            raise ContextError(f"context packet phase path binding is invalid: {item['path']}")

    briefing = _render_briefing(packet, profile, docs).encode("utf-8")
    if len(briefing) > config["max_snapshot_bytes"]:
        raise ContextError(f"restored briefing exceeds byte budget ({len(briefing)} > {config['max_snapshot_bytes']})")
    return briefing


def _write_briefing(project_root, profile, packet, briefing):
    payload = packet["payload"]
    cycle, runtime = payload["cycle"], payload["runtime"]
    directory = _ensure_directory(project_root, ".sage/context/restored", "restore directory")
    path = directory / f"{cycle['stem']}-{packet['snapshot_id']}.md"
    _assert_confined(project_root, path, "restore path")
    _atomic_write(path, briefing)
    from_host = runtime["active_host"]
    to_host = active_host(profile)
    return {
        "path": str(path),
        "snapshot_id": packet["snapshot_id"],
        "from_host": from_host,
        "to_host": to_host,
        "host_handoff": from_host != to_host,
        "next_phase": cycle["next_phase"],
        "document_language": cycle["document_language"],
    }


def restore_snapshot(root: str | os.PathLike[str], snapshot_path: str | os.PathLike[str]) -> dict[str, Any]:
    """Verify the explicitly selected packet and materialize its briefing."""
    project_root = _root_path(root)
    profile, profile_raw = _load_profile(project_root)
    _profile_contract(profile)
    config = _config(profile)
    packet, _ = _load_packet(project_root, snapshot_path, config["max_snapshot_bytes"])
    briefing = _verified_briefing(project_root, profile, profile_raw, config, packet)
    return _write_briefing(project_root, profile, packet, briefing)


def _resume_state(root, stem, reentry):
    import fast_cycle_audit

    audit = reentry.loop_audit
    problems = []
    try:
        _, records, issues = audit._read_status_unlocked(audit.audit_path(root))
        if issues:
            raise ContextError("review audit cannot be read for automatic recovery")
        open_runs = audit._live_review_opens(records)
        choice, ambiguous = reentry._cycle_choice(root, os.environ, records, problems, open_runs=open_runs)
        live = [r for r in open_runs if r.get("cycle_stem") == stem]
        fast_mode = fast_cycle_audit.mode_for_stem(root, stem)
        paths = reentry.snapshot_paths(root, stem)
    except (audit.AuditWriteError, ValueError) as exc:
        raise ContextError(str(exc)) from exc
    if problems or ambiguous or not choice or choice[0] != stem or len(live) > 1:
        raise ContextError("active cycle or review is missing, changed, or ambiguous")
    if fast_mode[0] == "UNKNOWN":
        raise ContextError("Fast cycle audit cannot establish the active recovery mode")
    if not paths:
        raise ContextError("no context snapshots for the active cycle")
    return records, paths, fast_mode


def _packet_time(value):
    if not isinstance(value, str):
        raise ContextError("invalid context packet save time")
    return datetime.fromisoformat(_created_at(value).replace("Z", "+00:00")).timestamp()


class _ResumeCandidate(NamedTuple):
    saved_at: float
    rank: int
    path: str
    packet: dict[str, Any]


def _resume_candidates(root, paths, profile, config):
    remaining = 16 * 1024 * 1024
    entries = []
    now = datetime.now(timezone.utc).timestamp()
    for path in paths:
        size = Path(path).lstat().st_size
        limit = min(config["max_snapshot_bytes"], remaining)
        packet, _ = _load_packet(root, path, limit)
        remaining -= size
        phase = packet["payload"]["cycle"]["completed_phase"]
        _, rank = _phase_contract(profile, phase)
        saved = _packet_time(packet["created_at"])
        if saved > now:
            raise ContextError("context packet save time is in the future")
        entries.append(_ResumeCandidate(saved, rank, path, packet))
    return entries


def _unique_latest(entries):
    save_time = max(entry.saved_at for entry in entries)
    newest = [entry for entry in entries if entry.saved_at == save_time]
    if len(newest) != 1:
        raise ContextError("context snapshots have ambiguous save order")
    return newest[0]


def _review_timeline(records, stem):
    opens = [(index, row) for index, row in enumerate(records)
             if row.get("event") == "loop_open" and row.get("cycle_stem") == stem]
    if any(not isinstance(row.get("run_id"), str) or not row["run_id"] for _, row in opens):
        raise ContextError("review audit run ID is invalid for automatic recovery")
    run_ids = {row["run_id"] for _, row in opens}
    closes = {}
    last_epoch = None
    for index, row in enumerate(records):
        event, run_id = row.get("event"), row.get("run_id")
        if event not in ("loop_open", "loop_close") or not isinstance(run_id, str) or run_id not in run_ids:
            continue
        epoch = row.get("epoch")
        if type(epoch) is not int or (last_epoch is not None and epoch < last_epoch):
            raise ContextError("review audit time is inconsistent for automatic recovery")
        if event == "loop_close":
            closes[run_id] = (index, row)
        last_epoch = epoch
    return opens, closes


def _review_transition(timeline, higher_time, lower_time):
    """Find the preceding review and evidence that it ended before the lower save."""
    opens, closes = timeline
    saved_second = int(higher_time)
    if any(row["epoch"] == saved_second for _, row in opens):
        raise ContextError("review opened in the same second as the snapshot; verify the checkpoint")
    previous = next((row for _, row in reversed(opens) if row["epoch"] < saved_second), None)
    if previous is None:
        if opens:
            raise ContextError("review history before the saved boundary is missing; verify the checkpoint")
        return None, False
    close = closes.get(previous["run_id"])
    if close is None:
        return None, False
    close_index, terminal = close
    successor = any(index > close_index and row["epoch"] > higher_time for index, row in opens)
    if terminal["epoch"] >= lower_time and not successor:
        return None, False
    result = terminal.get("result")
    if result not in ("APPROVED", "BLOCKED"):
        raise ContextError("review audit result is invalid for automatic recovery")
    return result, successor


def _highest_candidate(entries):
    rank = max(entry.rank for entry in entries)
    return _unique_latest([entry for entry in entries if entry.rank == rank])


def _replaces_documents(root, profile, limit, historical, replacement, stem, blocked_review_phase):
    old = {doc["phase"]: doc for doc in _phase_bindings(historical.packet["payload"]["phase_docs"])}
    replacement_payload = replacement.packet["payload"]
    new = _phase_bindings(replacement_payload["phase_docs"])
    phase = replacement_payload["cycle"]["completed_phase"]
    phases, index = _phase_contract(profile, phase)
    # Validate the exact source now, including ambiguities or a moved phase doc.
    # No briefing is published while checking an archival boundary.
    if new != _load_phase_docs(root, phases, index, stem, limit):
        return False
    if any(doc["phase"] in old and doc != old[doc["phase"]] for doc in new):
        return True
    # A code-only rework may update just the blocked review. Its immediate
    # predecessor must be current before that changed review can be superseded.
    if blocked_review_phase and phases[index + 1]["id"] == blocked_review_phase:
        if blocked_review_phase not in old:
            raise ContextError("historical snapshot is missing its review phase binding")
        current_review, = _load_phase_docs(root, [phases[index + 1]], 0, stem, limit)
        return current_review != old[blocked_review_phase]
    return False


def _select_recovery(root, profile, limit, records, stem, entries):
    timeline = _review_timeline(records, stem)
    pdca = profile["pdca"]
    approve_phase = str(pdca.get("approve_phase") or "05")
    report_phase = str(pdca.get("report_phase") or "06")
    review_ranks = [rank for rank, phase in enumerate(pdca["phases"])
                    if str(phase["id"]) in (approve_phase, report_phase)]
    first_review_rank = min(review_ranks, default=len(pdca["phases"]))
    remaining = entries
    while remaining:
        highest = _highest_candidate(remaining)
        phase = highest.packet["payload"]["cycle"]["completed_phase"]
        later = [entry for entry in remaining if entry.rank < highest.rank and entry.saved_at > highest.saved_at]
        next_time = max((entry.saved_at for entry in later), default=float("inf"))
        review_boundary = highest.rank >= first_review_rank
        terminal, successor = (None, False)
        if review_boundary:
            terminal, successor = _review_transition(timeline, highest.saved_at, next_time)
        archived_review = successor
        if not later:
            if archived_review:
                raise ContextError("previous review checkpoint is superseded; verify the current checkpoint")
            return highest

        # Archived bindings to the old profile/manifest are expected to differ
        # after an upgrade. Only the current candidate needs live validation.
        can_rework = terminal is not None or not review_boundary
        if not archived_review:
            blocked_review_phase = approve_phase if terminal == "BLOCKED" and phase == approve_phase else None
            later_ranks = sorted({entry.rank for entry in later}, reverse=True)
            witnesses = (_unique_latest([entry for entry in later if entry.rank == rank])
                         for rank in later_ranks)
            if not can_rework or not any(
                _replaces_documents(root, profile, limit, highest, witness, stem, blocked_review_phase)
                for witness in witnesses
            ):
                return highest
        # Keep all later candidates, not only the one with the newest time: a
        # valid 04 still outranks a later re-save of 03 within the same rework.
        remaining = later
    raise ContextError("no unambiguous context checkpoint for the active cycle")


def restore_active_cycle(root: str | os.PathLike[str], stem: str) -> dict[str, Any]:
    """Resolve the automatic hint without writing review or snapshot state."""
    project_root = _root_path(root)
    _cycle_state()  # Make the bundled engine-independent readers importable.
    import compact_reentry as reentry
    state = _resume_state(project_root, stem, reentry)
    records, paths, _ = state
    profile, profile_raw = _load_profile(project_root)
    _profile_contract(profile)
    config = _config(profile)
    entries = _resume_candidates(project_root, paths, profile, config)
    entry = _select_recovery(project_root, profile, config["max_snapshot_bytes"], records, stem, entries)
    packet, _ = _load_packet(project_root, entry.path, config["max_snapshot_bytes"])
    current_profile, current_raw = _load_profile(project_root)
    if packet != entry.packet or current_raw != profile_raw:
        raise ContextError("profile or selected snapshot changed during automatic recovery")
    briefing = _verified_briefing(project_root, current_profile, current_raw, config, packet)
    phases, index = _phase_contract(current_profile, packet["payload"]["cycle"]["completed_phase"])
    current_docs = _load_phase_docs(project_root, phases, index, stem, config["max_snapshot_bytes"])
    if current_docs != packet["payload"]["phase_docs"]:
        raise ContextError("current phase documents changed during automatic recovery")
    if any(candidate.rank > entry.rank for candidate in entries):
        confirmed = _select_recovery(project_root, current_profile, config["max_snapshot_bytes"],
                                     records, stem, entries)
        if confirmed != entry:
            raise ContextError("rework evidence changed during automatic recovery")
    if _resume_state(project_root, stem, reentry) != state:
        raise ContextError("review or snapshot state changed during automatic recovery")
    return _write_briefing(project_root, current_profile, packet, briefing)

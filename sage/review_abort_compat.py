"""Write-time compatibility check for USER_STOPPED; readers remain engine-free."""
import hashlib
import os
from pathlib import Path

from sage import _resources, asset_paths
from sage.hook_entry import _resolve_core_dir


def require_compatible_abort(root, module_path, contract_version):
    """Check executing runtime AND active installed readers without importing them."""
    def fail(detail):
        raise ValueError('USER_STOPPED requires compatible SAGE runtime; run sage upgrade: ' + detail)

    def digest(path, base):
        path = os.path.abspath(path)
        if asset_paths.escapes_root(base, path) or not os.path.isfile(path):
            fail('missing or unsafe runtime asset: ' + path)
        return hashlib.sha256(Path(path).read_bytes()).digest()

    trusted = _resources.hooks_src_dir()
    if type(contract_version) is not int or contract_version != 1:
        fail('unknown abort contract')
    expected = {name: digest(os.path.join(trusted, 'runtime', name), trusted)
                for name in ('loop_audit.py', 'fast_cycle_audit.py')}
    if digest(module_path, os.path.dirname(os.path.abspath(module_path))) != expected['loop_audit.py']:
        fail('executing loop_audit differs from package asset')
    manifest = os.path.join(root, 'docs', 'sage_harness', '.manifest.json')
    present_manifest = os.path.lexists(manifest)
    if present_manifest:
        if asset_paths.escapes_root(root, manifest) or not os.path.isfile(manifest):
            fail('invalid installation manifest')
        from sage.uninstall_plan import read_manifest
        _document, issue, _damage = read_manifest(root)
        if issue:
            fail('invalid installation manifest: ' + issue)
    candidates = (asset_paths.legacy_hooks_dir(root), asset_paths.hooks_dir(root))
    active = [path for path in candidates if asset_paths.layout_is_active(path, root)]
    traces = any(os.path.lexists(os.path.join(path, asset_paths.SENTINEL_REL)) for path in candidates)
    if not active:
        if present_manifest or traces:
            fail('installed runtime is missing or incomplete')
        return  # standalone package/API (also engine source tree)
    selected = _resolve_core_dir(root, None)  # existing legacy-sentinel precedence
    for name, wanted in expected.items():
        if digest(os.path.join(selected, 'runtime', name), root) != wanted:
            fail('active installed asset differs: ' + name)

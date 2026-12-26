#!/usr/bin/env python3
"""Pack every plugin under plugins/<id>/ into a deterministic zip and sync
recommended.json (version + sha256) for the matching entry.

Usage: python scripts/pack.py
"""

import hashlib
import json
import sys
import zipfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGINS = ROOT / "plugins"
REGISTRY = ROOT / "recommended.json"
FIXED_TIME = (2026, 1, 1, 0, 0, 0)


def pack(plugin_dir: Path, out_zip: Path) -> None:
    files = sorted(p for p in plugin_dir.rglob("*") if p.is_file())
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for f in files:
            rel = f.relative_to(plugin_dir).as_posix()
            info = zipfile.ZipInfo(rel, date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, f.read_bytes())


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if not PLUGINS.is_dir():
        print("plugins/ not found", file=sys.stderr)
        return 1

    packed = {}
    for plugin_dir in sorted(p for p in PLUGINS.iterdir() if p.is_dir()):
        manifest_path = plugin_dir / "plugin.json"
        if not manifest_path.is_file():
            print(f"skip {plugin_dir.name}: no plugin.json")
            continue
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        out_zip = PLUGINS / f"{plugin_dir.name}.zip"
        pack(plugin_dir, out_zip)
        packed[manifest["id"]] = {
            "version": manifest["version"],
            "sha256": sha256_of(out_zip),
        }
        print(f"{plugin_dir.name}.zip  version={manifest['version']}  sha256={packed[manifest['id']]['sha256']}")

    if REGISTRY.is_file():
        registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
        changed = False
        for entry in registry.get("plugins", []):
            hit = packed.get(entry.get("id"))
            if not hit:
                continue
            if entry.get("version") != hit["version"] or entry.get("sha256") != hit["sha256"]:
                entry["version"] = hit["version"]
                entry["sha256"] = hit["sha256"]
                changed = True
        if changed:
            registry["updated"] = date.today().isoformat()
            REGISTRY.write_text(
                json.dumps(registry, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            print("recommended.json updated")
        else:
            print("recommended.json already in sync")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

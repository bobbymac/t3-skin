#!/usr/bin/env python3
"""Validate and create a deterministic .t3theme.zip archive."""

from __future__ import annotations

import argparse
import os
import zipfile
from pathlib import Path

from theme_pack import load_manifest, validate_manifest

FIXED_TIMESTAMP = (2020, 1, 1, 0, 0, 0)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("theme_dir", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    theme_dir = args.theme_dir.resolve()
    manifest = load_manifest(theme_dir)
    validate_manifest(theme_dir, manifest)
    output = args.out.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    files = sorted(
        path for path in theme_dir.rglob("*") if path.is_file() and not path.is_symlink()
    )
    with zipfile.ZipFile(
        output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9
    ) as archive:
        for path in files:
            relative = path.relative_to(theme_dir).as_posix()
            info = zipfile.ZipInfo(relative, FIXED_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o644 & 0xFFFF) << 16
            archive.writestr(info, path.read_bytes())
    os.utime(output, (0, 0))
    print(f"PACKED: {manifest['id']} -> {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

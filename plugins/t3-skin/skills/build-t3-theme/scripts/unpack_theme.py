#!/usr/bin/env python3
"""Safely extract and validate a .t3theme.zip archive."""

from __future__ import annotations

import argparse
import shutil
import stat
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

from theme_pack import load_manifest, validate_manifest


def safe_member(info: zipfile.ZipInfo) -> PurePosixPath:
    path = PurePosixPath(info.filename)
    mode = info.external_attr >> 16
    if (
        path.is_absolute()
        or not path.parts
        or ".." in path.parts
        or "\\" in info.filename
        or stat.S_ISLNK(mode)
    ):
        raise ValueError(f"unsafe archive entry: {info.filename}")
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args()
    archive_path = args.archive.resolve()
    output_parent = args.out_dir.resolve()
    with tempfile.TemporaryDirectory(prefix="t3-theme-") as temporary:
        staging = Path(temporary)
        with zipfile.ZipFile(archive_path) as archive:
            members = archive.infolist()
            for info in members:
                safe_member(info)
            archive.extractall(staging)
        manifest = load_manifest(staging)
        validate_manifest(staging, manifest)
        destination = output_parent / manifest["id"]
        if destination.exists():
            raise ValueError(f"destination already exists: {destination}")
        output_parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(staging, destination)
    print(f"UNPACKED: {manifest['id']} -> {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

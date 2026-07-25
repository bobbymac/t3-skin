#!/usr/bin/env python3
"""Inventory theme-reference assets and extract public URLs from text files."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ASSET_SUFFIXES = {
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".gif",
    ".svg",
    ".ico",
    ".woff",
    ".woff2",
    ".ttf",
    ".otf",
}
TEXT_SUFFIXES = {".md", ".txt"}
URL_PATTERN = re.compile(r"https?://[^\s<>\]\)\"']+")


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def inspect(root: Path) -> dict[str, object]:
    assets: list[dict[str, object]] = []
    notes: list[str] = []
    urls: set[str] = set()
    unsupported: list[str] = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            unsupported.append(f"{path.relative_to(root).as_posix()} (symlink)")
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(root).as_posix()
        suffix = path.suffix.lower()
        if suffix in ASSET_SUFFIXES:
            assets.append(
                {
                    "path": relative,
                    "bytes": path.stat().st_size,
                    "sha256": digest(path),
                }
            )
        elif suffix in TEXT_SUFFIXES:
            notes.append(relative)
            text = path.read_text(encoding="utf-8", errors="replace")
            urls.update(
                match.rstrip(".,;:") for match in URL_PATTERN.findall(text)
            )
        else:
            unsupported.append(relative)
    return {
        "root": str(root),
        "assets": assets,
        "notes": notes,
        "urls": sorted(urls),
        "unsupported": unsupported,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference_dir", type=Path)
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args()
    root = args.reference_dir.resolve()
    if not root.is_dir():
        print(f"Reference folder does not exist: {root}", file=sys.stderr)
        return 1
    result = inspect(root)
    if args.as_json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Reference folder: {root}")
        print(f"Assets: {len(result['assets'])}")
        print(f"Notes: {len(result['notes'])}")
        print(f"URLs: {len(result['urls'])}")
        print(f"Unsupported: {len(result['unsupported'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

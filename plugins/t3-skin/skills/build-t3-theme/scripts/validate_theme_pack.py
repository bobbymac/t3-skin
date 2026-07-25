#!/usr/bin/env python3
"""Validate a Theme Pack v1 folder."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from theme_pack import ThemePackError, load_manifest, validate_manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("theme_dir", type=Path)
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args()
    theme_dir = args.theme_dir.resolve()
    try:
        manifest = load_manifest(theme_dir)
        warnings = validate_manifest(theme_dir, manifest)
    except (OSError, ThemePackError) as exc:
        if args.as_json:
            print(json.dumps({"valid": False, "error": str(exc)}, indent=2))
        else:
            print(f"INVALID: {exc}", file=sys.stderr)
        return 1
    result = {
        "valid": True,
        "id": manifest["id"],
        "version": manifest["version"],
        "warnings": warnings,
    }
    if args.as_json:
        print(json.dumps(result, indent=2))
    else:
        print(f"VALID: {manifest['id']} {manifest['version']}")
        for warning in warnings:
            print(f"WARNING: {warning}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

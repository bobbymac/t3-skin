#!/usr/bin/env python3
"""Shared Theme Pack v1 parsing and validation."""

from __future__ import annotations

import json
import re
from pathlib import Path, PurePosixPath
from typing import Any

THEME_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SEMVER = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$"
)
HEX_COLOR = re.compile(r"^#[0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?$")
REQUIRED_TOKENS = (
    "background",
    "foreground",
    "card",
    "cardForeground",
    "popover",
    "popoverForeground",
    "primary",
    "primaryForeground",
    "secondary",
    "secondaryForeground",
    "muted",
    "mutedForeground",
    "accent",
    "accentForeground",
    "destructive",
    "destructiveForeground",
    "border",
    "input",
    "ring",
    "info",
    "infoForeground",
    "success",
    "successForeground",
    "warning",
    "warningForeground",
)
ASSET_SLOTS = {
    "appIcon",
    "wordmark",
    "splash",
    "sidebarBackdrop",
    "emptyState",
    "composerTexture",
}
ICON_SLOTS = {
    "home",
    "newThread",
    "projects",
    "search",
    "terminal",
    "settings",
    "providerCodex",
    "providerClaude",
    "providerCursor",
    "providerOpenCode",
    "statusRunning",
    "statusSuccess",
    "statusError",
}
SUPPORTED_ASSET_SUFFIXES = {
    ".svg",
    ".png",
    ".webp",
    ".jpg",
    ".jpeg",
    ".ico",
    ".woff",
    ".woff2",
    ".ttf",
    ".otf",
}


class ThemePackError(ValueError):
    """A user-correctable theme pack validation error."""


def _rgb(color: str) -> tuple[int, int, int]:
    return tuple(int(color[index : index + 2], 16) for index in (1, 3, 5))  # type: ignore[return-value]


def _luminance(color: str) -> float:
    channels = []
    for value in _rgb(color):
        normalized = value / 255
        channels.append(
            normalized / 12.92
            if normalized <= 0.04045
            else ((normalized + 0.055) / 1.055) ** 2.4
        )
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast_ratio(first: str, second: str) -> float:
    lighter, darker = sorted((_luminance(first), _luminance(second)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def load_manifest(theme_dir: Path) -> dict[str, Any]:
    path = theme_dir / "theme.json"
    if not path.is_file():
        raise ThemePackError("missing theme.json")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ThemePackError(f"could not read theme.json: {exc}") from exc
    if not isinstance(data, dict):
        raise ThemePackError("theme.json root must be an object")
    return data


def _relative_asset(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value:
        raise ThemePackError(f"{label} must be a non-empty string")
    path = PurePosixPath(value)
    if path.is_absolute() or value.startswith(("/", "\\")) or ".." in path.parts:
        raise ThemePackError(f"{label} must be a safe relative path")
    if not value.startswith("assets/"):
        raise ThemePackError(f"{label} must begin with assets/")
    if path.suffix.lower() not in SUPPORTED_ASSET_SUFFIXES:
        raise ThemePackError(f"{label} has unsupported asset type: {path.suffix}")
    return value


def validate_manifest(theme_dir: Path, data: dict[str, Any]) -> list[str]:
    warnings: list[str] = []
    if data.get("schemaVersion") != 1:
        raise ThemePackError("schemaVersion must equal 1")
    theme_id = data.get("id")
    if not isinstance(theme_id, str) or not THEME_ID.fullmatch(theme_id):
        raise ThemePackError("id must be lowercase kebab-case")
    if not isinstance(data.get("name"), str) or not data["name"].strip():
        raise ThemePackError("name is required")
    version = data.get("version")
    if not isinstance(version, str) or not SEMVER.fullmatch(version):
        raise ThemePackError("version must use semantic versioning")
    if not isinstance(data.get("description"), str) or not data["description"].strip():
        raise ThemePackError("description is required")

    modes = data.get("modes")
    if (
        not isinstance(modes, list)
        or not modes
        or any(mode not in {"dark", "light"} for mode in modes)
    ):
        raise ThemePackError("modes must be a non-empty array containing dark and/or light")
    if len(modes) != len(set(modes)):
        raise ThemePackError("modes must not contain duplicates")
    if "dark" not in modes:
        raise ThemePackError("dark mode is required")
    if data.get("defaultMode") not in modes:
        raise ThemePackError("defaultMode must be listed in modes")

    tokens = data.get("tokens")
    if not isinstance(tokens, dict):
        raise ThemePackError("tokens must be an object")
    for mode in modes:
        mode_tokens = tokens.get(mode)
        if not isinstance(mode_tokens, dict):
            raise ThemePackError(f"tokens.{mode} must be an object")
        missing = [key for key in REQUIRED_TOKENS if key not in mode_tokens]
        if missing:
            raise ThemePackError(f"tokens.{mode} is missing: {', '.join(missing)}")
        for key in REQUIRED_TOKENS:
            if (
                not isinstance(mode_tokens[key], str)
                or not HEX_COLOR.fullmatch(mode_tokens[key])
            ):
                raise ThemePackError(
                    f"tokens.{mode}.{key} must be a 6- or 8-digit hex color"
                )
        text_pairs = (
            ("foreground", "background"),
            ("cardForeground", "card"),
            ("popoverForeground", "popover"),
            ("primaryForeground", "primary"),
            ("secondaryForeground", "secondary"),
            ("mutedForeground", "muted"),
            ("accentForeground", "accent"),
            ("destructiveForeground", "destructive"),
        )
        for foreground, background in text_pairs:
            ratio = contrast_ratio(mode_tokens[foreground], mode_tokens[background])
            if ratio < 4.5:
                raise ThemePackError(
                    f"tokens.{mode}.{foreground}/{background} contrast is "
                    f"{ratio:.2f}:1; functional text requires 4.5:1"
                )
        focus_ratio = contrast_ratio(mode_tokens["ring"], mode_tokens["background"])
        if focus_ratio < 3:
            raise ThemePackError(
                f"tokens.{mode}.ring/background contrast is {focus_ratio:.2f}:1; "
                "focus indicators require 3:1"
            )

    typography = data.get("typography")
    if not isinstance(typography, dict) or not all(
        isinstance(typography.get(key), str) and typography[key].strip()
        for key in ("sans", "mono")
    ):
        raise ThemePackError("typography.sans and typography.mono are required")
    shape = data.get("shape")
    if not isinstance(shape, dict) or not isinstance(shape.get("radius"), str):
        raise ThemePackError("shape.radius is required")
    if shape.get("density") not in {"compact", "comfortable", "spacious"}:
        raise ThemePackError(
            "shape.density must be compact, comfortable, or spacious"
        )

    for group_name, allowed in (
        ("assets", ASSET_SLOTS),
        ("iconOverrides", ICON_SLOTS),
    ):
        group = data.get(group_name, {})
        if not isinstance(group, dict):
            raise ThemePackError(f"{group_name} must be an object")
        unknown = sorted(set(group) - allowed)
        if unknown:
            raise ThemePackError(
                f"{group_name} has unknown slots: {', '.join(unknown)}"
            )
        for slot, raw_path in group.items():
            relative = _relative_asset(raw_path, f"{group_name}.{slot}")
            if not (theme_dir / relative).is_file():
                raise ThemePackError(
                    f"{group_name}.{slot} references missing file: {relative}"
                )

    css_path = theme_dir / "theme.css"
    if not css_path.is_file():
        raise ThemePackError("missing theme.css")
    css = css_path.read_text(encoding="utf-8")
    forbidden = ("@import", "http:", "https:", "javascript:", "file:")
    present = [item for item in forbidden if item.lower() in css.lower()]
    if present:
        raise ThemePackError(
            "theme.css contains forbidden remote/import syntax: "
            + ", ".join(present)
        )
    scope = f'[data-t3-theme="{theme_id}"]'
    if scope not in css:
        raise ThemePackError(f"theme.css must contain the scope {scope}")
    if not (theme_dir / "SOURCES.md").is_file():
        warnings.append("SOURCES.md is missing")
    return warnings

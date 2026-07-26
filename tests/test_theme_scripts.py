from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "plugins/t3-skin/skills/build-t3-theme"
SCRIPTS = SKILL / "scripts"
FIXTURE = SKILL / "assets/tactical-command"
USA_94_FIXTURE = SKILL / "assets/usa-94-matchday"


class ThemeScriptTests(unittest.TestCase):
    def run_script(self, name: str, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPTS / name), *args],
            text=True,
            capture_output=True,
            check=False,
        )

    def test_tactical_fixture_is_valid(self) -> None:
        result = self.run_script(
            "validate_theme_pack.py", str(FIXTURE), "--json"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout)["valid"])

    def test_usa_94_fixture_is_valid(self) -> None:
        result = self.run_script(
            "validate_theme_pack.py", str(USA_94_FIXTURE), "--json"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout)["valid"])

    def test_request_inventory_extracts_urls(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "notes.md").write_text(
                "See https://example.com/design.\n", encoding="utf-8"
            )
            (root / "sample.png").write_bytes(b"not-a-real-image-but-an-input")
            result = self.run_script(
                "inspect_theme_request.py", str(root), "--json"
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual(payload["urls"], ["https://example.com/design"])
            self.assertEqual(payload["assets"][0]["path"], "sample.png")

    def test_rejects_remote_css(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for path in FIXTURE.rglob("*"):
                if path.is_file():
                    destination = root / path.relative_to(FIXTURE)
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    destination.write_bytes(path.read_bytes())
            css = root / "theme.css"
            css.write_text(
                css.read_text(encoding="utf-8")
                + "\n@import url(https://example.com/x.css);\n",
                encoding="utf-8",
            )
            result = self.run_script("validate_theme_pack.py", str(root))
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("forbidden", result.stderr)

    def test_pack_is_deterministic_and_flat_rooted(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            first = Path(temporary) / "first.zip"
            second = Path(temporary) / "second.zip"
            for output in (first, second):
                result = self.run_script(
                    "pack_theme.py", str(FIXTURE), "--out", str(output)
                )
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            with zipfile.ZipFile(first) as archive:
                self.assertIn("theme.json", archive.namelist())
                self.assertNotIn("../theme.json", archive.namelist())

    def test_unpack_round_trip_and_reject_path_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            archive = root / "theme.zip"
            packed = self.run_script(
                "pack_theme.py", str(FIXTURE), "--out", str(archive)
            )
            self.assertEqual(packed.returncode, 0, packed.stderr)
            unpacked = self.run_script(
                "unpack_theme.py",
                str(archive),
                "--out-dir",
                str(root / "packs"),
            )
            self.assertEqual(unpacked.returncode, 0, unpacked.stderr)
            self.assertTrue((root / "packs/tactical-command/theme.json").is_file())

            unsafe = root / "unsafe.zip"
            with zipfile.ZipFile(unsafe, "w") as malicious:
                malicious.writestr("../escape.txt", "no")
            rejected = self.run_script(
                "unpack_theme.py",
                str(unsafe),
                "--out-dir",
                str(root / "bad"),
            )
            self.assertNotEqual(rejected.returncode, 0)
            self.assertFalse((root / "escape.txt").exists())


if __name__ == "__main__":
    unittest.main()

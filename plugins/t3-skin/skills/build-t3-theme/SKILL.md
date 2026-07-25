---
name: build-t3-theme
description: Build, revise, validate, package, and apply deep visual themes for the pingdotgg/t3code React/Electron application. Use when Codex needs to turn a folder of images, SVGs, fonts, notes, or public reference URLs into a T3 Code Theme Pack; add colors, typography, backgrounds, logos, key icon overrides, terminal/diff styling, or scoped component treatments; create a theme picker or single-theme Windows build; export/import a theme ZIP; or audit themed T3 Code changes after an upstream sync.
---

# Build T3 Theme

Turn a design-reference folder into an editable, accessible Theme Pack v1 and integrate it with a T3 Code source checkout. Preserve T3 Code behavior and layout unless the user explicitly requests structural changes.

## Core workflow

1. **Preflight**
   - For integration, build, or upstream-sync work, locate the T3 Code checkout, read its `AGENTS.md`, and confirm its worktree is clean or understood before editing.
   - For reference inspection, validation, or package-only work, a T3 Code checkout is not required.
   - Run `scripts/inspect_theme_request.py <reference-folder> --json` and review every supported local asset and public URL.
   - Treat missing GitHub authentication, Vite+, or build tools as setup blockers only for the steps that require them.

2. **Propose the concept**
   - Derive a palette, typography, surface treatment, imagery plan, key icon map, terminal/diff treatment, and dark-mode direction.
   - Prefer user assets, then generate original supporting raster artwork with the image-generation capability when available.
   - Never imitate a living artist or add recognizable protected logos, characters, or marks unless the user supplied them.
   - Present one concise concept and wait for approval before changing the T3 checkout.

3. **Build the pack**
   - Read `references/theme-pack-v1.md` completely.
   - Create `theme.json`, `theme.css`, `assets/`, and `SOURCES.md`.
   - Vendor runtime assets locally. Do not leave network URLs in CSS or manifest asset slots.
   - Scope CSS beneath `[data-t3-theme="<id>"]`; do not leak styles into other themes.
   - Require dark mode. Add light mode only when requested or naturally supported.
   - Keep functional text, focus, status, and controls accessible. Document approved decorative exceptions.

4. **Validate and preview**
   - Run `scripts/validate_theme_pack.py <theme-folder>`.
   - Follow the target checkout's focused test and integrated UI verification instructions.
   - Inspect sidebar, empty state, chat, composer, settings, terminal, diffs, dialogs, hover/focus, running/success/error states, and narrow desktop widths.
   - Fix errors before presenting the result; report warnings with concrete tradeoffs.

5. **Package or build**
   - Export with `scripts/pack_theme.py <theme-folder> --out <theme-id>.t3theme.zip`.
   - Import with `scripts/unpack_theme.py <archive> --out-dir <packs-folder>`.
   - For source integration, read `references/t3code-integration.md` completely.
   - For Windows artifacts, read `references/github-windows-build.md` completely.

## Upstream sync

- Fetch `upstream` only when requested.
- Integrate upstream into a dedicated branch and audit theme-provider, settings, icon, CSS-token, branding, and packaging touchpoints.
- Preserve user themes and assets.
- Stop on ambiguous conflicts and explain them; never discard or overwrite uncertain user changes.

## Safety and fallbacks

- Reject ZIP path traversal, symlinks, duplicate IDs, unsupported schema versions, missing local assets, and remote runtime assets.
- Fall back to T3 Code's existing icon when an override is absent.
- Fall back to the pack's dark mode when light mode is unsupported.
- Keep personalized or licensed assets in the private themed repository, not in this public plugin.
- Make branded desktop builds use a distinct app ID, product name, artifact name, and data directory so the official installation remains untouched.

# T3 Skin

T3 Skin is a Codex plugin for turning folders of visual references and public
URLs into deep, portable themes for
[T3 Code](https://github.com/pingdotgg/t3code).

It guides Codex through asset inventory, concept approval, original supporting
artwork, Theme Pack v1 generation, accessibility checks, T3 Code integration,
upstream compatibility audits, and isolated Windows desktop builds.

## Theme request

Put images, SVGs, fonts, and Markdown or text notes containing public reference
URLs in one folder. Invoke `$build-t3-theme`, provide that folder and a T3 Code
checkout, and approve the proposed direction.

The resulting pack contains:

```text
theme.json
theme.css
SOURCES.md
assets/
```

The plugin includes validation and deterministic ZIP packaging scripts plus an
original Tactical Command fixture.

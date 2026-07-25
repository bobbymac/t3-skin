# Theme Pack v1

## Layout

```text
<theme-id>/
├── theme.json
├── theme.css
├── SOURCES.md
└── assets/
```

The ZIP root must contain these entries directly. Runtime assets must be local files beneath `assets/`.

## Manifest

Required fields:

```json
{
  "schemaVersion": 1,
  "id": "lowercase-kebab-case",
  "name": "Human Name",
  "version": "1.0.0",
  "description": "Short description",
  "modes": ["dark"],
  "defaultMode": "dark",
  "tokens": {
    "dark": {
      "background": "#0b0d0c",
      "foreground": "#f0f4ea",
      "card": "#121612",
      "cardForeground": "#f0f4ea",
      "popover": "#151a15",
      "popoverForeground": "#f0f4ea",
      "primary": "#c9ff3d",
      "primaryForeground": "#101500",
      "secondary": "#20271e",
      "secondaryForeground": "#edf4e5",
      "muted": "#1a2019",
      "mutedForeground": "#aeb9a7",
      "accent": "#2d3828",
      "accentForeground": "#f4ffe7",
      "destructive": "#a92d2a",
      "destructiveForeground": "#fff7f6",
      "border": "#34402f",
      "input": "#3e4b38",
      "ring": "#c9ff3d",
      "info": "#54b8ff",
      "infoForeground": "#bce4ff",
      "success": "#73e28b",
      "successForeground": "#bdf6c9",
      "warning": "#ffca4a",
      "warningForeground": "#ffe4a1"
    }
  },
  "typography": {
    "sans": "system-ui, sans-serif",
    "mono": "Consolas, monospace"
  },
  "shape": {
    "radius": "0.5rem",
    "density": "comfortable"
  },
  "assets": {},
  "iconOverrides": {}
}
```

If `modes` includes `light`, `tokens.light` must contain the same required semantic token keys. `defaultMode` must be listed in `modes`.

Allowed asset slots:

- `appIcon`
- `wordmark`
- `splash`
- `sidebarBackdrop`
- `emptyState`
- `composerTexture`

Allowed key icon slots:

- `home`
- `newThread`
- `projects`
- `search`
- `terminal`
- `settings`
- `providerCodex`
- `providerClaude`
- `providerCursor`
- `providerOpenCode`
- `statusRunning`
- `statusSuccess`
- `statusError`

Asset and icon values must use normalized relative paths beginning with `assets/`. SVG, PNG, WebP, JPEG, ICO, WOFF, WOFF2, TTF, and OTF are supported.

## CSS contract

- Prefix every theme-specific selector with `[data-t3-theme="<theme-id>"]`.
- Use manifest tokens for functional colors and CSS for texture, imagery, shadows, component-specific treatments, and animations.
- Respect `prefers-reduced-motion`.
- Do not use `@import`, `http:`, `https:`, `javascript:`, or absolute filesystem URLs.
- Do not hide focus rings, status meaning, labels, or critical controls.

## Source notes

Record:

- Each local input filename used.
- Each public URL examined.
- Which assets were generated.
- Any license or attribution supplied by the user.
- Explicit accessibility exceptions.

# T3 Code integration

Apply the minimum stable layer to the current T3 Code checkout; inspect current symbols instead of assuming old paths.

1. Add a typed Theme Pack v1 manifest decoder and a build-time registry under `apps/web/src/themes/`.
2. Discover only committed packs. Do not execute theme-authored JavaScript.
3. Apply `data-t3-theme` and the existing `.dark` class before React mounts to prevent a flash.
4. Persist theme ID and mode in the themed application's isolated client storage.
5. Add an Appearance settings panel with pack selection and supported mode selection.
6. Route only key branding/navigation/provider/status icons through a semantic override component. Keep existing icons as fallbacks and retain accessible labels.
7. Map semantic manifest tokens to the existing CSS custom properties in `index.css`; keep the upstream default palette intact.
8. Load scoped pack CSS and local assets through Vite.
9. Add a library build and a single-theme build. The single build includes one pack and hides the picker.
10. Extend desktop branding through explicit build inputs, not ad hoc edits:
    - Theme ID and build mode.
    - Distinct app ID and product name.
    - Theme app icon and artifact name.
    - Isolated Electron user-data and T3 base-data directory.

Honor the checkout's `AGENTS.md`. Add focused unit tests and one integrated visual pass for every affected surface.

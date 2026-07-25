# GitHub Windows build

Use a private mirror named `bobbymac/t3code-skins` with:

- `origin` pointing to the private mirror.
- `upstream` pointing to `https://github.com/pingdotgg/t3code.git`.

Add a manual workflow with `theme_id` and `build_mode` (`library` or `single`) inputs.

Follow upstream's Windows packaging pattern:

1. Check out the selected ref with full history.
2. Set up Vite+ with `voidzero-dev/setup-vp`.
3. Validate the selected theme before compiling.
4. On Linux, build the x64 `node-pty` prebuild used by the Windows WSL backend and upload it as an intermediate artifact.
5. On `windows-2025`, install dependencies, download the WSL prebuild, run focused checks, and invoke the existing desktop artifact builder for Windows x64/NSIS with the theme inputs.
6. Do not enable signing in v1.
7. Upload the `.exe`, blockmap, and updater metadata as workflow artifacts. Do not publish a release or configure auto-update.

Use least-privilege workflow permissions (`contents: read`) and pin action major versions consistently with upstream.

# Release

## Version bump

1. `pyproject.toml`: `project.version` and `tool.flet.build_number`
2. `src/core/constants.py`: `APP_VERSION`, `APP_BUILD_NUMBER`
3. `version.json`: `version`, `build_number`, title and notes
4. Re-run the identity tests.

The app version and the binding version are separate. The app is `2.1.0`
(build 3); the binding is `0.9.9`, matching the engine pin.

## Artifacts

CI produces:

- `remade-ffmpeg-wheels`: cp314 Android wheels for `arm64-v8a` and `x86_64`
- `remade-ffmpeg-apk`: one APK per built ABI
- `remade-ffmpeg-wheel-linux` / `remade-ffmpeg-wheel-windows`: desktop cp314 wheels
- `remade-ffmpeg-desktop-linux` / `remade-ffmpeg-desktop-windows`: Flet desktop bundles
- `remade-ffmpeg-sources`: generated `THIRD-PARTY-SOURCES.md`

Every APK is checked for the `libremade_ffmpeg` extension and 16 KB ELF
alignment. The Rust dependency inventory is generated from
`cargo metadata --locked`; the Python inventory from `project.dependencies`.

## Licensing

- `LICENSES/Apache-2.0.txt` and `LICENSES/NOTICE-remade-ffmpeg.txt`
- mirrored in `src/LICENSES/` for the in-app screen
- in-app: Open-source licenses dialog with attribution, source offer, patent
  notice and every bundled text
- release bundle: `THIRD-PARTY-SOURCES.md`

Apache-2.0 has no written-offer requirement. The source-availability statement
still gives the repository tree and release URL and the three-year commitment.

## Later

The full studio, ads, update feed and AAB are added after the verification APK
passes. They use the same wheel and the same pinned engine.

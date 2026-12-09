# Architecture

## One repository

```text
native/       PyO3 crate (`remade-ffmpeg-pyo3`, module `remade_ffmpeg`)
src/          Flet app (`Remade FFmpeg`)
packaging/    Linux desktop entry/metainfo and Windows installer inputs
recipes/      Mobile Forge recipe
scripts/      Packaging, checksums, third-party inventory, ELF alignment
LICENSES/     Full texts; src/LICENSES is the in-app mirror
.github/      Quality, Android wheel, APK/AAB and desktop packaging jobs
```

The engine is `remade-ffmpeg` 0.9.9, pinned with `=0.9.9`. There is no CLI, no
subprocess and no vendored engine code. Updating the engine means changing the
pin, rebuilding the wheel and fixing whatever the exhaustive Rust mappings
report.

## Identity

The app is `ng.kiri.ffmpeg`, the bundle of the retired FFmpeg AV app. The old
PyAV app and this one are different products behind one Play identity; the old
source stays only as a design reference. AdMob reuses the retired app's ID,
which belongs to the same bundle.

## Layers

1. **Engine** — `rff` owns the registries, probe, target planning, transcode,
   demuxer/muxer traits, filters and resampler.
2. **Bindings** — `native/` maps the public engine types into Python classes,
   releases the GIL for blocking work, and converts `rff::core::Error` into a
   Python exception hierarchy.
3. **Service** — `src/services/engine_service.py` imports the extension once and
   runs self-tests in a worker thread. `preview_service.py` asks the engine for
   one-frame JPEG posters so the app never needs a second media engine.
4. **Media session** — `src/core/media.py` combines the probe with the full
   stream objects (`duration`, `nb_frames`, rotation, pixel/sample layout) into
   the facts every screen shows.
5. **Shell** — `src/app_shell.py` is built once. Navigation, notices, the Jobs
   chip and the banner update in place; the active screen is the only subtree
   that is replaced.
6. **Controller** — `src/app_controller.py` owns `AppState`, the serial
   `JobQueue`, media I/O, preview, settings, ads and navigation. Screens are
   functions over that controller.
7. **Capture** — `flet-camera` and `flet-audio-recorder` write a capture into the
   cache, show a review step, then hand the file to the same probe/transcode
   pipeline.

## Binding rules

- Every public field of the engine structs used by the app is mapped. Rust
  struct literals are exhaustive, so an upstream field addition fails the build
  until it is surfaced.
- Codec/container/target lists are never written by hand. `Engine.codecs()`,
  `formats()`, `format_matrix()`, `readable_extensions()`, `targets()` and
  `targets_for_streams()` read the registries.
- Convert/Remux/Trim/Filters/Extract consume the engine's `Plan`/`Target`
  output. A target's `StreamPlan.action` decides whether a stream is copied,
  transcoded or dropped; the UI surfaces the engine's notes instead of silently
  dropping streams or failing on a container that cannot carry them.
- Blocking calls (`probe*`, `transcode`, `self_test`, remux) run under
  `Python::detach`; Python progress callbacks re-enter with `Python::attach`.
- `transcode::run` in 0.9.9 has no progress or cancel token. The binding exposes
  it as-is. `RemuxJob` implements a real packet-copy loop over the public
  `Demuxer`/`Muxer` traits with progress and cancellation.
- `FilterChain` wraps the engine parser in a mutex because `rff_filter::Filter`
  is `Send` but not `Sync`, and PyO3 requires both.

## What the app deliberately does not show

Remade 0.9.9 has no concat/join, target-size two-pass compression, loudness/EQ,
live capture, image–sequence extraction, subtitle burning or attachments. There
are no engine screens for them. Capture and microphone recording are input
acquisition through Flet's Flutter extensions; they write a photo, video or WAV
into the cache and then hand that file to the same probe/transcode pipeline.
Upstream feature requests, not local reimplementations, cover the gaps.

## Android packaging

`flet build` reads only `project.dependencies` and
`tool.flet.android.dependencies`. It does not read `[tool.uv.sources]`. Therefore:

- Desktop/`.venv`: `uv` reads `[tool.uv.sources] remade-ffmpeg-pyo3 = { path =
  "native" }` and calls maturin through PEP 517.
- Android: Mobile Forge builds `arm64-v8a` and `x86_64`; CI passes the wheel
  directory through `PIP_FIND_LINKS`; Flet's pip step installs the matching
  `android_24_<abi>` tag. `armeabi-v7a` is excluded upstream: `rusty_h265-accel
  0.8.0` needs `AtomicU64`, absent on 32-bit ARM.

## Desktop packaging

- Linux: `scripts/package_linux.py` stages the Flet bundle under
  `/usr/lib/remade-ffmpeg`, adds the desktop entry/icon/metainfo and produces
  `.deb`, `.rpm` and `.tar.gz`. Runtime dependencies are declared in the script.
- Windows: `scripts/package_windows.py` produces a portable zip and an Inno
  Setup installer. Flet does not sign Windows binaries; the workflow has an
  optional Authenticode step gated on `WINDOWS_SIGNING_PFX_BASE64`. MSI/MSIX is
  not a trust shortcut; see `docs/windows-signing.md`.
- Checksums: `scripts/generate_checksums.py` writes `SHA256SUMS.txt` for every
  release asset.

## Update path

1. Bump the `remade-ffmpeg`, `rff-filter`, `rff-resample` and `rff-io` pins.
2. Type-check the crate; fix exhaustive mappings and new enum variants.
3. Rebuild the wheel in CI; bump `remade-ffmpeg-pyo3` and the app dependency.
4. Regenerate `THIRD-PARTY-SOURCES.md`; run the phone self-test.
5. Re-run the independent pre-ship verifier before tagging.

# Remade FFmpeg

A Flet studio for the **Remade With Rust** FFmpeg engine.

Remade FFmpeg is an independent, unofficial front-end. It is not affiliated with,
endorsed by, or sponsored by the FFmpeg project, Remade FFmpeg, Remade With Rust,
or Mata Network. FFmpeg is a trademark of Fabrice Bellard.

The engine is `remade-ffmpeg` 0.9.9, a clean-room Rust reimplementation of FFmpeg.
The app talks to it in-process through PyO3; there is no subprocess and no CLI
wrapper.

Platforms: Android (`arm64-v8a`, `x86_64`), Windows and Linux desktop. Apple
targets are excluded by project decision. The verification APK is the first
artifact, not the scope.

## Status

The app is `ng.kiri.ffmpeg` — the retired FFmpeg AV bundle, now built on the
Remade engine. The studio is engine-driven:

- Home, Inspector, Targets and Catalog read the live registries.
- Convert exposes the complete `OutputSpec` surface; Remux has real progress and
  cancellation; Trim and Filters run through the engine.
- Console is a notebook of editable command cells with plan review, Ctrl+Enter
  shortcuts and a real engine-output panel.
- Results preview images inline and play video/audio through `flet-video` and
  `flet-audio`. Camera and microphone capture feed the engine through
  `flet-camera` and `flet-audio-recorder`; capture is input acquisition, not an
  engine feature.
- Queue, history, onboarding, settings, licenses, Help and AdMob consent are
  wired.

Engine 0.9.9 has no concat/join, target-size two-pass compression, loudness/EQ,
capture, live recording, image-sequence extraction or subtitle burning. Those
screens are deliberately absent; they are added only when the engine adds the
capability.

The verification path remains available through Settings → Run engine self-test.

## Download

| Platform | Build |
|---|---|
| Android | [Google Play](https://play.google.com/store/apps/details?id=ng.kiri.ffmpeg) · per-ABI APKs from the App Build workflow |
| Windows | desktop bundle from the App Build workflow |
| Linux | desktop bundle from the App Build workflow |
| Source | [github.com/Nwokike/FFmpeg-rs](https://github.com/Nwokike/FFmpeg-rs) |

Android ships `arm64-v8a` and `x86_64` APKs. Apple targets are excluded.

## Development

```sh
uv sync
uv run flet run
uvx ruff@0.17.1 check src tests scripts
uvx ruff@0.17.1 format --check src tests scripts
uvx pytest -q
```

CI (`.github/workflows/app.yml`) runs the identity/AdMob guards, Ruff, pytest,
Cargo fmt/clippy, desktop wheels/bundles and Android wheels/APKs. The release
version is `2.0.0` (build `2`); the Play listing is `ng.kiri.ffmpeg`.

## Android ABIs

Built for `arm64-v8a` and `x86_64`.

`armeabi-v7a` is excluded, not silently skipped: `rusty_h265-accel 0.8.0` uses
`std::sync::atomic::AtomicU64`, which `arm-linux-androideabi` does not provide.
The choice is to ship the two ABIs that compile rather than patch or fork the
engine or remove HEVC support. The exclusion is declared in the Mobile Forge
recipe and the tests enforce that the app and recipe agree.

## Desktop media playback

`pyproject.toml` sets `desktop_flavor = "full"` so the Linux client contains
`flet-video` and `flet-audio`. The full client needs the system `libmpv` and
GStreamer libraries. On Debian 12+ / Ubuntu 24.04+:

```sh
sudo apt install libmpv2 gstreamer1.0-plugins-base gstreamer1.0-plugins-good
```

The light Flet client shows those controls as unknown controls; do not ship it.

## Structure

```text
src/        Flet app
native/     PyO3 bindings for remade-ffmpeg
recipes/    Mobile Forge recipe
LICENSES/   Full license texts
scripts/    Notices, release notes, ELF checks
```

## License

This app's source is licensed under Apache-2.0. It uses Remade FFmpeg
(Apache-2.0) by Remade With Rust / Mata Network.

- Remade FFmpeg upstream: https://github.com/Remade-With-Rust/remade_ffmpeg_rs
- This project: https://github.com/Nwokike/FFmpeg-rs
- The retired PyAV build is the `v1` history; this is the 2.x rewrite
- License texts: `LICENSES/` and in-app under Settings → About and support → Open-source licenses
- Third-party provenance: `THIRD-PARTY-SOURCES.md`

H.264/AAC and other codecs may require separate patent licenses. See the patent
notice in `THIRD-PARTY-SOURCES.md` and the in-app licenses screen.

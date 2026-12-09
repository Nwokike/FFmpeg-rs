<p align="center">
  <img src="src/assets/icon.svg" alt="Remade FFmpeg" width="140" />
</p>

<h1 align="center">Remade FFmpeg</h1>

<p align="center">
  A local-first media studio for Android, Windows and Linux, built with Flet and
  the <code>remade-ffmpeg</code> Rust engine.
</p>

<p align="center">
  <a href="https://play.google.com/store/apps/details?id=ng.kiri.ffmpeg"><img src="https://img.shields.io/badge/Google_Play-Android-3DDC84?style=for-the-badge&logo=google-play&logoColor=white" alt="Google Play" /></a>
  <a href="https://github.com/Nwokike/FFmpeg-rs/releases/latest"><img src="https://img.shields.io/badge/Download-APK-orange?style=for-the-badge&logo=android&logoColor=white" alt="Download APK" /></a>
  <a href="https://github.com/Nwokike/FFmpeg-rs/releases/latest"><img src="https://img.shields.io/badge/Download_Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white" alt="Windows" /></a>
  <a href="https://github.com/Nwokike/FFmpeg-rs/releases/latest"><img src="https://img.shields.io/badge/Download_Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black" alt="Linux" /></a>
  <img src="https://img.shields.io/badge/Built%20with-Flet%201.1.4-00B0FF?style=for-the-badge&logo=flutter&logoColor=white" alt="Flet" />
  <img src="https://img.shields.io/badge/Python-3.14-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Rust-PyO3-CE422B?style=for-the-badge&logo=rust&logoColor=white" alt="Rust" />
</p>

---

## Download

| Platform | Artifact | Notes |
| :--- | :--- | :--- |
| 🤖 **Android** | [Google Play](https://play.google.com/store/apps/details?id=ng.kiri.ffmpeg) | Recommended |
| | [`remade-ffmpeg-arm64-v8a.apk`](https://github.com/Nwokike/FFmpeg-rs/releases/latest/download/remade-ffmpeg-arm64-v8a.apk) | Almost all modern phones |
| | [`remade-ffmpeg-x86_64.apk`](https://github.com/Nwokike/FFmpeg-rs/releases/latest/download/remade-ffmpeg-x86_64.apk) | Emulators and Chromebooks |
| 🪟 **Windows x64** | [`RemadeFFmpeg-2.0.0-windows-x64-setup.exe`](https://github.com/Nwokike/FFmpeg-rs/releases/latest/download/RemadeFFmpeg-2.0.0-windows-x64-setup.exe) | Inno Setup installer · unsigned until code-signing is configured |
| | [`remade-ffmpeg-2.0.0-windows-x64-portable.zip`](https://github.com/Nwokike/FFmpeg-rs/releases/latest/download/remade-ffmpeg-2.0.0-windows-x64-portable.zip) | Portable bundle · unsigned until code-signing is configured |
| 🐧 **Linux x64** | [`RemadeFFmpeg_2.0.0_3_amd64.deb`](https://github.com/Nwokike/FFmpeg-rs/releases/latest/download/RemadeFFmpeg_2.0.0_3_amd64.deb) | Debian, Ubuntu, Mint, Pop!_OS |
| | [`RemadeFFmpeg-2.0.0-3.x86_64.rpm`](https://github.com/Nwokike/FFmpeg-rs/releases/latest/download/RemadeFFmpeg-2.0.0-3.x86_64.rpm) | Fedora, RHEL, openSUSE |
| | [`remade-ffmpeg-2.0.0-linux-x64.tar.gz`](https://github.com/Nwokike/FFmpeg-rs/releases/latest/download/remade-ffmpeg-2.0.0-linux-x64.tar.gz) | Universal portable bundle |
| 🔐 **Integrity** | [`SHA256SUMS.txt`](https://github.com/Nwokike/FFmpeg-rs/releases/latest/download/SHA256SUMS.txt) | Every release asset |

> **Windows trust:** Flet does not sign Windows builds. The installer is
> unsigned until a code-signing certificate is configured; SmartScreen will
> show an unknown-publisher warning. An MSI/MSIX would not fix that — signing
> does. See [Windows signing](docs/windows-signing.md).

### Install

```bash
# Debian / Ubuntu
sudo apt install ./RemadeFFmpeg_2.0.0_3_amd64.deb

# Fedora / RHEL
sudo dnf install ./RemadeFFmpeg-2.0.0-3.x86_64.rpm

# Portable Linux
tar -xzf remade-ffmpeg-2.0.0-linux-x64.tar.gz
./remade-ffmpeg/remade-ffmpeg
```

Linux packages declare the GTK, libmpv, GStreamer and ALSA runtime libraries
used by Flet's video and audio controls. The portable `.tar.gz` is the raw Flet
bundle: it does not install desktop-menu entries or runtime dependencies, so
use the `.deb`/`.rpm` for a normal desktop install.

---

## Screenshots

<table>
  <tr>
    <td width="50%"><img src="screenshots/home.png" width="420" alt="Home" /></td>
    <td width="50%"><img src="screenshots/source_sheet.png" width="420" alt="Source chooser" /></td>
  </tr>
  <tr>
    <td align="center"><em>Media-first Home: import, facts and tools</em></td>
    <td align="center"><em>One chooser for files, camera, mic and URL</em></td>
  </tr>
</table>

---

## What it does

- **One source chooser** — Files & gallery, Camera, Microphone or a URL from
  every media action. The options are filtered to what the chosen tool accepts.
- **See it before you touch it** — inline photos, video posters and playback,
  audio playback, duration, resolution, codecs, size and every stream field.
- **Convert** — every container, codec, pixel format and option the engine
  reports, with quality presets in front and full Advanced controls behind.
- **Compress** — WhatsApp 16 MB, Discord 25 MB, Email 10 MB or a custom target,
  with a single-pass bitrate budget and an honest “approximate” label.
- **Trim** — preview player, drag range, time fields, fast stream copy or a
  frame-accurate re-encode.
- **Filters** — rotate, flip, scale, crop, pad, pixel format/range, grayscale,
  negate, volume, resample and channel conversion; watermark via the engine's
  overlay graph.
- **Extract** — audio (MP3/M4A/AAC/FLAC/WAV/Opus/Vorbis where the engine has
  targets), a still frame, or an animated GIF.
- **Remux** — change container without re-encoding, with real progress and
  cancel.
- **Jobs, results and history** — serial queue, foreground notification,
  result preview, save/share/open, search, retry/delete/undo.
- **AdMob done properly** — UMP consent, a visible banner on the main tabs, and
  interstitials only at meaningful actions with a 60-second global cooldown.
- **Advanced** — the FFmpeg-style Console, engine catalog, target plans,
  self-test and diagnostics for power users.

## Engine truth

The app wraps `remade-ffmpeg` 0.9.9. Codecs, containers, targets, extensions and
filters come from the engine at runtime; nothing is hardcoded. The app does not
pretend the engine can do things it cannot:

- No concat / join
- No progress or cancel for transcode (remux does have both)
- No subtitle burn-in
- No loudness/EQ filters
- No image-sequence input
- No attachments

Those are engine capabilities, not UI toggles. Feature requests belong upstream.

## Architecture

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| Frontend | Flet 1.1.4 (Flutter) | Material interface on Android, Windows and Linux |
| Media engine | `remade-ffmpeg` 0.9.9 | Demux, decode, encode, filter, mux and stream copy |
| Bindings | PyO3 (`native/`) | In-process Python API; GIL released for engine work |
| Playback | `flet-video` + `flet-audio` | Source and result preview |
| Capture | `flet-camera` + `flet-audio-recorder` | Input acquisition |
| Storage | Flet tiered storage | Durable outputs in data, regenerable cache separately |

Outputs are written to app data, not throw-away cache. Clearing previews does
not delete a user's exports.

## Build from source

```bash
uv sync --group dev
uv run flet run
```

Quality gates:

```bash
uvx ruff@0.17.1 check src tests scripts
uvx ruff@0.17.1 format --check src tests scripts
uvx pytest -q
cargo fmt --manifest-path native/Cargo.toml -- --check
cargo clippy --manifest-path native/Cargo.toml --lib -- -D warnings
```

Release artifacts are built by `.github/workflows/app.yml` on a tag. Desktop
packaging lives in `scripts/package_linux.py` and `scripts/package_windows.py`;
checksums come from `scripts/generate_checksums.py`.

## Legal

Remade FFmpeg is an independent, unofficial front-end. It is not affiliated
with, endorsed by, or sponsored by the FFmpeg project, Remade FFmpeg, Remade
With Rust, or Mata Network. FFmpeg is a trademark of Fabrice Bellard. H.264,
H.265, AAC and other codecs may require separate patent licenses in some
jurisdictions; this app does not grant those rights. See the in-app licenses for
every bundled component.

<p align="center">
  <img src="src/assets/icon.svg" alt="Remade FFmpeg" width="140" />
</p>

<h1 align="center">Remade FFmpeg</h1>

<p align="center">
  On-device media studio built with Python and Flet — a one-to-one wrap of the
  <code>remade-ffmpeg</code> Rust engine through PyO3.
</p>

<p align="center">
  <strong>App:</strong> Remade FFmpeg · <strong>Version:</strong> 2.0.0 (build 2) ·
  <strong>Identity:</strong> ng.kiri.ffmpeg · <strong>Repository:</strong> FFmpeg-rs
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

| Platform | Download | Notes |
| :---: | :---: | :--- |
| 🤖 **Android** | [![Play Store](https://img.shields.io/badge/Google_Play-414141?style=flat-square&logo=google-play&logoColor=white)](https://play.google.com/store/apps/details?id=ng.kiri.ffmpeg) | Recommended for Android phones |
| 🪟 **Windows** | [Download Windows](https://github.com/Nwokike/FFmpeg-rs/releases/latest) | Flet desktop bundle |
| 🐧 **Linux** | [Download Linux](https://github.com/Nwokike/FFmpeg-rs/releases/latest) | Flet full desktop bundle |

### Android Architecture Build Splits

| Variant | Download | Notes |
| :--- | :---: | :--- |
| 📱 **ARM64** (most phones) | [**remade-ffmpeg-arm64-v8a.apk**](https://github.com/Nwokike/FFmpeg-rs/releases/latest/download/remade-ffmpeg-arm64-v8a.apk) | Modern 64-bit Android devices |
| 💻 **x86_64** (emulators/Chromebooks) | [**remade-ffmpeg-x86_64.apk**](https://github.com/Nwokike/FFmpeg-rs/releases/latest/download/remade-ffmpeg-x86_64.apk) | Android emulators & Chromebooks |

`armeabi-v7a` is excluded, not silently skipped: `rusty_h265-accel 0.8.0` uses
`AtomicU64`, which `arm-linux-androideabi` does not provide.

---

## Screenshots

<table>
  <tr>
    <td width="50%"><img src="screenshots/home.png" width="280" alt="Home" /></td>
    <td width="50%"><img src="screenshots/home_dark.png" width="280" alt="Home, dark mode" /></td>
  </tr>
  <tr>
    <td align="center"><em>Home: engine status and every studio tool</em></td>
    <td align="center"><em>Dark mode with the icon green</em></td>
  </tr>
</table>

<table>
  <tr>
    <td width="50%"><img src="screenshots/console.png" width="280" alt="Console" /></td>
    <td width="50%"><img src="screenshots/settings.png" width="280" alt="Settings" /></td>
  </tr>
  <tr>
    <td align="center"><em>Notebook console: edit, plan, run, real output</em></td>
    <td align="center"><em>Settings: theme, updates, notifications and support</em></td>
  </tr>
</table>

---

## Features

- **Engine-Driven UI** — Home, Inspector, Targets and Catalog read the live engine registries. Nothing is hardcoded.
- **Target-Aware Convert** — Uses the engine's `Target` stream plans; declared drops are surfaced and applied instead of failing at the muxer.
- **Remux with Real Progress** — Stream copy with real progress and cancellation.
- **Trim & Filters** — Engine trim window, scale, crop, rotate, color, volume and resample chains.
- **Notebook Console** — Editable FFmpeg-style command cells, plan review, real output panel and `Ctrl+Enter` shortcuts.
- **Media Preview** — Inline images, `flet-video` playback and `flet-audio` playback for completed outputs.
- **Camera & Microphone Capture** — Photo, video and WAV capture through `flet-camera` and `flet-audio-recorder`.
- **Background Jobs** — Serial queue, foreground-service notification, wakelock and completion alerts.
- **Local-First** — Media stays on the device. AdMob is consent-gated through UMP; no upload or subprocess.
- **Help & Diagnostics** — Searchable help, command examples, engine limits, licenses and “Report a problem”.

Engine 0.9.9 does not provide concat/join, target-size two-pass compression,
loudness/EQ, live capture, image-sequence extraction or subtitle burning. The
app does not recreate those features locally.

---

## Architecture

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Frontend** | Flet 1.1.4 (Flutter) | Cross-platform Material 3 interface |
| **Media Engine** | `remade-ffmpeg` 0.9.9 | Demux, decode, encode, filter, mux and stream copy |
| **Bindings** | PyO3 (`native/`) | In-process Python API; GIL released for engine work |
| **Playback** | `flet-video` + `flet-audio` | Output preview |
| **Capture** | `flet-camera` + `flet-audio-recorder` | Input acquisition only |
| **Storage** | Flet tiered storage | Durable data, regenerable cache, temporary scratch |

---

## Legal Disclaimer

Remade FFmpeg is an independent, unofficial front-end. It is not affiliated with,
endorsed by, or sponsored by the FFmpeg project, Remade FFmpeg, Remade With Rust,
or Mata Network. FFmpeg is a trademark of Fabrice Bellard.

The engine is `remade-ffmpeg` 0.9.9 (Apache-2.0). This app's source is
Apache-2.0. License texts and third-party notices ship in `LICENSES/`,
`THIRD-PARTY-SOURCES.md` and in the app under **Settings → Open-source
licenses**. H.264/AAC and other codecs may require separate patent licenses;
see the in-app patent notice. Users are responsible for ensuring their use of
converted media complies with applicable copyright laws and platform terms.

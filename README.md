# Remade FFmpeg

A Flet studio for the **Remade With Rust** FFmpeg engine.

Remade FFmpeg is an independent, unofficial front-end. It is not affiliated with,
endorsed by, or sponsored by the FFmpeg project, Remade FFmpeg, Remade With Rust,
or Mata Network. FFmpeg is a trademark of Fabrice Bellard.

The engine is `remade-ffmpeg` 0.9.9, a clean-room Rust reimplementation of FFmpeg.
The app talks to it in-process through PyO3; there is no subprocess and no CLI
wrapper.

## Status

Verification build in progress. The first artifact is an APK that imports the
PyO3 module and runs a real WAV probe/transcode self-test on the device. The full
studio UI follows after that passes.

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
- This project: https://github.com/Nwokike/remade-ffmpeg
- License texts: `LICENSES/` and in-app under Settings → About → Open-source licenses
- Third-party provenance: `THIRD-PARTY-SOURCES.md`

H.264/AAC and other codecs may require separate patent licenses. See the patent
notice in `THIRD-PARTY-SOURCES.md` and the in-app licenses screen.

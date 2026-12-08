# remade-ffmpeg-pyo3

PyO3 bindings for [Remade FFmpeg](https://github.com/Remade-With-Rust/remade_ffmpeg_rs),
the clean-room Rust FFmpeg engine.

The Python module is `remade_ffmpeg`. It exposes the engine registries, probe,
target planning, transcoding, remuxing, filter validation and resampling
in-process; there is no CLI and no subprocess.

The crate pins `remade-ffmpeg = "=0.9.9"` and is built into the Flet app through
Mobile Forge. Licensed under Apache-2.0; see `../LICENSES/`.

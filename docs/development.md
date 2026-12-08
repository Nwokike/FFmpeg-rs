# Development

CI is the delivery path. Local commands are for editing, linting and running
the desktop UI; they are not how wheels or APKs are produced.

## Python 3.14 virtualenv with the Rust extension

`uv` reads `[tool.uv.sources]` and builds `native/` through maturin's PEP 517
backend. This is the `.venv` path:

```sh
uv venv --python 3.14
uv sync --group dev
uv run flet run
```

After a Rust change:

```sh
uv sync --reinstall-package remade-ffmpeg-pyo3 --group dev
```

`native/pyproject.toml` uses `build-backend = "maturin"` and
`module-name = "remade_ffmpeg"`. A version-specific cp314 wheel is produced; no
`abi3`.


## Platforms

The app is not Android-only.

| Platform | Architecture | Package |
|---|---|---|
| Android | arm64-v8a, x86_64 | APK |
| Windows | x86_64 | Flet desktop bundle |
| Linux | x86_64 | Flet desktop bundle |
| Apple (iOS/macOS) | — | excluded by project decision |

The verification APK is the first artifact because it proves the Android wheel
and the engine on a real device. Desktop is a first-class target and uses the
same `native/` crate; only the wheel target changes.

## Local UI loop (no Android build)

Flet is the app framework; Flutter is the rendering client. `flutter run` on the
generated shell does not include the Python runtime or site-packages. Use Flet:

```sh
uv sync                 # builds the Linux cp314 extension into .venv once
uv run flet run         # desktop window, hot reload for Python edits
```

`pyproject.toml` sets `desktop_flavor = "full"` so the desktop client includes
`flet-video` and `flet-audio`. Linux needs `libmpv` and GStreamer installed
(`libmpv2`, `gstreamer1.0-plugins-base`, `gstreamer1.0-plugins-good`). The light
client renders those controls as unknown and is not the supported dev client.

`.python-version` pins the local interpreter to 3.14. If `uv` picked 3.15, remove
`.venv` and `uv sync` again. A Rust change needs:

```sh
uv sync --reinstall-package remade-ffmpeg-pyo3
```

The first native build is the slow part; after it, Python-only iteration is hot
reload, no Gradle, no APK.

`flet run --android` serves the app to the Flet mobile client over the network.
The Python process and the native extension still run on the host, so it tests
UI and Python logic on a phone, not the Android wheel or ABI. `flet build apk` is
the only way to test the Android `.so`.

## Wheels without PyPI

The engine is not yours to publish. The binding wheel is your build artifact;
it does not need PyPI.

CI builds a cp314 Linux wheel and a cp314 Windows wheel, and the matching
`flet build linux` / `flet build windows` bundles. Download the matching wheel
from the workflow artifact (or a GitHub Release once attached) and install it
into the venv:

```sh
uv pip install --python .venv/bin/python ./remade_ffmpeg_pyo3-0.9.9-*.whl
uv run --no-sync flet run
```

`--no-sync` stops uv from replacing the installed wheel with a local build.
On Windows use `.venv\Scripts\python.exe`.

For Android, the same idea applies: the Mobile Forge wheels are downloaded by
CI and passed through `PIP_FIND_LINKS`; they are not published to PyPI.

## Android wheel

`flet build` does not read `[tool.uv.sources]`. It hands the literal
`project.dependencies` pins to serious-python's pip step, which resolves them
from `PIP_FIND_LINKS`. That is why the Android path always uses Mobile Forge
wheels:

```sh
git clone https://github.com/flet-dev/mobile-forge.git
source mobile-forge/setup.sh 3.14 android
forge android remade-ffmpeg-pyo3
PIP_FIND_LINKS=dist flet build apk --yes
```

The recipe's `source.url` points at the CI-local HTTP server because Mobile
Forge's documented `source.path` is not implemented on `main` (verified
2026-12-08). The workflow stages `native/`, serves the tarball and replaces the
URL with `source.path` once upstream supports it. Do not vendor the crate or
patch Mobile Forge locally.

## Checks

```sh
uvx ruff@0.17.1 check src tests scripts
uvx ruff@0.17.1 format --check src tests scripts
uvx pytest -q
cargo fmt --manifest-path native/Cargo.toml -- --check
cargo clippy --manifest-path native/Cargo.toml --lib -- -D warnings
```

The quality job runs the same set before any wheel or APK job.

## Toolchain

- Python 3.14 (host and packaged runtime)
- Rust stable, MSRV 1.85
- Flet 1.1.4, Flet CLI 1.1.4
- Mobile Forge pinned in the workflow
- Android NDK r27d, Rust targets `aarch64-linux-android`,
  `x86_64-linux-android`

## Excluded ABI

`armeabi-v7a` is excluded in `recipes/remade-ffmpeg-pyo3/meta.yaml`.
`rusty_h265-accel 0.8.0` uses `std::sync::atomic::AtomicU64`, which 32-bit ARM
does not provide. The app targets `arm64-v8a` and `x86_64`; both the recipe and
the tests enforce that agreement. Re-adding 32-bit requires an upstream engine
fix, not a local patch.

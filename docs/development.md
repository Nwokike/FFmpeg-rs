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

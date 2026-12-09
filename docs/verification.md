# Verification APK

The APK is the full studio, signed with a CI verification key. It exists to prove
the PyO3 engine and the Flet UI on the phone before Play signing.

## What it proves

1. `remade_ffmpeg` imports from the bundled Android extension.
2. The engine registries load (`codecs()`, `formats()`, `matrix()`).
3. **Advanced → Run self-test** writes a synthetic WAV, probes it, plans
   targets, transcodes it to FLAC and re-probes the result. Every step and every
   error appears below the button.
4. Home, History, Inspector, Targets, Catalog, Convert, Compress, Trim, Filters,
   Extract, Remux, Watermark, Console and Settings render and use the engine.

There is no separate verification screen anymore; the self-test is part of
Advanced.

## Identity

The app is `ng.kiri.ffmpeg`, taking over the retired FFmpeg AV bundle. The old
app and this one cannot be installed side by side. Uninstall the old
`ng.kiri.ffmpeg` before installing a verification APK signed with the CI key.

| Phone CPU | APK |
|---|---|
| Almost all modern phones | `arm64-v8a` |
| x86_64 emulators / rare devices | `x86_64` |

`armeabi-v7a` is not built: `rusty_h265-accel 0.8.0` needs `AtomicU64`, which
`arm-linux-androideabi` does not provide.

## Result

- Green self-test: module loaded, FLAC re-probe printed.
- Red self-test: copy the text from Advanced; `adb logcat` also carries Python
  stderr.
- The console refuses unsupported flags by name instead of silently dropping
  them.

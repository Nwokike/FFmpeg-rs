# Verification APK

The first artifact is a per-ABI APK that proves the PyO3 extension loads and
the engine runs on the phone.

## What it does

1. Imports `remade_ffmpeg` and reports `RFF_VERSION`.
2. Reads the codec and container registries.
3. Runs `Engine.self_test(directory)`:
   - writes a synthetic 8 kHz mono WAV,
   - probes it and checks the `wav` format,
   - plans output targets and requires `flac`,
   - transcodes WAV → FLAC with the FLAC encoder,
   - re-probes the FLAC file.
4. Shows every step and every error in the log box. A failed import shows the
   full Python traceback instead.

The expected engine version is `0.9.9`. Codec and container counts are whatever
the registries return; they are not hardcoded.

## Install

Download the APK matching the phone:

| Phone CPU | APK |
|---|---|
| Almost all modern phones | `arm64-v8a` |
| x86_64 emulators / rare devices | `x86_64` |

`armeabi-v7a` is not built. It is excluded in the Mobile Forge recipe because
`rusty_h265-accel 0.8.0` needs `AtomicU64`, which `arm-linux-androideabi` does
not provide. Patching the engine or dropping HEVC to keep 32-bit would be worse
than shipping the two ABIs that compile.

The APK is signed with a CI verification key, not the Play key. Uninstall any
earlier build with the same bundle id (`ng.kiri.remadeffmpeg`) before installing.

## Result

- Green status: module loaded, self-test passed, FLAC re-probe printed.
- Red status: copy the traceback from the log box. `adb logcat` also carries the
  Python stderr on debug builds.

No UI work beyond this screen is accepted until the on-device self-test passes.

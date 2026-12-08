# Third-Party Sources — Remade FFmpeg v2.0.0 (Build 2)

This application uses Remade FFmpeg under the Apache License 2.0.

## Source availability

Complete source for this application, its PyO3 bindings, the Mobile Forge
recipe and build scripts is available at:

- Repository: https://github.com/Nwokike/FFmpeg-rs
- Releases: https://github.com/Nwokike/FFmpeg-rs/releases/latest

## Engine

| Component | Version | License | Upstream |
|---|---|---|---|
| Remade FFmpeg (`remade-ffmpeg`, library `rff`) | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| PyO3 bindings (`remade-ffmpeg-pyo3`) | 0.9.9 | Apache-2.0 | https://github.com/Nwokike/FFmpeg-rs |

## Native Android wheel

| Artifact | Python | ABIs | License |
|---|---|---|---|
| remade-ffmpeg-pyo3 | 3.14 (cp314) | arm64-v8a, x86_64 | Apache-2.0 |

## Python dependencies

| Package | Requirement | Installed | License |
|---|---|---|---|
| flet | flet==1.1.4 | 1.1.4 | Apache-2.0 |
| flet-ads | flet-ads==1.1.4 | 1.1.4 | Apache-2.0 |
| flet-audio | flet-audio==1.1.4 | 1.1.4 | Apache-2.0 |
| flet-audio-recorder | flet-audio-recorder==1.1.4 | 1.1.4 | Apache-2.0 |
| flet-camera | flet-camera==1.1.4 | 1.1.4 | Apache-2.0 |
| flet-notifications | flet-notifications==1.1.4 | 1.1.4 | Apache-2.0 |
| flet-permission-handler | flet-permission-handler==1.1.4 | 1.1.4 | Apache-2.0 |
| flet-video | flet-video==1.1.4 | 1.1.4 | Apache-2.0 |
| httpx | httpx==0.29.0 | 0.29.0 | BSD-3-Clause |
| remade-ffmpeg-pyo3 | remade-ffmpeg-pyo3==0.9.9 | 0.9.9 | Apache-2.0 |

## Rust dependencies

| Crate | Version | License | Repository |
|---|---|---|---|
| aead | 0.5.2 | MIT OR Apache-2.0 | https://github.com/RustCrypto/traits |
| aes | 0.8.4 | MIT OR Apache-2.0 | https://github.com/RustCrypto/block-ciphers |
| aes-gcm | 0.10.3 | Apache-2.0 OR MIT | https://github.com/RustCrypto/AEADs |
| aligned | 0.4.3 | MIT OR Apache-2.0 | https://github.com/rust-embedded-community/aligned |
| aligned-vec | 0.6.4 | MIT | https://github.com/sarah-ek/aligned-vec/ |
| alloc-no-stdlib | 2.0.4 | BSD-3-Clause | https://github.com/dropbox/rust-alloc-no-stdlib |
| alloc-stdlib | 0.2.4 | BSD-3-Clause | https://github.com/dropbox/rust-alloc-no-stdlib |
| anyhow | 1.0.105 | MIT OR Apache-2.0 | https://github.com/dtolnay/anyhow |
| arbitrary | 1.5.0 | MIT OR Apache-2.0 | https://github.com/rust-fuzz/arbitrary/ |
| arg_enum_proc_macro | 0.3.4 | MIT | https://github.com/lu-zero/arg_enum_proc_macro |
| arrayvec | 0.7.9 | MIT OR Apache-2.0 | https://github.com/bluss/arrayvec |
| as-slice | 0.2.1 | MIT OR Apache-2.0 | https://github.com/japaric/as-slice |
| assert_matches | 1.5.0 | MIT/Apache-2.0 | https://github.com/murarth/assert_matches |
| atomig | 0.4.3 | MIT/Apache-2.0 | https://github.com/LukasKalbertodt/atomig/ |
| atomig-macro | 0.4.0 | MIT/Apache-2.0 | https://github.com/LukasKalbertodt/atomig/ |
| autocfg | 1.5.1 | Apache-2.0 OR MIT | https://github.com/cuviper/autocfg |
| av-data | 0.4.4 | MIT | - |
| av-scenechange | 0.14.1 | MIT | https://github.com/rust-av/av-scenechange |
| av1-grain | 0.2.5 | BSD-2-Clause | https://github.com/rust-av/av1-grain |
| base16ct | 0.2.0 | Apache-2.0 OR MIT | https://github.com/RustCrypto/formats/tree/master/base16ct |
| base64ct | 1.8.3 | Apache-2.0 OR MIT | https://github.com/RustCrypto/formats |
| bitflags | 1.3.2 | MIT/Apache-2.0 | https://github.com/bitflags/bitflags |
| bitflags | 2.13.2 | MIT OR Apache-2.0 | https://github.com/bitflags/bitflags |
| bitstream-io | 4.10.0 | MIT/Apache-2.0 | https://github.com/tuffy/bitstream-io |
| block-buffer | 0.10.4 | MIT OR Apache-2.0 | https://github.com/RustCrypto/utils |
| brotli-decompressor | 5.0.3 | BSD-3-Clause/MIT | https://github.com/dropbox/rust-brotli-decompressor |
| built | 0.8.1 | MIT | https://github.com/lukaslueg/built |
| bumpalo | 3.20.4 | MIT OR Apache-2.0 | https://github.com/fitzgen/bumpalo |
| byte-slice-cast | 1.2.3 | MIT | https://github.com/sdroege/bytes-num-slice-cast |
| bytemuck | 1.25.2 | Zlib OR Apache-2.0 OR MIT | https://github.com/Lokathor/bytemuck |
| byteorder | 1.5.1 | Unlicense OR MIT | https://github.com/BurntSushi/byteorder |
| byteorder-lite | 0.1.0 | Unlicense OR MIT | https://github.com/image-rs/byteorder-lite |
| bytes | 1.12.2 | MIT | https://github.com/tokio-rs/bytes |
| cc | 1.13.0 | MIT OR Apache-2.0 | https://github.com/rust-lang/cc-rs |
| cfg-if | 1.0.5 | MIT OR Apache-2.0 | https://github.com/rust-lang/cfg-if |
| chacha20 | 0.9.1 | Apache-2.0 OR MIT | https://github.com/RustCrypto/stream-ciphers |
| chacha20poly1305 | 0.10.1 | Apache-2.0 OR MIT | https://github.com/RustCrypto/AEADs/tree/master/chacha20poly1305 |
| cipher | 0.4.4 | MIT OR Apache-2.0 | https://github.com/RustCrypto/traits |
| const-oid | 0.9.6 | Apache-2.0 OR MIT | https://github.com/RustCrypto/formats/tree/master/const-oid |
| core-foundation | 0.10.1 | MIT OR Apache-2.0 | https://github.com/servo/core-foundation-rs |
| core-foundation-sys | 0.8.7 | MIT OR Apache-2.0 | https://github.com/servo/core-foundation-rs |
| cpufeatures | 0.2.17 | MIT OR Apache-2.0 | https://github.com/RustCrypto/utils |
| crc32fast | 1.5.6 | MIT OR Apache-2.0 | https://github.com/srijs/rust-crc32fast |
| crossbeam-deque | 0.8.8 | MIT OR Apache-2.0 | https://github.com/crossbeam-rs/crossbeam |
| crossbeam-epoch | 0.9.21 | MIT OR Apache-2.0 | https://github.com/crossbeam-rs/crossbeam |
| crossbeam-utils | 0.8.23 | MIT OR Apache-2.0 | https://github.com/crossbeam-rs/crossbeam |
| crypto-bigint | 0.5.5 | Apache-2.0 OR MIT | https://github.com/RustCrypto/crypto-bigint |
| crypto-common | 0.1.7 | MIT OR Apache-2.0 | https://github.com/RustCrypto/traits |
| ctr | 0.9.2 | MIT OR Apache-2.0 | https://github.com/RustCrypto/block-modes |
| curve25519-dalek | 4.1.3 | BSD-3-Clause | https://github.com/dalek-cryptography/curve25519-dalek/tree/main/curve25519-dalek |
| curve25519-dalek-derive | 0.1.1 | MIT/Apache-2.0 | https://github.com/dalek-cryptography/curve25519-dalek |
| der | 0.7.10 | Apache-2.0 OR MIT | https://github.com/RustCrypto/formats/tree/master/der |
| digest | 0.10.7 | MIT OR Apache-2.0 | https://github.com/RustCrypto/traits |
| ecdsa | 0.16.9 | Apache-2.0 OR MIT | https://github.com/RustCrypto/signatures/tree/master/ecdsa |
| ed25519 | 2.2.3 | Apache-2.0 OR MIT | https://github.com/RustCrypto/signatures/tree/master/ed25519 |
| ed25519-dalek | 2.2.0 | BSD-3-Clause | https://github.com/dalek-cryptography/curve25519-dalek/tree/main/ed25519-dalek |
| either | 1.19.0 | MIT OR Apache-2.0 | https://github.com/rayon-rs/either |
| elliptic-curve | 0.13.8 | Apache-2.0 OR MIT | https://github.com/RustCrypto/traits/tree/master/elliptic-curve |
| equator | 0.4.2 | MIT | https://github.com/sarah-ek/equator/ |
| equator-macro | 0.4.2 | MIT | https://github.com/sarah-ek/equator/ |
| ff | 0.13.1 | MIT/Apache-2.0 | https://github.com/zkcrypto/ff |
| fiat-crypto | 0.2.9 | MIT OR Apache-2.0 OR BSD-1-Clause | https://github.com/mit-plv/fiat-crypto |
| find-msvc-tools | 0.1.17 | MIT OR Apache-2.0 | https://github.com/rust-lang/cc-rs |
| generic-array | 0.14.7 | MIT | https://github.com/fizyk20/generic-array.git |
| getrandom | 0.2.17 | MIT OR Apache-2.0 | https://github.com/rust-random/getrandom |
| getrandom | 0.3.4 | MIT OR Apache-2.0 | https://github.com/rust-random/getrandom |
| getrandom | 0.4.4 | MIT OR Apache-2.0 | https://github.com/rust-random/getrandom |
| ghash | 0.5.1 | Apache-2.0 OR MIT | https://github.com/RustCrypto/universal-hashes |
| group | 0.13.0 | MIT/Apache-2.0 | https://github.com/zkcrypto/group |
| heck | 0.5.0 | MIT OR Apache-2.0 | https://github.com/withoutboats/heck |
| hkdf | 0.12.4 | MIT OR Apache-2.0 | https://github.com/RustCrypto/KDFs/ |
| hmac | 0.12.1 | MIT OR Apache-2.0 | https://github.com/RustCrypto/MACs |
| inout | 0.1.4 | MIT OR Apache-2.0 | https://github.com/RustCrypto/utils |
| interpolate_name | 0.2.4 | MIT | https://github.com/lu-zero/interpolate_name |
| itertools | 0.14.0 | MIT OR Apache-2.0 | https://github.com/rust-itertools/itertools |
| jobserver | 0.1.35 | MIT OR Apache-2.0 | https://github.com/rust-lang/jobserver-rs |
| jxl-bitstream | 1.1.0 | MIT OR Apache-2.0 | https://github.com/tirr-c/jxl-oxide.git |
| jxl-coding | 1.0.1 | MIT OR Apache-2.0 | https://github.com/tirr-c/jxl-oxide.git |
| jxl-color | 0.11.0 | MIT OR Apache-2.0 | https://github.com/tirr-c/jxl-oxide.git |
| jxl-frame | 0.13.3 | MIT OR Apache-2.0 | https://github.com/tirr-c/jxl-oxide.git |
| jxl-grid | 0.6.2 | MIT OR Apache-2.0 | https://github.com/tirr-c/jxl-oxide.git |
| jxl-image | 0.13.0 | MIT OR Apache-2.0 | https://github.com/tirr-c/jxl-oxide.git |
| jxl-jbr | 0.2.1 | MIT OR Apache-2.0 | https://github.com/tirr-c/jxl-oxide.git |
| jxl-modular | 0.11.3 | MIT OR Apache-2.0 | https://github.com/tirr-c/jxl-oxide.git |
| jxl-oxide | 0.12.6 | MIT OR Apache-2.0 | https://github.com/tirr-c/jxl-oxide.git |
| jxl-oxide-common | 1.0.0 | MIT OR Apache-2.0 | https://github.com/tirr-c/jxl-oxide.git |
| jxl-render | 0.12.4 | MIT OR Apache-2.0 | https://github.com/tirr-c/jxl-oxide.git |
| jxl-threadpool | 1.0.0 | MIT OR Apache-2.0 | https://github.com/tirr-c/jxl-oxide.git |
| jxl-vardct | 0.11.1 | MIT OR Apache-2.0 | https://github.com/tirr-c/jxl-oxide.git |
| lazy_static | 1.5.1 | MIT OR Apache-2.0 | https://github.com/rust-lang-nursery/lazy-static.rs |
| libc | 0.2.191 | MIT OR Apache-2.0 | https://github.com/rust-lang/libc |
| libfuzzer-sys | 0.4.13 | (MIT OR Apache-2.0) AND NCSA | https://github.com/rust-fuzz/libfuzzer |
| libm | 0.2.16 | MIT | https://github.com/rust-lang/compiler-builtins |
| lock_api | 0.4.14 | MIT OR Apache-2.0 | https://github.com/Amanieu/parking_lot |
| log | 0.4.35 | MIT OR Apache-2.0 | https://github.com/rust-lang/log |
| maybe-rayon | 0.1.1 | MIT | https://github.com/shssoichiro/maybe-rayon |
| memchr | 2.8.4 | Unlicense OR MIT | https://github.com/BurntSushi/memchr |
| new_debug_unreachable | 1.0.6 | MIT | https://github.com/mbrubeck/rust-debug-unreachable |
| no_std_io2 | 0.9.4 | Apache-2.0 OR MIT | https://github.com/wcampbell0x2a/no-std-io2 |
| nom | 8.0.0 | MIT | https://github.com/rust-bakery/nom |
| noop_proc_macro | 0.3.0 | MIT | https://github.com/lu-zero/noop_proc_macro |
| num-bigint | 0.4.8 | MIT OR Apache-2.0 | https://github.com/rust-num/num-bigint |
| num-bigint-dig | 0.8.6 | MIT/Apache-2.0 | https://github.com/dignifiedquire/num-bigint |
| num-derive | 0.4.2 | MIT OR Apache-2.0 | https://github.com/rust-num/num-derive |
| num-integer | 0.1.47 | MIT OR Apache-2.0 | https://github.com/rust-num/num-integer |
| num-iter | 0.1.46 | MIT OR Apache-2.0 | https://github.com/rust-num/num-iter |
| num-rational | 0.4.2 | MIT OR Apache-2.0 | https://github.com/rust-num/num-rational |
| num-traits | 0.2.19 | MIT OR Apache-2.0 | https://github.com/rust-num/num-traits |
| once_cell | 1.21.4 | MIT OR Apache-2.0 | https://github.com/matklad/once_cell |
| opaque-debug | 0.3.1 | MIT OR Apache-2.0 | https://github.com/RustCrypto/utils |
| openssl-probe | 0.2.2 | MIT OR Apache-2.0 | https://github.com/rustls/openssl-probe |
| p256 | 0.13.2 | Apache-2.0 OR MIT | https://github.com/RustCrypto/elliptic-curves/tree/master/p256 |
| p384 | 0.13.1 | Apache-2.0 OR MIT | https://github.com/RustCrypto/elliptic-curves/tree/master/p384 |
| parking_lot | 0.12.5 | MIT OR Apache-2.0 | https://github.com/Amanieu/parking_lot |
| parking_lot_core | 0.9.12 | MIT OR Apache-2.0 | https://github.com/Amanieu/parking_lot |
| paste | 1.0.15 | MIT OR Apache-2.0 | https://github.com/dtolnay/paste |
| pastey | 0.1.1 | MIT OR Apache-2.0 | https://github.com/as1100k/pastey |
| pem-rfc7468 | 0.7.0 | Apache-2.0 OR MIT | https://github.com/RustCrypto/formats/tree/master/pem-rfc7468 |
| pin-project-lite | 0.2.19 | Apache-2.0 OR MIT | https://github.com/taiki-e/pin-project-lite |
| pkcs1 | 0.7.5 | Apache-2.0 OR MIT | https://github.com/RustCrypto/formats/tree/master/pkcs1 |
| pkcs5 | 0.7.1 | Apache-2.0 OR MIT | https://github.com/RustCrypto/formats/tree/master/pkcs5 |
| pkcs8 | 0.10.2 | Apache-2.0 OR MIT | https://github.com/RustCrypto/formats/tree/master/pkcs8 |
| poly1305 | 0.8.0 | Apache-2.0 OR MIT | https://github.com/RustCrypto/universal-hashes |
| polyval | 0.6.2 | Apache-2.0 OR MIT | https://github.com/RustCrypto/universal-hashes |
| portable-atomic | 1.15.0 | Apache-2.0 OR MIT | https://github.com/taiki-e/portable-atomic |
| ppv-lite86 | 0.2.21 | MIT OR Apache-2.0 | https://github.com/cryptocorrosion/cryptocorrosion |
| primeorder | 0.13.6 | Apache-2.0 OR MIT | https://github.com/RustCrypto/elliptic-curves/tree/master/primeorder |
| proc-macro2 | 1.0.107 | MIT OR Apache-2.0 | https://github.com/dtolnay/proc-macro2 |
| profiling | 1.0.18 | MIT OR Apache-2.0 | https://github.com/aclysma/profiling |
| profiling-procmacros | 1.0.18 | MIT OR Apache-2.0 | https://github.com/aclysma/profiling |
| pyo3 | 0.30.1 | MIT OR Apache-2.0 | https://github.com/pyo3/pyo3 |
| pyo3-build-config | 0.30.1 | MIT OR Apache-2.0 | https://github.com/pyo3/pyo3 |
| pyo3-ffi | 0.30.1 | MIT OR Apache-2.0 | https://github.com/pyo3/pyo3 |
| pyo3-macros | 0.30.1 | MIT OR Apache-2.0 | https://github.com/pyo3/pyo3 |
| pyo3-macros-backend | 0.30.1 | MIT OR Apache-2.0 | https://github.com/pyo3/pyo3 |
| quick-error | 2.0.1 | MIT/Apache-2.0 | http://github.com/tailhook/quick-error |
| quote | 1.0.47 | MIT OR Apache-2.0 | https://github.com/dtolnay/quote |
| r-efi | 5.3.0 | MIT OR Apache-2.0 OR LGPL-2.1-or-later | https://github.com/r-efi/r-efi |
| r-efi | 7.2.0 | MIT OR Apache-2.0 OR LGPL-2.1-or-later | https://github.com/r-efi/r-efi |
| rand | 0.8.8 | MIT OR Apache-2.0 | https://github.com/rust-random/rand |
| rand | 0.9.5 | MIT OR Apache-2.0 | https://github.com/rust-random/rand |
| rand_chacha | 0.3.1 | MIT OR Apache-2.0 | https://github.com/rust-random/rand |
| rand_chacha | 0.9.0 | MIT OR Apache-2.0 | https://github.com/rust-random/rand |
| rand_core | 0.6.4 | MIT OR Apache-2.0 | https://github.com/rust-random/rand |
| rand_core | 0.9.5 | MIT OR Apache-2.0 | https://github.com/rust-random/rand |
| raw-cpuid | 11.6.0 | MIT | https://github.com/gz/rust-cpuid |
| rayon | 1.12.0 | MIT OR Apache-2.0 | https://github.com/rayon-rs/rayon |
| rayon-core | 1.13.0 | MIT OR Apache-2.0 | https://github.com/rayon-rs/rayon |
| redox_syscall | 0.5.18 | MIT | https://gitlab.redox-os.org/redox-os/syscall |
| remade-ffmpeg | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rfc6979 | 0.4.0 | Apache-2.0 OR MIT | https://github.com/RustCrypto/signatures/tree/master/rfc6979 |
| rff-codec | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-codec-aac | 1.1.37 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-codec-alac | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-codec-av2 | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-codec-avif | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-codec-exr | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-codec-flac | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-codec-gif | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-codec-h264 | 0.3.33 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-codec-hevc | 0.2.34 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-codec-jpeg | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-codec-jxl | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-codec-mp3 | 1.1.18 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-codec-opus | 0.3.33 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-codec-pcm | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-codec-png | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-codec-rawvideo | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-codec-vorbis | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-codec-vp9 | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-codec-webp | 0.2.37 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-core | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-filter | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-aiff | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-ass | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-av2f | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-avi | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-avif | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-caf | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-exr | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-flac | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-flv | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-gif | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-heif | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-hls | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-ivf | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-jpeg | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-jxl | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-mjpeg | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-mkv | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-mp3 | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-mp4 | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-ogg | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-png | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-rtp | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-srt | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-ts | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-wav | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-webp | 0.2.37 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-webvtt | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-format-y4m | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-io | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-resample | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-subtitle | 0.9.9 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rff-targets | 0.2.37 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| ring | 0.17.14 | Apache-2.0 AND ISC | https://github.com/briansmith/ring |
| rsa | 0.9.10 | MIT OR Apache-2.0 | https://github.com/RustCrypto/RSA |
| rustc_version | 0.4.1 | MIT OR Apache-2.0 | https://github.com/djc/rustc-version-rs |
| rustls | 0.23.48 | Apache-2.0 OR ISC OR MIT | https://github.com/rustls/rustls |
| rustls-native-certs | 0.8.5 | Apache-2.0 OR ISC OR MIT | https://github.com/rustls/rustls-native-certs |
| rustls-pki-types | 1.16.0 | MIT OR Apache-2.0 | https://github.com/rustls/pki-types |
| rustls-rustcrypto | 0.0.2-alpha | MIT OR Apache-2.0 | https://github.com/RustCrypto/rustls-rustcrypto |
| rustls-webpki | 0.102.8 | ISC | https://github.com/rustls/webpki |
| rustls-webpki | 0.103.17 | ISC | https://github.com/rustls/webpki |
| rustversion | 1.0.23 | MIT OR Apache-2.0 | https://github.com/dtolnay/rustversion |
| rusty-opus | 1.2.1 | BSD-3-Clause | https://github.com/Remade-With-Rust/rusty-opus |
| rusty_aac | 2.3.0 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rusty_av1d | 1.3.0 | BSD-2-Clause | https://github.com/Remade-With-Rust/rusty-av1-toolkit |
| rusty_av1e | 0.8.2 | BSD-2-Clause | https://github.com/Remade-With-Rust/rusty-av1-toolkit |
| rusty_av2d | 0.3.1 | BSD-2-Clause | https://github.com/Remade-With-Rust/rusty_av2d |
| rusty_av2f | 0.2.5 | MIT | https://github.com/Remade-With-Rust/rusty_av2f |
| rusty_exr | 0.2.4 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rusty_flac | 0.2.2 | Apache-2.0 | https://github.com/Remade-With-Rust/rusty_flac |
| rusty_gif | 0.1.3 | MIT OR Apache-2.0 | https://github.com/Remade-With-Rust/rusty_gif |
| rusty_h264 | 0.17.4 | BSD-2-Clause | https://github.com/remade-with-rust/rusty_h264 |
| rusty_h264-accel | 0.17.4 | BSD-2-Clause | https://github.com/remade-with-rust/rusty_h264 |
| rusty_h264-common | 0.17.4 | BSD-2-Clause | https://github.com/remade-with-rust/rusty_h264 |
| rusty_h264-decoder | 0.17.4 | BSD-2-Clause | https://github.com/remade-with-rust/rusty_h264 |
| rusty_h264-encoder | 0.17.4 | BSD-2-Clause | https://github.com/remade-with-rust/rusty_h264 |
| rusty_h265 | 0.8.0 | Apache-2.0 | https://github.com/Remade-With-Rust/rusty_h265 |
| rusty_h265-accel | 0.8.0 | Apache-2.0 | https://github.com/Remade-With-Rust/rusty_h265 |
| rusty_jpeg | 0.5.2 | (MIT OR Apache-2.0) AND IJG | https://github.com/Remade-With-Rust/rusty_jpeg |
| rusty_mp3 | 1.2.5 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rusty_png | 0.3.3 | MIT OR Apache-2.0 | https://github.com/Remade-With-Rust/rusty_png |
| rusty_vorbis | 0.1.5 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rusty_vp9 | 0.3.0 | Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rusty_webp | 0.5.0 | MIT OR Apache-2.0 | https://github.com/Remade-With-Rust/remade_ffmpeg_rs |
| rusty_zlib | 0.1.4 | Zlib | https://github.com/Remade-With-Rust/rusty_zlib |
| safe_arch | 0.7.4 | Zlib OR Apache-2.0 OR MIT | https://github.com/Lokathor/safe_arch |
| schannel | 0.1.30 | MIT | https://github.com/steffengy/schannel-rs |
| scopeguard | 1.2.0 | MIT OR Apache-2.0 | https://github.com/bluss/scopeguard |
| sec1 | 0.7.3 | Apache-2.0 OR MIT | https://github.com/RustCrypto/formats/tree/master/sec1 |
| security-framework | 3.7.0 | MIT OR Apache-2.0 | https://github.com/kornelski/rust-security-framework |
| security-framework-sys | 2.17.0 | MIT OR Apache-2.0 | https://github.com/kornelski/rust-security-framework |
| semver | 1.0.28 | MIT OR Apache-2.0 | https://github.com/dtolnay/semver |
| serde | 1.0.229 | MIT OR Apache-2.0 | https://github.com/serde-rs/serde |
| serde_core | 1.0.229 | MIT OR Apache-2.0 | https://github.com/serde-rs/serde |
| serde_derive | 1.0.229 | MIT OR Apache-2.0 | https://github.com/serde-rs/serde |
| sha2 | 0.10.9 | MIT OR Apache-2.0 | https://github.com/RustCrypto/hashes |
| shlex | 2.0.1 | MIT OR Apache-2.0 | https://github.com/comex/rust-shlex |
| signature | 2.2.0 | Apache-2.0 OR MIT | https://github.com/RustCrypto/traits/tree/master/signature |
| simd-adler32 | 0.3.10 | MIT | https://github.com/mcountryman/simd-adler32 |
| simd_helpers | 0.1.1 | MIT | https://github.com/lu-zero/simd_helpers |
| smallvec | 1.16.6 | MIT OR Apache-2.0 | https://github.com/smallvec/smallvec |
| spin | 0.9.9 | MIT | https://github.com/mvdnes/spin-rs.git |
| spki | 0.7.3 | Apache-2.0 OR MIT | https://github.com/RustCrypto/formats/tree/master/spki |
| stable_deref_trait | 1.2.1 | MIT OR Apache-2.0 | https://github.com/storyyeller/stable_deref_trait |
| static_assertions | 1.1.0 | MIT OR Apache-2.0 | https://github.com/nvzqz/static-assertions-rs |
| strum | 0.27.2 | MIT | https://github.com/Peternator7/strum |
| strum_macros | 0.27.2 | MIT | https://github.com/Peternator7/strum |
| subtle | 2.6.1 | BSD-3-Clause | https://github.com/dalek-cryptography/subtle |
| syn | 2.0.119 | MIT OR Apache-2.0 | https://github.com/dtolnay/syn |
| syn | 3.0.10 | MIT OR Apache-2.0 | https://github.com/dtolnay/syn |
| target-lexicon | 0.13.6 | Apache-2.0 WITH LLVM-exception | https://github.com/bytecodealliance/target-lexicon |
| thiserror | 2.0.21 | MIT OR Apache-2.0 | https://github.com/dtolnay/thiserror |
| thiserror-impl | 2.0.21 | MIT OR Apache-2.0 | https://github.com/dtolnay/thiserror |
| to_method | 1.1.0 | CC0-1.0 | https://github.com/whentze/to_method |
| tracing | 0.1.44 | MIT | https://github.com/tokio-rs/tracing |
| tracing-core | 0.1.36 | MIT | https://github.com/tokio-rs/tracing |
| typenum | 1.20.1 | MIT OR Apache-2.0 | https://github.com/paholg/typenum |
| unicode-ident | 1.0.27 | (MIT OR Apache-2.0) AND Unicode-3.0 | https://github.com/dtolnay/unicode-ident |
| universal-hash | 0.5.1 | MIT OR Apache-2.0 | https://github.com/RustCrypto/traits |
| untrusted | 0.9.0 | ISC | https://github.com/briansmith/untrusted |
| v_frame | 0.3.9 | BSD-2-Clause | https://github.com/rust-av/v_frame |
| version_check | 0.9.5 | MIT/Apache-2.0 | https://github.com/SergioBenitez/version_check |
| wasi | 0.11.1+wasi-snapshot-preview1 | Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT | https://github.com/bytecodealliance/wasi |
| wasip2 | 1.0.4+wasi-0.2.12 | Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT | https://github.com/bytecodealliance/wasi-rs |
| wasm-bindgen | 0.2.130 | MIT OR Apache-2.0 | https://github.com/wasm-bindgen/wasm-bindgen |
| wasm-bindgen-macro | 0.2.130 | MIT OR Apache-2.0 | https://github.com/wasm-bindgen/wasm-bindgen/tree/master/crates/macro |
| wasm-bindgen-macro-support | 0.2.130 | MIT OR Apache-2.0 | https://github.com/wasm-bindgen/wasm-bindgen/tree/main/crates/macro-support |
| wasm-bindgen-shared | 0.2.130 | MIT OR Apache-2.0 | https://github.com/wasm-bindgen/wasm-bindgen/tree/master/crates/shared |
| weezl | 0.1.12 | MIT OR Apache-2.0 | https://github.com/image-rs/weezl |
| wide | 0.7.33 | Zlib OR Apache-2.0 OR MIT | https://github.com/Lokathor/wide |
| windows-link | 0.2.1 | MIT OR Apache-2.0 | https://github.com/microsoft/windows-rs |
| windows-sys | 0.52.0 | MIT OR Apache-2.0 | https://github.com/microsoft/windows-rs |
| windows-sys | 0.61.2 | MIT OR Apache-2.0 | https://github.com/microsoft/windows-rs |
| windows-targets | 0.52.6 | MIT OR Apache-2.0 | https://github.com/microsoft/windows-rs |
| windows_aarch64_gnullvm | 0.52.6 | MIT OR Apache-2.0 | https://github.com/microsoft/windows-rs |
| windows_aarch64_msvc | 0.52.6 | MIT OR Apache-2.0 | https://github.com/microsoft/windows-rs |
| windows_i686_gnu | 0.52.6 | MIT OR Apache-2.0 | https://github.com/microsoft/windows-rs |
| windows_i686_gnullvm | 0.52.6 | MIT OR Apache-2.0 | https://github.com/microsoft/windows-rs |
| windows_i686_msvc | 0.52.6 | MIT OR Apache-2.0 | https://github.com/microsoft/windows-rs |
| windows_x86_64_gnu | 0.52.6 | MIT OR Apache-2.0 | https://github.com/microsoft/windows-rs |
| windows_x86_64_gnullvm | 0.52.6 | MIT OR Apache-2.0 | https://github.com/microsoft/windows-rs |
| windows_x86_64_msvc | 0.52.6 | MIT OR Apache-2.0 | https://github.com/microsoft/windows-rs |
| wit-bindgen | 0.57.1 | Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT | https://github.com/bytecodealliance/wit-bindgen |
| x25519-dalek | 2.0.1 | BSD-3-Clause | https://github.com/dalek-cryptography/curve25519-dalek/tree/main/x25519-dalek |
| y4m | 0.8.0 | MIT | https://github.com/image-rs/y4m.git |
| zerocopy | 0.7.35 | BSD-2-Clause OR Apache-2.0 OR MIT | https://github.com/google/zerocopy |
| zerocopy | 0.8.66 | BSD-2-Clause OR Apache-2.0 OR MIT | https://github.com/google/zerocopy |
| zerocopy-derive | 0.7.35 | BSD-2-Clause OR Apache-2.0 OR MIT | https://github.com/google/zerocopy |
| zerocopy-derive | 0.8.66 | BSD-2-Clause OR Apache-2.0 OR MIT | https://github.com/google/zerocopy |
| zeroize | 1.9.2 | Apache-2.0 OR MIT | https://github.com/RustCrypto/utils |
| zeroize_derive | 1.5.0 | Apache-2.0 OR MIT | https://github.com/RustCrypto/utils |

## Patent notice

Apache-2.0 includes a patent license from contributors for their contributed code. It does not grant third-party codec patents. H.264/AVC, H.265/HEVC, AAC and other codecs or containers may require separate patent licenses for encoding, decoding, distribution or use in some jurisdictions. Remade FFmpeg and this app do not grant those rights.

## License texts

Full texts are in `LICENSES/`, mirrored in `src/LICENSES/`, and shown in
the app under Open-source licenses.

## Disclaimer

Remade FFmpeg is an independent, unofficial Flet front-end. It is not affiliated with, endorsed by, or sponsored by the FFmpeg project, Remade FFmpeg, Remade With Rust, or Mata Network. FFmpeg is a trademark of Fabrice Bellard.

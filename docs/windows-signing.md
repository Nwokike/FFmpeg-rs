# Windows signing and SmartScreen

## Short answer

An MSI or MSIX is **not** a trust fix. Windows shows “Unknown publisher” and
SmartScreen warnings because the executable/installer is **unsigned**, not
because it is an `.exe`. Flet 1.1.4 does not produce MSI/MSIX packages or sign
Windows builds. The supported path is:

1. Build the portable bundle and the Inno Setup installer.
2. Authenticode-sign the application `.exe` and the installer `.exe`.
3. Timestamp both signatures.
4. Optionally build an MSIX *in addition* to the installer — it must still be
   signed, and non-Store MSIX still accumulates SmartScreen reputation.

No certificate means no trusted publisher, regardless of installer format.

## What the CI does

- `scripts/package_windows.py` produces:
  - `remade-ffmpeg-<version>-windows-x64-portable.zip`
  - `RemadeFFmpeg-<version>-windows-x64-setup.exe` (Inno Setup 6)
- The optional “Sign Windows artifacts” step runs only when
  `WINDOWS_SIGNING_PFX_BASE64` is configured. It signs every `dist/*.exe` with
  SHA-256 + RFC 3161 timestamping and verifies with `signtool verify /pa`.
- The portable zip is still unsigned unless the exe inside is signed; sign
  before zipping if that matters to you.

## Secrets

| Secret | Meaning |
| --- | --- |
| `WINDOWS_SIGNING_PFX_BASE64` | Base64 of a `.pfx` containing the code-signing certificate and private key |
| `WINDOWS_SIGNING_PFX_PASSWORD` | Password for the `.pfx` |

Generate the base64 on a trusted machine:

```bash
base64 -w0 cert.pfx > cert.pfx.b64
```

Never commit the PFX, password or base64 blob.

## Certificate options

1. **Azure Artifact Signing (formerly Trusted Signing)** — managed short-lived
   certificates, HSM-backed, CI integration. Microsoft documents a Basic tier
   around $10/month, with eligibility restrictions. This is the cleanest
   long-term CI option.
2. **OV code-signing certificate** — conventional purchase ($300–500/year);
   works with `signtool`; SmartScreen reputation builds with downloads.
3. **EV code-signing certificate** — historically faster SmartScreen
   reputation, higher cost and stricter identity/hardware requirements.
4. **SignPath for open source** — free for eligible OSS projects; verify
   current terms and SmartScreen behavior with SignPath.

## SmartScreen reality

Signing establishes the publisher identity. It does **not** guarantee an
immediate SmartScreen pass: Microsoft’s own MSIX signing documentation says
new non-Store apps can still warn until download history builds, typically
over several weeks. A signed installer removes “Unknown publisher”; SmartScreen
reputation follows.

## MSI / MSIX

- Flet 1.1.4 has no native MSI or MSIX target. Adding one requires a separate
  packaging project (WiX/MSIX Packaging Tool) and a signing certificate.
- MSIX must be signed to install outside Developer Mode; it does not bypass
  publisher trust.
- If a Store listing is the goal, submit the signed MSIX/MSIX bundle to the
  Store; Store-distributed packages are signed by Microsoft.

Do not claim “no SmartScreen warning” in the README until a signed build has
actually accumulated reputation. State the signing status honestly.

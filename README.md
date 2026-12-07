<div align="center">
  <img src="assets/logo.png" width="180" alt="SRecovery logo — iPhone recovery and diagnostics" />
  <h1>SRecovery</h1>
  <p><strong>iPhone Recovery &amp; iOS Diagnostics for Windows</strong></p>
  <p>Free utility · Windows 10/11 x64 · Developed by SalmanTSP</p>
  <p><a href="../../releases"><strong>⬇ Download SRecovery Setup</strong></a> · <a href="../../issues">Report an issue</a> · <a href="https://boosty.to/srecovery/donate">Support the project</a></p>
  <p>English · <a href="docs/README.ru.md">Русский</a> · <a href="docs/README.zh.md">简体中文</a> · <a href="docs/README.ar.md">العربية</a></p>
</div>

<img width="1680" height="1316" alt="image" src="https://github.com/user-attachments/assets/f2e93de4-6d9a-4ada-b9bd-43697420040e" />

## What is SRecovery?

SRecovery is a free, local Windows utility for iPhone recovery and diagnostics. It was created after a real iPhone 11 update failed with **restore error -100 / `failed to install splat`** and the phone became stuck in Recovery Mode. The underlying cause was insufficient space for the Cryptex SystemOS image, not a confirmed physical NAND fault.

It combines detailed Apple restore-log analysis, a patched idevicerestore workflow, firmware management and technician tools in one application. It prioritizes data preservation and avoids intentional full erasure in its recovery workflows. It is not an Apple product.

> **v1.2.1 — first public preview.** The original command-line method recovered one iPhone 11 with the user's data intact, as reported by the repairer. The new GUI and installer still need full native acceptance and real-device validation. Recovery is never guaranteed; failed updates and iOS cleanup may cause irreversible data loss. For irreplaceable data with no backup, consider a specialist. See [validation status](RELEASE_CHECKS.md) and [Windows checklist](WINDOWS_VALIDATION.md).

## Download and installation

1. Open [Releases](../../releases) and select the v1.2.1 preview release when it becomes available.
2. Download `SRecovery_Setup.exe` and `SHA256SUMS.txt` from **Assets**, not the automatically generated Source code ZIP.
3. Verify the SHA256 of the installer before running it. A checksum is not a publisher signature. The preview installer is unsigned unless the release notes explicitly state otherwise.
4. Install on Windows 10/11 x64. Microsoft Edge WebView2 Evergreen Runtime and Apple USB drivers are required; the restore engine is prepared separately by the application using MSYS2 and upstream sources. Internet is required for initial preparation and firmware downloads.
5. Open SRecovery and start with diagnostics, not recovery. See [user guide](docs/USER_GUIDE.md).

## Features

| Module | What it does |
| --- | --- |
| Smart Diagnostics | Analyses Apple/iTunes and 3uTools restore logs; provides evidence-based hints for errors -100, 1110, 14, 9, 4013/4014 and others. Error codes alone are not a hardware diagnosis. |
| Smart Recovery | Cryptex override for matching, confirmed full-storage Update failures; validates device, firmware, log and preflight; preserves interactive restore prompts. |
| Standard Update | Separate conservative update workflow without Cryptex override; requires matching evidence. |
| Panic Analyzer | Local analysis of panic-full and crash reports; diagnostic hints, not definitive hardware conclusions. |
| Device Toolbox | Device information, USB checks and targeted supported mode changes; some tools require a trusted Normal-mode device. |
| Firmware Center | IPSW inventory, firmware catalog, downloads/resume and integrity checks for supported workflows. |
| Backups | Encrypted local backups on accessible, trusted iPhones with encryption enabled. Recovery Mode does not provide access to user files for backup. |
| Service History | Local recovery history and diagnostic exports. |
| Updates | Release lookup once the official repository is configured; manual installer checks. No automatic update installation. |
| Languages | Russian, English, Simplified Chinese and Arabic (RTL). Technical logs remain in their original language. |

## iPhone error -100, full storage and Cryptex recovery

An `install_splat` failure can have different causes. In the case behind SRecovery, the Apple log specifically reported failed preallocation due to insufficient space. The 3uTools error alone was insufficient to diagnose it. SRecovery looks for supporting evidence rather than treating every -100 or 1110 error as a storage problem.

[Read the iPhone 11 case study and diagnostic details →](docs/ERROR-100-CRYPTEX.md)

## Privacy and support

Diagnostic processing is local. Network requests may contact Apple, GitHub, IPSW.me, dependency and firmware sources; Apple signing requests may include device identifiers. Do not upload unredacted logs, serial numbers, ECIDs, backups or customer information. See [privacy notes](docs/PRIVACY.md). For reproducible issues, use GitHub Issues with anonymised evidence.

SRecovery is free to use; donations are optional and do not unlock any features. [Support SalmanTSP on Boosty](https://boosty.to/srecovery/donate).

## Source code, building and attribution

- [Build instructions](BUILDING.md) · [Changelog](CHANGELOG.md) · [Release validation](RELEASE_CHECKS.md)
- Interface and automation: **SalmanTSP**.
- Original Cryptex method and patch: [Senne / 3SENN](https://github.com/3SENN/iphone-stuck-in-recovery-full-storage).
- Restore engine and libraries: [libimobiledevice / idevicerestore contributors](https://github.com/libimobiledevice/idevicerestore).
- Original SRecovery application files: [MIT license](LICENSE). Third-party software, patches, runtime dependencies and Apple firmware retain their own terms; see [third-party notices](THIRD_PARTY_NOTICES.txt).

Copyright © 2026 SalmanTSP. Not affiliated with or endorsed by Apple Inc.

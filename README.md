# LiteGPT

LiteGPT is an Android-first coding workspace adapted from the upstream AGENTCODI Package Edition. Device-debugging extensions are planned but are not yet present in the current APK.

## Included development tools

- Codex coding agent and project workspace.
- Built-in terminal and file browser.
- Code editor, Git and MCP tooling.
- Android-compatible ARM64 runtime.

## Android access

LiteGPT uses Android's supported permission model. The current repackaged APK has no Shizuku or Wireless ADB integration and no root access; its terminal is confined to the app's Android sandbox. Shizuku and user-authorized Wireless ADB are future source-build milestones, not current features. Root cannot be granted by an ordinary app. See [the Android diagnostics roadmap](docs/ANDROID_DIAGNOSTICS_ROADMAP_RU.md).

## Upstream and build provenance

- Upstream project: https://github.com/Mcpasi/AGENTCODI-Package-Edition
- Pinned source commit: `bbed70405ee47342a08dddee541c1057bbd81497`
- Repackaged upstream release: `v.0.2.2`
- Upstream APK SHA-256: `50a9392da96fc09aafff1dd6f7cb59d8268c2ac09a9c28159f1570304474d40e`

The verified LiteGPT APK is produced by decoding the checksum-pinned upstream APK, changing the display name to LiteGPT and application ID to `com.litegpt.mobile`, rebuilding, aligning and signing it. The package name and app label are verified with Android build tools; the APK signature is verified after signing. CI also checks the exact requested Android permission set and uploads a machine-readable permission audit.\n\nFor repeatable in-place APK updates, configure the GitHub Actions repository secrets `LITEGPT_KEYSTORE_BASE64` (base64-encoded private JKS/PKCS12 keystore) and `LITEGPT_KEYSTORE_PASSWORD`; optionally set `LITEGPT_KEY_PASSWORD` and the repository variable `LITEGPT_KEY_ALIAS`. Keep the keystore private and back it up securely. Without these secrets, CI uses a temporary signing key, so later APK updates may require uninstalling the previous build first.

**Important limitation:** this is a rebranded upstream release binary, not a fresh source compilation. Upstream coding, terminal, editor, Git and runtime behavior are retained. The app has not yet been installed and exercised on a physical Android device.

LiteGPT is an independent community adaptation, not an official OpenAI application. Preserve upstream licenses, notices and third-party source obligations; see `LITEGPT_NOTICES.md`.


## Russian-only interface and ChatGPT sign-in

The pinned upstream source now has a LiteGPT overlay that makes Russian the only selectable app language, declares the Android app locale as Russian, and adds a clear message when ChatGPT sign-in is attempted before the Codex runtime is ready. CI checks this source overlay against the pinned upstream tree.

**This source change is not yet present in the downloadable APK.** The current APK is still the verified repackage of the upstream release binary; the source build remains blocked by an unavailable upstream runtime dependency. Do not treat the Russian-only menu or the login guard as installed until a source-built APK passes CI and device testing. See [the Russian-only source patch](scripts/litegpt/apply_russian_only.py) and [ChatGPT sign-in troubleshooting](docs/OPENAI_SIGNIN_TROUBLESHOOTING_RU.md).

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

The verified LiteGPT APK is produced by decoding the checksum-pinned upstream APK, changing the display name to LiteGPT and application ID to `com.litegpt.mobile`, rebuilding, aligning and signing it. The package name and app label are verified with Android build tools; the APK signature is verified after signing.

**Important limitation:** this is a rebranded upstream release binary, not a fresh source compilation. Upstream coding, terminal, editor, Git and runtime behavior are retained. The app has not yet been installed and exercised on a physical Android device.

LiteGPT is an independent community adaptation, not an official OpenAI application. Preserve upstream licenses, notices and third-party source obligations; see `LITEGPT_NOTICES.md`.

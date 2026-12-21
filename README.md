# LiteGPT

LiteGPT is an Android-first coding and device-debugging workspace based on the upstream AGENTCODI Package Edition.

## Scope

- Keep the upstream Codex coding agent, workspace, editor, terminal, file browser, Git and MCP tooling.
- Focus the product identity and documentation on software development and Android debugging.
- Preserve upstream runtime, permission/approval controls, security checks and third-party notices.
- Use Android's supported permission model. Shizuku or Wireless ADB may extend device operations where supported; root is optional and cannot be granted by an ordinary app.

## Upstream

- Project: https://github.com/Mcpasi/AGENTCODI-Package-Edition
- Pinned source commit: `bbed70405ee47342a08dddee541c1057bbd81497`
- LiteGPT is an independent community adaptation, not an official OpenAI application.

The upstream source is kept as a pinned external dependency so upstream licenses, security fixes and source history remain traceable. The APK must not be described as built until a reproducible build and device checks pass.

## Build status

Branding overlay and source pin are being prepared. APK build is not yet verified. The upstream local build requires Linux x86_64, JDK 17, Android SDK Build Tools 35.0.0, NDK r28c, and verified upstream runtime/source inputs. Some inputs may require the upstream project's configured backup access.

See `LITEGPT_SOURCE.json` and `LITEGPT_NOTICES.md`.

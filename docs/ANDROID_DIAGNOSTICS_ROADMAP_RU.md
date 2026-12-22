# LiteGPT — Android device diagnostics roadmap

## Current verified APK boundary

The current LiteGPT APK is a package/name rebrand of the checksum-pinned AGENTCODI Package Edition 0.2.2 release. It is not a source rebuild. Its manifest requests only:

- INTERNET
- ACCESS_NETWORK_STATE
- WAKE_LOCK
- FOREGROUND_SERVICE
- FOREGROUND_SERVICE_SPECIAL_USE
- POST_NOTIFICATIONS

It does **not** integrate Shizuku, Wireless ADB, root, Android's Accessibility service, device-owner APIs, or privileged system APIs. Its terminal operates inside the app's Android sandbox and its own Arch Linux ARM environment. It cannot silently read arbitrary private data from other apps, change protected system settings, or grant itself additional permissions.

## Implementation sequence

1. **Read-only diagnostics (first source-build milestone)**
   - Android version, API level, ABI, memory/storage availability, battery state, network state.
   - App package/version, granted runtime permissions, app-private storage health.
   - Exportable diagnostic bundle with secrets, tokens, cookies, SSH keys and private app data excluded.
   - Explicit user action before sharing logs or reports.

2. **User-authorized file access**
   - Android Storage Access Framework document/tree picker.
   - Persisted URI grants only for folders the user explicitly selects.
   - Clear read/write indicators and safe path boundaries.

3. **Optional Shizuku bridge**
   - Integrate the official Shizuku API/library in a source-built version.
   - Detect whether Shizuku is installed and running; show setup instructions rather than pretending access exists.
   - Request Shizuku permission through its own authorization flow.
   - Expose a narrow allowlisted diagnostics/operations interface; require confirmation for destructive commands.
   - Never store or transmit Shizuku tokens or shell credentials.

4. **Optional Wireless debugging**
   - Use Android's supported pairing/authorization flow and the user-enabled Developer Options setting.
   - Never attempt to bypass pairing, authorization, lock-screen, or platform security controls.
   - Explain that Android may revoke the debugging session and require the user to pair again.

5. **Root (optional, detected only)**
   - Detect root availability without attempting to exploit or silently elevate.
   - Require explicit confirmation for every privileged action and provide a reversible/backup-aware workflow.

## Build gate

These features cannot be added to the already-built APK by changing documentation or its package label. They require a reproducible source build, an audited dependency chain, Android tests, and a new signed APK. The current upstream source build is blocked by an unavailable upstream runtime backup dependency. Until that is resolved, the existing APK must continue to be described as a repackaged upstream release.

## Release verification

Every repackaged APK must pass package ID, app label, signature, ARM64 library, SHA-256 and exact requested-permission checks. A permission-set change must fail CI until explicitly reviewed.

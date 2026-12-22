# LiteGPT — Shizuku bridge technical design

Status: design only. No Shizuku code is present in the released/repackaged APK.

## Dependency and integration contract

Use the official RikkaApps Shizuku API and provider artifacts from Maven Central. Pin one reviewed version in Gradle dependency verification metadata; do not use dynamic versions. The current upstream project uses a custom shell-based Android build rather than a conventional app Gradle module, so this integration belongs to a reproducible source-build branch and must not be injected into the existing release APK.

The app-side integration must:

1. Declare the official Shizuku provider using the final application ID authority ${applicationId}.shizuku, with the provider's documented protection permission.
2. Register binder-received and binder-dead listeners and remove them with the owning lifecycle.
3. Check Shizuku.pingBinder() before every privileged request.
4. Check Shizuku.checkSelfPermission() and request authorization only after a user presses an explicit “Connect Shizuku” action.
5. Check backend identity with Shizuku.getUid() and show whether the session is ADB shell (UID 2000) or root (UID 0). Never label ADB shell as root.
6. Re-check permission and binder state before each operation; handle binder death and authorization revocation without crashing.
7. Use a UserService only for operations that cannot be performed through ordinary public Android APIs. Give it a stable tag and version; implement its documented destroy transaction and cleanup.
8. Keep privileged operations behind a narrow, typed interface. No arbitrary shell command execution from chat output.

## Initial allowlist

Read-only:
- Android build/API and device ABI.
- Battery, memory and storage state available to the backend.
- Package names and versions visible to the current backend, with Android-version caveats.
- Installed app component state where the backend explicitly has permission.
- Basic system service state.

Write operations (confirmation required every time):
- Enable/disable a user-selected package component only after showing exact package/component and current/new state.
- Grant/revoke only specifically documented runtime permissions where the backend and Android version allow it.
- Force-stop a selected package only after confirmation.

Not included:
- Reading another app's private /data/user/0/... files.
- Extracting credentials, tokens, cookies, or private app databases.
- Bypassing screen lock, Android permission prompts, Shizuku authorization, SELinux, or bootloader protections.
- Silent package installation, background system-setting changes, or arbitrary command execution.
- Exploit-based privilege escalation.

## Wireless debugging setup

On Android 11+, the user can enable Developer Options > Wireless debugging and start Shizuku using its own pairing flow. LiteGPT must open Shizuku's official setup instructions, then re-check Binder availability. It must not attempt to pair or start the server without the user's explicit actions. On Android 10 and earlier, starting Shizuku without root normally requires a separate ADB host.

## Security and test requirements

- No secrets or Binder tokens in logs, exported diagnostics, analytics or crash reports.
- Binder callbacks are lifecycle-safe and idempotent.
- Reject every operation not in the allowlist.
- Destructive operations require a fresh confirmation bound to the exact target and arguments.
- Test no Shizuku installed, installed but stopped, binder startup, permission denied, permission granted, binder death, backend UID 2000, backend UID 0, and Android 16.
- Test that an ADB-backed Shizuku session cannot access private data belonging to another app.
- A release must include a permission/dependency audit and physical-device smoke test.

## Privilege boundary

Shizuku is a bridge to system APIs under either ADB-shell or root identity, not a universal sandbox escape. ADB-shell permissions vary by Android release and do not grant root or general access to other apps' private storage. The UI and assistant must report the actual backend identity and operation result, never imply that “all Android permissions” are available.

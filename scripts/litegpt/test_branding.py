#!/usr/bin/env python3
"""Fail closed if LiteGPT branding or upstream Android entry points drift."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
checks = {
    "scripts/build-debug-apk.sh": [
        'APP_NAME="LiteGPT"',
        'APP_ARTIFACT_NAME="LiteGPT"',
        'APP_ID="com.litegpt.mobile"',
    ],
    "modules/core/src/main/java/de/agentcodi/core/BuildIdentity.java": [
        'public static final String APP_NAME = "LiteGPT";',
        'public static final String APPLICATION_ID = "com.litegpt.mobile";',
    ],
    "scripts/check-architecture.sh": [
        'package="com.litegpt.mobile"',
        'APPLICATION_ID = "com.litegpt.mobile";',
        'APP_ID="com.litegpt.mobile"',
        'APP_ARTIFACT_NAME="LiteGPT"',
    ],
    "tests/java/de/agentcodi/tests/BuildIdentityTest.java": [
        'assertEquals("LiteGPT", BuildIdentity.APP_NAME, "edition name")',
        'assertEquals("com.litegpt.mobile", BuildIdentity.APPLICATION_ID, "separate installation ID")',
    ],
    "app/src/main/res/values-b+zh+Hans/strings.xml": [
        '<string name="app_name" translatable="false">LiteGPT</string>',
    ],
    "app/src/main/AndroidManifest.xml": ['package="com.litegpt.mobile"'],
    "app/src/main/res/values/strings.xml": [
        '<string name="app_name" translatable="false">LiteGPT</string>'
    ],
}
for rel, needles in checks.items():
    content = (root / rel).read_text(encoding="utf-8")
    for needle in needles:
        if needle not in content:
            raise SystemExit(f"Missing expected LiteGPT marker: {rel}: {needle}")

manifest = (root / "app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
for activity in ("de.agentcodi.app.MainActivity", "de.agentcodi.app.TerminalActivity"):
    if activity not in manifest:
        raise SystemExit(f"Upstream activity reference unexpectedly changed: {activity}")
print("LiteGPT branding checks passed.")

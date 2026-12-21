#!/usr/bin/env python3
"""Apply LiteGPT branding to a checked-out AGENTCODI Package Edition tree."""
from pathlib import Path
import re
import sys

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
REPLACEMENTS = {
    "scripts/build-debug-apk.sh": [
        ('APP_NAME="AGENTCODI Package"', 'APP_NAME="LiteGPT"'),
        ('APP_ARTIFACT_NAME="AGENTCODI-Package"', 'APP_ARTIFACT_NAME="LiteGPT"'),
        ('APP_ID="de.agentcodi.pkg"', 'APP_ID="com.litegpt.mobile"'),
    ],
    "modules/core/src/main/java/de/agentcodi/core/BuildIdentity.java": [
        ('public static final String APP_NAME = "AGENTCODI Package";',
         'public static final String APP_NAME = "LiteGPT";'),
        ('public static final String APPLICATION_ID = "de.agentcodi.pkg";',
         'public static final String APPLICATION_ID = "com.litegpt.mobile";'),
    ],
    "scripts/check-architecture.sh": [
        ('package="de.agentcodi.pkg"', 'package="com.litegpt.mobile"'),
        ('APPLICATION_ID = "de.agentcodi.pkg";', 'APPLICATION_ID = "com.litegpt.mobile";'),
        ('APP_ID="de.agentcodi.pkg"', 'APP_ID="com.litegpt.mobile"'),
        ('APP_ARTIFACT_NAME="AGENTCODI-Package"', 'APP_ARTIFACT_NAME="LiteGPT"'),
    ],
    "tests/java/de/agentcodi/tests/BuildIdentityTest.java": [
        ('"AGENTCODI Package"', '"LiteGPT"'),
        ('"de.agentcodi.pkg"', '"com.litegpt.mobile"'),
    ],
    "app/src/main/AndroidManifest.xml": [
        ('package="de.agentcodi.pkg"', 'package="com.litegpt.mobile"'),
    ],
    "app/src/main/res/values/strings.xml": [
        ('<string name="app_name" translatable="false">AGENTCODI Package</string>',
         '<string name="app_name" translatable="false">LiteGPT</string>'),
    ],
}

for rel, pairs in REPLACEMENTS.items():
    path = ROOT / rel
    if not path.is_file():
        raise SystemExit(f"Required upstream file missing: {rel}")
    data = path.read_text(encoding="utf-8")
    for old, new in pairs:
        count = data.count(old)
        if count == 0:
            if new in data:
                continue  # idempotent rerun
            raise SystemExit(f"Expected branding marker not found exactly: {rel}: {old}")
        if count != 1:
            raise SystemExit(f"Expected one occurrence, found {count}: {rel}: {old}")
        data = data.replace(old, new)
    path.write_text(data, encoding="utf-8")
# Keep translated/non-translatable app labels consistent across all Android locales.
for strings in (ROOT / "app/src/main/res").glob("values*/strings.xml"):
    data = strings.read_text(encoding="utf-8")
    updated, count = re.subn(
        r'(<string\\s+name="app_name"[^>]*>)AGENTCODI Package(</string>)',
        r'\\1LiteGPT\\2',
        data,
    )
    if count:
        strings.write_text(updated, encoding="utf-8")
print("LiteGPT branding applied.")

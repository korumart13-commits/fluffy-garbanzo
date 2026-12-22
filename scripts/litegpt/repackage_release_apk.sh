#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd -- "$(dirname -- "$0")/../.." && pwd -P)"
UPSTREAM="$ROOT/upstream/AGENTCODI-Package-Edition"
OUT="$UPSTREAM/output/local-apk"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

URL="https://github.com/Mcpasi/AGENTCODI-Package-Edition/releases/download/v.0.2.2/AGENTCODI-Package-0.2.2-arm64-v8a-release.apk"
SHA256="50a9392da96fc09aafff1dd6f7cb59d8268c2ac09a9c28159f1570304474d40e"
APKTOOL_URL="https://github.com/iBotPeaches/Apktool/releases/download/v2.12.1/apktool_2.12.1.jar"
APKTOOL_SHA256="66cf4524a4a45a7f56567d08b2c9b6ec237bcdd78cee69fd4a59c8a0243aeafa"
APKTOOL_JAR="$WORK/apktool.jar"
INPUT="$WORK/upstream.apk"
DECODED="$WORK/decoded"
UNSIGNED="$WORK/LiteGPT-unsigned.apk"
ALIGNED="$WORK/LiteGPT-aligned.apk"
KEYSTORE="$WORK/litegpt-debug.keystore"

mkdir -p "$OUT"
curl --fail --location --retry 3 --output "$APKTOOL_JAR" "$APKTOOL_URL"
printf '%s  %s\n' "$APKTOOL_SHA256" "$APKTOOL_JAR" | sha256sum --check --status
curl --fail --location --retry 3 --output "$INPUT" "$URL"
printf '%s  %s\n' "$SHA256" "$INPUT" | sha256sum --check --status

java -jar "$APKTOOL_JAR" d --force --output "$DECODED" "$INPUT"

python3 - "$DECODED" <<'PY'
from pathlib import Path
import re, sys
root = Path(sys.argv[1])
manifest = root / "AndroidManifest.xml"
data = manifest.read_text(encoding="utf-8")
data, n = re.subn(r'package="de\.agentcodi\.pkg"', 'package="com.litegpt.mobile"', data, count=1)
if n != 1:
    raise SystemExit("Could not safely update the Android package identity.")
manifest.write_text(data, encoding="utf-8")

resources = root / "res"
changed = 0
for path in resources.glob("values*/strings.xml"):
    text = path.read_text(encoding="utf-8")
    updated = re.sub(r'(<string\s+name="app_name"[^>]*>).*?(</string>)',
                     r'\1LiteGPT\2', text)
    if updated != text:
        path.write_text(updated, encoding="utf-8")
        changed += 1
if not changed:
    raise SystemExit("No app_name resource was found in the release APK.")

# Keep the application's embedded identity strings consistent with its manifest.
for directory in root.glob("smali*"):
    for path in directory.rglob("*.smali"):
        text = path.read_text(encoding="utf-8", errors="strict")
        updated = text.replace("AGENTCODI Package", "LiteGPT").replace(
            "de.agentcodi.pkg", "com.litegpt.mobile")
        if updated != text:
            path.write_text(updated, encoding="utf-8")
print(f"Patched app label in {changed} locale resource file(s).")
PY

java -jar "$APKTOOL_JAR" b "$DECODED" --output "$UNSIGNED"
zipalign -f -p 4 "$UNSIGNED" "$ALIGNED"
SIGNING_MODE="ephemeral-debug-key"
if [[ -n "${LITEGPT_KEYSTORE_BASE64:-}" ]]; then
  : "${LITEGPT_KEYSTORE_PASSWORD:?Set LITEGPT_KEYSTORE_PASSWORD with LITEGPT_KEYSTORE_BASE64}"
  printf '%s' "$LITEGPT_KEYSTORE_BASE64" | base64 --decode > "$KEYSTORE"
  SIGNING_ALIAS="${LITEGPT_KEY_ALIAS:-litegpt}"
  SIGNING_STORE_PASSWORD="$LITEGPT_KEYSTORE_PASSWORD"
  SIGNING_PASSWORD="${LITEGPT_KEY_PASSWORD:-$LITEGPT_KEYSTORE_PASSWORD}"
  SIGNING_MODE="stable-protected-key"
else
  keytool -genkeypair -noprompt -keystore "$KEYSTORE" -storepass changeit \
    -keypass changeit -alias litegpt -keyalg RSA -keysize 2048 -validity 10000 \
    -dname "CN=LiteGPT, OU=Android, O=LiteGPT, L=Unknown, ST=Unknown, C=US"
  SIGNING_ALIAS="litegpt"
  SIGNING_STORE_PASSWORD="changeit"
  SIGNING_PASSWORD="changeit"
fi
apksigner sign --ks "$KEYSTORE" --ks-pass "pass:$SIGNING_STORE_PASSWORD" \
  --key-pass "pass:$SIGNING_PASSWORD" --ks-key-alias "$SIGNING_ALIAS" \
  --out "$OUT/LiteGPT.apk" "$ALIGNED"
apksigner verify --verbose "$OUT/LiteGPT.apk"
aapt dump badging "$OUT/LiteGPT.apk" > "$WORK/badging.txt"
grep -Fq "package: name='com.litegpt.mobile'" "$WORK/badging.txt"
grep -Fq "application-label:'LiteGPT'" "$WORK/badging.txt"
unzip -l "$OUT/LiteGPT.apk" | grep -q 'lib/arm64-v8a/'
aapt dump permissions "$OUT/LiteGPT.apk" > "$WORK/permissions.txt"
python3 - "$WORK/permissions.txt" "$OUT/permissions-audit.json" <<'PY'
from pathlib import Path
import json, re, sys
source, target = map(Path, sys.argv[1:])
text = source.read_text(encoding="utf-8")
found = sorted(set(re.findall(r"uses-permission(?:-sdk-\d+)?: name='([^']+)'", text)))
expected = sorted([
    "android.permission.INTERNET",
    "android.permission.ACCESS_NETWORK_STATE",
    "android.permission.WAKE_LOCK",
    "android.permission.FOREGROUND_SERVICE",
    "android.permission.FOREGROUND_SERVICE_SPECIAL_USE",
    "android.permission.POST_NOTIFICATIONS",
])
if found != expected:
    raise SystemExit("APK permission set changed; review required. Found: " + repr(found))
target.write_text(json.dumps({
    "applicationId": "com.litegpt.mobile",
    "verified": True,
    "requestedPermissions": found,
    "shizukuIntegration": False,
    "wirelessAdbIntegration": False,
    "rootAccess": False,
    "note": "The current APK is sandboxed and does not have phone-wide debugging access."
}, indent=2) + "\n", encoding="utf-8")
print("Permission audit passed: exactly six expected Android permissions; no Shizuku, ADB or root access.")
PY
sha256sum "$OUT/LiteGPT.apk" > "$OUT/LiteGPT.apk.sha256"
cat > "$OUT/repackage-build.json" <<EOF
{
  "product": "LiteGPT",
  "method": "verified upstream release APK resource and package rebranding",
  "upstreamVersion": "0.2.2",
  "upstreamCommit": "bbed70405ee47342a08dddee541c1057bbd81497",
  "upstreamApkSha256": "$SHA256",
  "applicationId": "com.litegpt.mobile",
  "displayName": "LiteGPT",
  "abi": "arm64-v8a",
  "signature": "$SIGNING_MODE",
  "permissionAudit": "passed; see permissions-audit.json",
  "limitations": [
    "Fallback repackages the upstream release binary; it does not rebuild application code from source.",
    "No Shizuku, Wireless ADB or root integration is present in this APK.",
    "Android app sandbox and user-granted permissions remain in force."
  ]
}
EOF
echo "LiteGPT fallback APK built and verified: $OUT/LiteGPT.apk"

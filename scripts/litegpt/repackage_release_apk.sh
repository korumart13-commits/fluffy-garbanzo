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

java -jar "$APKTOOL_JAR" d --force --use-aapt2 --output "$DECODED" "$INPUT"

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

java -jar "$APKTOOL_JAR" b --use-aapt2 "$DECODED" --output "$UNSIGNED"
zipalign -f -p 4 "$UNSIGNED" "$ALIGNED"
keytool -genkeypair -noprompt -keystore "$KEYSTORE" -storepass changeit \
  -keypass changeit -alias litegpt -keyalg RSA -keysize 2048 -validity 10000 \
  -dname "CN=LiteGPT, OU=Android, O=LiteGPT, L=Unknown, ST=Unknown, C=US"
apksigner sign --ks "$KEYSTORE" --ks-pass pass:changeit --key-pass pass:changeit \
  --out "$OUT/LiteGPT.apk" "$ALIGNED"
apksigner verify --verbose "$OUT/LiteGPT.apk"
aapt dump badging "$OUT/LiteGPT.apk" > "$WORK/badging.txt"
grep -Fq "package: name='com.litegpt.mobile'" "$WORK/badging.txt"
grep -Fq "application-label:'LiteGPT'" "$WORK/badging.txt"
unzip -l "$OUT/LiteGPT.apk" | grep -q 'lib/arm64-v8a/'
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
  "signature": "new local debug signing key",
  "limitations": [
    "Fallback repackages the upstream release binary; it does not rebuild application code from source.",
    "Upstream application capabilities are retained; no additional phone-wide/root permissions are granted."
  ]
}
EOF
echo "LiteGPT fallback APK built and verified: $OUT/LiteGPT.apk"

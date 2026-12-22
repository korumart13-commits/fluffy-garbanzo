#!/usr/bin/env python3
"""Static contract tests for the Russian-only LiteGPT source overlay."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
def read(rel):
    p = root / rel
    if not p.is_file():
        raise SystemExit(f"Missing expected source file: {rel}")
    return p.read_text(encoding="utf-8")

ui = read("modules/core/src/main/java/de/agentcodi/core/UiLanguage.java")
app_language = read("app/src/main/java/de/agentcodi/app/AppLanguage.java")
settings = read("app/src/main/java/de/agentcodi/app/SettingsActivity.java")
main = read("app/src/main/java/de/agentcodi/app/MainActivity.java")
locales = read("app/src/main/res/xml/locales_config.xml")
ru = read("app/src/main/res/values-ru/strings.xml")
architecture = read("scripts/check-architecture.sh")

checks = {
    "Russian locale exists in language model": 'RUSSIAN("russian", "ru")' in ui,
    "Russian BCP-47 locale resolves": '"ru".equals(locale.getLanguage())' in ui,
    "App always selects Russian": "return UiLanguage.RUSSIAN;" in app_language,
    "Only Russian appears in the settings picker": "new UiLanguage[] { UiLanguage.RUSSIAN }" in settings,
    "Android locale picker only declares Russian": locales.count('<locale android:name="ru" />') == 1 and '<locale android:name="en" />' not in locales and '<locale android:name="de" />' not in locales,
    "Russian locale resources exist": "Язык приложения" in ru and "Русский" in ru,
    "Main screen routes first-time account setup into SettingsActivity": "openAutomaticAccountSettings(runtime, session)" in main and "SettingsActivity.class" in main and "litegpt_auto_signin" in main,
    "Runtime auto-starts when LiteGPT opens": "startForegroundService(runtimeIntent);" in main and "createLaunchIntent(" in main,
    "OAuth initiation remains inside SettingsActivity": "ensureAutomaticChatGptLogin(runtime, session)" in settings and "AgentRuntimeService.startChatGptLogin();" in settings and "AgentRuntimeService.startChatGptLogin();" not in main,
    "Automatic OAuth uses the existing trusted-login URL validator": "automaticOAuthUrlOpened" in settings and "openCurrentLoginUrl();" in settings and "isTrustedLoginUrl(currentLoginUrl)" in settings,
    "API-key entry is hidden": "apiKeyInput.setVisibility(View.GONE);" in settings and "apiKeyLoginButton.setVisibility(View.GONE);" in settings,
    "ChatGPT login guard explains runtime prerequisite": "R.string.account_runtime_required" in settings,
    "Russian-only architecture contract replaces upstream multilingual gate": "LiteGPT Russian-only locale selection contract is incomplete." in architecture and "English/German/Simplified Chinese resources or the device-language selection contract are incomplete." not in architecture,
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + name)
if failed:
    raise SystemExit(f"{len(failed)} Russian-only source checks failed")
print(f"All {len(checks)} Russian-only source checks passed.")

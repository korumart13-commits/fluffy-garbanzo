#!/usr/bin/env python3
"""Apply the LiteGPT Russian-only UI and safer ChatGPT sign-in guard to upstream source."""
from pathlib import Path
import sys

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()

def replace_once(rel, old, new):
    path = ROOT / rel
    if not path.is_file():
        raise SystemExit(f"Required upstream file missing: {rel}")
    data = path.read_text(encoding="utf-8")
    if new in data and old not in data:
        return
    count = data.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one patch point in {rel}; found {count}: {old[:90]!r}")
    path.write_text(data.replace(old, new), encoding="utf-8")

# Add Russian as an explicit app locale and make it the sole selectable locale.
replace_once(
    "modules/core/src/main/java/de/agentcodi/core/UiLanguage.java",
    '    SIMPLIFIED_CHINESE("simplified_chinese", "zh-Hans");',
    '    SIMPLIFIED_CHINESE("simplified_chinese", "zh-Hans"),\n    RUSSIAN("russian", "ru");'
)
replace_once(
    "modules/core/src/main/java/de/agentcodi/core/UiLanguage.java",
    '        if ("de".equals(locale.getLanguage())) {',
    '        if ("ru".equals(locale.getLanguage())) {\n            return RUSSIAN;\n        }\n        if ("de".equals(locale.getLanguage())) {'
)
replace_once(
    "app/src/main/java/de/agentcodi/app/AppLanguage.java",
    '    static UiLanguage selected(Context context) {\n        if (Build.VERSION.SDK_INT >= 33) {',
    '    static UiLanguage selected(Context context) {\n        // LiteGPT deliberately exposes Russian only, regardless of old saved choices.\n        return UiLanguage.RUSSIAN;\n        /*\n        if (Build.VERSION.SDK_INT >= 33) {'
)
replace_once(
    "app/src/main/java/de/agentcodi/app/AppLanguage.java",
    '        ));\n    }\n\n    static String effectiveLanguageTag(Context context) {',
    '        ));\n        */\n    }\n\n    static String effectiveLanguageTag(Context context) {'
)
replace_once(
    "app/src/main/java/de/agentcodi/app/SettingsActivity.java",
    '        String effective = language == UiLanguage.GERMAN\n            ? getString(R.string.language_german)\n            : language == UiLanguage.SIMPLIFIED_CHINESE\n                ? getString(R.string.language_simplified_chinese)\n                : getString(R.string.language_english);\n        return selected.followsSystem()\n            ? getString(R.string.language_current_system, effective)\n            : getString(R.string.language_current_explicit, effective);',
    '        return getString(R.string.language_current_explicit, getString(R.string.language_russian));'
)
replace_once(
    "app/src/main/java/de/agentcodi/app/SettingsActivity.java",
    '        final UiLanguage[] choices = new UiLanguage[] {\n            UiLanguage.SYSTEM,\n            UiLanguage.ENGLISH,\n            UiLanguage.GERMAN,\n            UiLanguage.SIMPLIFIED_CHINESE\n        };\n        String[] labels = new String[] {\n            getString(R.string.language_system),\n            getString(R.string.language_english),\n            getString(R.string.language_german),\n            getString(R.string.language_simplified_chinese)\n        };',
    '        final UiLanguage[] choices = new UiLanguage[] { UiLanguage.RUSSIAN };\n        String[] labels = new String[] { getString(R.string.language_russian) };'
)
replace_once(
    "app/src/main/java/de/agentcodi/app/SettingsActivity.java",
    '                AgentRuntimeService.startChatGptLogin();',
    '                RuntimeSnapshot runtime = AgentRuntimeService.snapshot();\n                if (runtime.getPhase() != RuntimePhase.READY) {\n                    Toast.makeText(SettingsActivity.this,\n                        R.string.account_runtime_required, Toast.LENGTH_LONG).show();\n                    return;\n                }\n                AgentRuntimeService.startChatGptLogin();'
)
replace_once(
    "app/src/main/res/xml/locales_config.xml",
    '  <locale android:name="en" />\n  <locale android:name="de" />\n  <locale android:name="zh-Hans" />',
    '  <locale android:name="ru" />'
)

# Add base strings for the one visible language and the login prerequisite.
strings = ROOT / "app/src/main/res/values/strings.xml"
data = strings.read_text(encoding="utf-8")
for key, value in [
    ("language_russian", "Русский"),
    ("account_runtime_required", "Сначала запустите среду Codex в настройках, затем повторите вход через ChatGPT."),
]:
    marker = f'<string name="{key}">'
    if marker not in data:
        data = data.replace("</resources>", f'    <string name="{key}">{value}</string>\n</resources>')
strings.write_text(data, encoding="utf-8")

ru = ROOT / "app/src/main/res/values-ru/strings.xml"
ru.parent.mkdir(parents=True, exist_ok=True)
ru.write_text("""<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="language_russian">Русский</string>
    <string name="language_current_explicit">Язык приложения: %1$s</string>
    <string name="language_dialog_title">Язык приложения</string>
    <string name="language_change">Выбрать язык</string>
    <string name="language_section">Язык</string>
    <string name="language_description">В LiteGPT доступен только русский язык.</string>
    <string name="account_runtime_required">Сначала запустите среду Codex в настройках, затем повторите вход через ChatGPT.</string>
</resources>
""", encoding="utf-8")
print("Russian-only language selector and ChatGPT runtime guard applied.")

# Start the local Codex runtime automatically when the app opens. Authentication
# remains owned by SettingsActivity, as required by the upstream architecture checks.
replace_once(
    "app/src/main/java/de/agentcodi/app/MainActivity.java",
    "    private boolean destroyed;\\n",
    "    private boolean destroyed;\\n    private boolean automaticAccountSettingsLaunched;\\n"
)
replace_once(
    "app/src/main/java/de/agentcodi/app/MainActivity.java",
    "            startupState.complete();\\n",
    """            startupState.complete();
            if (AgentRuntimeService.snapshot().getPhase().canStart()) {
                Intent runtimeIntent = AgentRuntimeService.createLaunchIntent(
                    this, "compatibility", false, false, false
                );
                startForegroundService(runtimeIntent);
            }
"""
)
replace_once(
    "app/src/main/java/de/agentcodi/app/MainActivity.java",
    "        renderStatus(runtime, session);\\n",
    "        renderStatus(runtime, session);\\n        openAutomaticAccountSettings(runtime, session);\\n"
)
replace_once(
    "app/src/main/java/de/agentcodi/app/MainActivity.java",
    "    private void renderStatus(RuntimeSnapshot runtime, CodexSessionSnapshot session) {\\n",
    """    private void openAutomaticAccountSettings(
        RuntimeSnapshot runtime,
        CodexSessionSnapshot session
    ) {
        if (automaticAccountSettingsLaunched
            || runtime.getPhase() != RuntimePhase.READY
            || !session.isReady()
            || !session.requiresOpenaiAuth()
            || session.isSignedIn()
            || session.isLoginPending()) {
            return;
        }
        automaticAccountSettingsLaunched = true;
        Intent settings = new Intent(this, SettingsActivity.class);
        settings.putExtra("litegpt_auto_signin", true);
        startActivity(settings);
    }

    private void renderStatus(RuntimeSnapshot runtime, CodexSessionSnapshot session) {
"""
)

# SettingsActivity owns OAuth initiation and browser handoff.
replace_once(
    "app/src/main/java/de/agentcodi/app/SettingsActivity.java",
    '    private String currentLoginUrl = "";\\n',
    '    private String currentLoginUrl = "";\\n    private boolean automaticOAuthStarted;\\n    private boolean automaticOAuthUrlOpened;\\n'
)
replace_once(
    "app/src/main/java/de/agentcodi/app/SettingsActivity.java",
    "        currentLoginUrl = session.getLoginUrl();\\n",
    "        currentLoginUrl = session.getLoginUrl();\\n        ensureAutomaticChatGptLogin(runtime, session);\\n"
)
replace_once(
    "app/src/main/java/de/agentcodi/app/SettingsActivity.java",
    "    private void openCurrentLoginUrl() {\\n",
    """    private void ensureAutomaticChatGptLogin(
        RuntimeSnapshot runtime,
        CodexSessionSnapshot session
    ) {
        if (!getIntent().getBooleanExtra("litegpt_auto_signin", false)
            || runtime.getPhase() != RuntimePhase.READY
            || !session.isReady()
            || session.isSignedIn()) {
            return;
        }
        if (session.isLoginPending()) {
            automaticOAuthStarted = true;
        } else if (!automaticOAuthStarted) {
            automaticOAuthStarted = true;
            AgentRuntimeService.startChatGptLogin();
            return;
        }
        if (automaticOAuthStarted && !automaticOAuthUrlOpened
            && !currentLoginUrl.isEmpty()) {
            automaticOAuthUrlOpened = true;
            openCurrentLoginUrl();
        }
    }

    private void openCurrentLoginUrl() {
"""
)

# API-key entry remains hidden for the account-only OAuth flow.
replace_once(
    "app/src/main/java/de/agentcodi/app/SettingsActivity.java",
    "        apiKeyInput.setVisibility(showLogin ? View.VISIBLE : View.GONE);\\n        apiKeyLoginButton.setVisibility(showLogin ? View.VISIBLE : View.GONE);",
    "        apiKeyInput.setVisibility(View.GONE);\\n        apiKeyLoginButton.setVisibility(View.GONE);"
)
# API key input remains unsupported for the requested account-only flow.
replace_once(
    "app/src/main/java/de/agentcodi/app/SettingsActivity.java",
    "        apiKeyInput.setVisibility(showLogin ? View.VISIBLE : View.GONE);\n        apiKeyLoginButton.setVisibility(showLogin ? View.VISIBLE : View.GONE);",
    "        apiKeyInput.setVisibility(View.GONE);\n        apiKeyLoginButton.setVisibility(View.GONE);"
)

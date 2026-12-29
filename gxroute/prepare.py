"""Apply the Windows branding to clean desktop and service checkouts in CI."""
import json
import re
import tomllib
from pathlib import Path

app = Path("app")
tauri = app / "src-tauri"
service = Path("service")


def read(path):
    return path.read_text(encoding="utf-8")


def write(path, value):
    path.write_text(value, encoding="utf-8", newline="\n")


def change(path, old, new, count=1):
    text = read(path)
    if text.count(old) != count:
        raise ValueError(f"Upstream changed in {path}: expected {count} occurrences of {old!r}")
    write(path, text.replace(old, new))


def cut(path, start, end, count=1):
    text = read(path)
    for _ in range(count):
        first = text.index(start)
        text = text[:first] + text[text.index(end, first):]
    write(path, text)


def brand(path):
    text = read(path)
    result = text
    for old, new in [
        ("io.github.clash-verge-rev.clash-verge-rev", "io.github.gx-swjtu.gxroute"),
        ("Clash Verge Rev", "GxRoute"),
        ("Clash Verge", "GxRoute"),
        ("Clash-Verge.lnk", "GxRoute.lnk"),
        ("verge-mihomo", "gxroute-core"),
        ("clash-verge-service", "gxroute-service"),
        ('"clash_verge_service"', '"gxroute_service"'),
        ('"clash_verge_service_dev"', '"gxroute_service_dev"'),
        ("clash-verge-rev-backup", "gxroute-backup"),
        ("clash-verge.yaml", "gxroute.yaml"),
        ("clash-verge-check.yaml", "gxroute-check.yaml"),
        ("clash-verge-rev-tray", "gxroute-tray"),
    ]:
        result = result.replace(old, new)
    if path.is_relative_to(app / "src/locales"):
        result = re.sub(r"\bVerge\b", "GxRoute", result)
    if result != text:
        write(path, result)


# The app must link the same IPC implementation that builds the Windows service.
manifest = tauri / "Cargo.toml"
dependency = tomllib.loads(read(manifest))["dependencies"]["clash_verge_service_ipc"]
version = tomllib.loads(read(service / "Cargo.toml"))["package"]["version"]
if dependency["version"] != version:
    raise ValueError("Service version does not match desktop Cargo.toml")
change(manifest, f'git = "{dependency["git"]}", branch = "{dependency["branch"]}"',
       'path = "../../service"')
change(manifest, '"clash-verge"', '"gxroute"', 2)
change(manifest, 'description = "clash verge"', 'description = "GxRoute"')
change(manifest, 'repository = "https://github.com/clash-verge-rev/clash-verge-rev.git"',
       'repository = "https://github.com/GX-Swjtu/GxRoute.git"')
lock = app / "Cargo.lock"
change(lock, 'name = "clash-verge"', 'name = "gxroute"')
ipc = next(p for p in tomllib.loads(read(lock))["package"] if p["name"] == "clash_verge_service_ipc")
change(lock, f'source = "{ipc["source"]}"\n', "")
print(f'Building GxRoute with service {version} from {ipc["source"]}')

# Remove legacy cleanup that would otherwise touch a different installation.
nsis = tauri / "packages/windows/installer.nsi"
cut(nsis, "  ; Check if clash-meta-alpha.exe is running", "!macroend")
cut(nsis, "  ; Clean legacy auto-launch registry entries", "  !insertmacro SetContext", 2)
cut(nsis, "    ; Remove legacy public desktop shortcuts", "  \x24{EndIf}\n\n  ; Remove registry information")
for path in [manifest, service / "Cargo.toml", nsis, app / "scripts/prebuild.mjs",
             tauri / "tauri.conf.json", tauri / "tauri.windows.conf.json"]:
    brand(path)
for directory, extensions in [
    (tauri / "src", {".rs"}),
    (service / "src", {".rs"}),
    (app / "src", {".html", ".json", ".ts", ".tsx"}),
    (app / "crates/clash-verge-i18n/locales", {".yml"}),
]:
    for path in directory.rglob("*"):
        if path.suffix in extensions and path.is_file():
            brand(path)

# Keep the upstream subscription schemes and network compatibility strings.
config_path = tauri / "tauri.conf.json"
config = json.loads(read(config_path))
config["bundle"]["createUpdaterArtifacts"] = False
config["plugins"]["updater"]["endpoints"] = []
write(config_path, json.dumps(config, indent=2, ensure_ascii=False) + "\n")
change(tauri / "src/config/verge.rs", "auto_check_update: Some(true)", "auto_check_update: Some(false)")
change(tauri / "src/utils/resolve/mod.rs", "    init_silent_updater();\n", "")
update = app / "src/services/update.ts"
change(update, "  check,\n", "")
change(update, "  options?: CheckOptions,", "  _options?: CheckOptions,")
change(update, "return check(options ?? {})", "return null")
settings = app / "src/components/setting/setting-verge-advanced.tsx"
change(settings, "import { checkForUpdate as checkUpdate } from '@/services/update'",
       "import { openUrl } from '@tauri-apps/plugin-opener'")
change(settings, "import { updateLastCheckTime } from '@/hooks/use-update'\n", "")
cut(settings, "      const info = await checkUpdate()", "    } catch (err)")
change(settings, "    try {\n    } catch (err)", """    try {
      await openUrl('https://github.com/GX-Swjtu/GxRoute/actions/workflows/gxroute.yml')
    } catch (err)""")
misc = app / "src/components/setting/mods/misc-viewer.tsx"
change(misc, "checked={values.autoCheckUpdate}", "disabled checked={false}")
change(misc, "auto_check_update: values.autoCheckUpdate,", "auto_check_update: false,")
write(app / "src/assets/image/logo.svg", """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 117 27">
  <text x="1" y="21" font-family="Segoe UI, sans-serif" font-size="23" font-weight="700">GxRoute</text>
</svg>
""")

for path, markers in {
    service / "src/channel.rs": ['"gxroute_service"', '"GxRoute Service"'],
    service / "src/bin/install_service.rs": ['"gxroute-core-alpha"', '"gxroute-service.exe"'],
    nsis: ['"gxroute_service"', "gxroute-service-install.exe", "gxroute-core-alpha.exe", "MIHOMO_SHA256"],
    tauri / "src/config/verge.rs": ['"gxroute-core"', '"gxroute-core-alpha"'],
    tauri / "src/utils/dirs.rs": ["io.github.gx-swjtu.gxroute"],
    app / "scripts/prebuild.mjs": ["gxroute-service-install", "gxroute-core-alpha", "standalone,client"],
}.items():
    for marker in markers:
        if marker not in read(path):
            raise ValueError(f"Missing {marker} in {path}")

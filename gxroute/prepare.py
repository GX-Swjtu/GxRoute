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
desktop = tomllib.loads(read(manifest))
lock = app / "Cargo.lock"
packages = tomllib.loads(read(lock))["package"]
versions = {
    "package.json": json.loads(read(app / "package.json"))["version"],
    "tauri.conf.json": json.loads(read(tauri / "tauri.conf.json"))["version"],
    "Cargo.toml": desktop["package"]["version"],
    "Cargo.lock": next(p["version"] for p in packages if p["name"] == "clash-verge"),
}
if len(set(versions.values())) != 1:
    raise ValueError(f"Inconsistent desktop release versions: {versions}")
dependency = desktop["dependencies"]["clash_verge_service_ipc"]
version = tomllib.loads(read(service / "Cargo.toml"))["package"]["version"]
if dependency["version"] != version:
    raise ValueError("Service version does not match desktop Cargo.toml")
change(manifest, f'git = "{dependency["git"]}", branch = "{dependency["branch"]}"',
       'path = "../../service"')
change(manifest, '"clash-verge"', '"gxroute"', 2)
change(manifest, 'description = "clash verge"', 'description = "GxRoute"')
change(manifest, 'repository = "https://github.com/clash-verge-rev/clash-verge-rev.git"',
       'repository = "https://github.com/GX-Swjtu/GxRoute.git"')
change(lock, 'name = "clash-verge"', 'name = "gxroute"')
ipc = next(p for p in packages if p["name"] == "clash_verge_service_ipc")
change(lock, f'source = "{ipc["source"]}"\n', "")
print(f'Building GxRoute with service {version} from {ipc["source"]}')

# Remove legacy cleanup that would otherwise touch a different installation.
nsis = tauri / "packages/windows/installer.nsi"
cut(nsis, "  ; Check if clash-meta-alpha.exe is running", "!macroend")
cut(nsis, "  ; Clean legacy auto-launch registry entries", "  !insertmacro SetContext", 2)
cut(nsis, "    ; Remove legacy public desktop shortcuts", "  ${EndIf}\n\n  ; Remove registry information")
for path in [manifest, service / "Cargo.toml", nsis, app / "scripts/prebuild.mjs",
             tauri / "tauri.conf.json", tauri / "tauri.windows.conf.json"]:
    brand(path)
for directory, extensions in [
    (tauri / "src", {".rs"}),
    (service / "src", {".rs"}),
    (service / "tests", {".rs"}),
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
branding = Path(__file__).parent
updater = config["plugins"]["updater"]
updater["pubkey"] = read(branding / "updater.pub").strip()
upstream = "github.com/clash-verge-rev/clash-verge-rev/releases"
fork = "github.com/GX-Swjtu/GxRoute/releases"
updater["endpoints"] = [
    url.replace(upstream + "/download/updater/", fork + "/latest/download/")
    for url in updater["endpoints"]
]
if not updater["endpoints"] or not all(fork + "/latest/download/" in url for url in updater["endpoints"]):
    raise ValueError("Review the upstream updater endpoints before building")
write(config_path, json.dumps(config, indent=2, ensure_ascii=False) + "\n")
change(app / "src/components/setting/mods/update-viewer.tsx",
       upstream + "/tag/v", fork + "/tag/gxroute-v")

# Share the update badge and refresh policy. Only signed GxRoute updates reach the installer.
write(app / "src/services/upstream.ts", read(branding / "upstream.ts"))
hook = app / "src/hooks/use-update.ts"
change(hook, "import { checkForUpdate }", "import { checkUpstream } from '@/services/upstream'\nimport { checkForUpdate }")
change(hook, """  const { data: updateInfo, isFetching: isValidating } = useQuery({
    queryKey: ['checkUpdate'],
    queryFn: fetchUpdate,""", "  const schedule = {")
change(hook, """    refetchOnWindowFocus: false,
  })

  const checkUpdate""", """    refetchOnWindowFocus: false,
  }
  const { data: updateInfo, isFetching: isValidating } = useQuery({
    ...schedule, queryKey: ['checkUpdate'], queryFn: fetchUpdate,
  })
  const { data: upstreamTag } = useQuery({
    ...schedule, queryKey: ['gxrouteUpstream'], queryFn: checkUpstream,
  })

  const checkUpdate""")
change(hook, "    updateInfo,\n", "    updateInfo,\n    upstreamTag,\n")
button = app / "src/components/layout/update-button.tsx"
change(button, "import { useUpdate }", "import { offerUpstreamBuild } from '@/services/upstream'\nimport { useUpdate }")
change(button, "const { updateInfo }", "const { updateInfo, upstreamTag }")
change(button, "if (!updateInfo?.available) return null", "if (!updateInfo?.available && !upstreamTag) return null")
change(button, "onClick={() => viewerRef.current?.open()}", """onClick={() => {
          if (updateInfo?.available) viewerRef.current?.open()
          else if (upstreamTag) void offerUpstreamBuild(upstreamTag)
        }}""")
for path in ["home/system-info-card.tsx", "setting/setting-verge-advanced.tsx"]:
    component = app / "src/components" / path
    change(component, "import { showNotice }", "import { checkUpstream, offerUpstreamBuild } from '@/services/upstream'\nimport { showNotice }")
    change(component, "if (!info?.available) {", """if (!info?.available) {
        const tag = await checkUpstream().catch(() => null)
        if (tag) return offerUpstreamBuild(tag)""")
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

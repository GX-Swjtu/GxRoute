# GxRoute for Windows x64

Personal build of [Clash Verge Rev](https://github.com/clash-verge-rev/clash-verge-rev).
The `gxroute` branch starts at **v2.6.0**. The upstream source and license remain
in this repository. [The build script](gxroute/prepare.py) applies the changes to
temporary desktop and service checkouts before testing and packaging.

### Automatic upstream sync

[Sync upstream stable release](https://github.com/GX-Swjtu/GxRoute/actions/workflows/gxroute-sync.yml)
checks for a newer upstream stable release every six hours at 00:17, 06:17,
12:17 and 18:17 UTC. Choose **Run workflow** on `gxroute` to check now. Select
`dry_run` to test the merge without pushing, packaging or publishing.

The job merges the upstream release tag on a temporary runner and keeps this
fork's workflow definitions. It checks the four desktop version files and
applies the GxRoute changes to the desktop and the pinned service. Three jobs
then check the same source archive in parallel:

- Frontend Vitest suite, TypeScript, architecture checks and ESLint.
- Windows x64 Rust tests for the desktop and all workspace crates, with all features.
- Windows x64 Rust tests for the service, including its integration tests.

Only after all three jobs succeed does the sync push the tested commit and
GxRoute tag together. If the branch has moved, start a new sync. The Windows
installer build uses the same source archive. Tag pushes and manual builds
also run these checks before packaging. No personal token is needed.

Merge conflicts and changes to the GxRoute customization files stop the push.
Check the failed run summary for paths to resolve. Push the resolved merge to
`gxroute` and start a new sync. Scheduled checks suppress duplicate conflict
alerts for the same pair of commits while the 30-day conflict artifact exists.
If a tag already exists and the build or publication failed, retry failed jobs
in the original run. The sync job never replaces a tag.

### Publish from a tag

Merge the upstream stable release into `gxroute` and push the branch to this
fork. To publish, push a new tag named `gxroute-vX.Y.Z` on the merged commit.
For example, when the application version is `2.6.1`, run
`git push origin HEAD:refs/tags/gxroute-v2.6.1` from that commit.
Keep upstream `vX.Y.Z` tags local. They can trigger the upstream release workflow.

The [tag run](https://github.com/GX-Swjtu/GxRoute/actions/workflows/gxroute.yml)
builds and tests the Windows x64 installer, signs it, and publishes the release
with both updater manifests. The tag must match the application version and the
installer. Only a newer stable version can become the latest release. If a job
fails, inspect the run and retry failed jobs without moving the tag.

### Test a build or publish manually

1. Open [GxRoute Windows x64](https://github.com/GX-Swjtu/GxRoute/actions/workflows/gxroute.yml)
   and choose **Run workflow** on the `gxroute` branch.
2. Leave `upstream_tag` blank to build the branch, or enter an upstream stable
   release tag such as `v2.6.0` to try a newer version without changing the branch.
   Select `tests_only` to stop before building the installer.
3. Enter the successful build's numeric run ID in
   [Verify and publish GxRoute](https://github.com/GX-Swjtu/GxRoute/actions/workflows/gxroute-verify.yml).
   Leave **publish** off for a test or enable it to sign and publish a stable
   release after verifying the application, WebView2, both cores and the service.
4. Install from [Releases](https://github.com/GX-Swjtu/GxRoute/releases/latest).
   The Tauri updater signature is separate from Windows Authenticode. The
   installer has no Windows code-signing certificate.

With automatic checks enabled, both channels share the normal update badge and
refresh schedule. If only upstream has a new stable release, **New** offers to
open the sync workflow. A signed GxRoute update takes priority when available.
The existing updater downloads and verifies the installer, then waits for
confirmation in the update dialog. The original download mirrors remain enabled.

The publication job uses the repository secrets `GXROUTE_UPDATER_KEY` and
`GXROUTE_UPDATER_PASSWORD` in a separate runner. Keep the private key backed up
outside this repository. The matching public key is in `gxroute/updater.pub`.
Publish strictly increasing versions with both update manifests. A build artifact
alone does not change the update channel.

The build reads the service revision from the desktop Cargo.lock. The client and
Windows service share this revision. The upstream build downloads the current
stable and alpha Mihomo cores and the geographic databases. Their versions can
change between builds. The installation uses its own GxRoute service and data
folder. The application icon, deep links and subscription protocol remain compatible
with the upstream project.

---

<h1 align="center">
  <img src="./src-tauri/icons/icon.png" alt="Clash" width="128" />
  <br>
  Continuation of <a href="https://github.com/zzzgydi/clash-verge">Clash Verge</a>
  <br>
</h1>

<h3 align="center">
A Clash Meta GUI based on <a href="https://github.com/tauri-apps/tauri">Tauri</a>.
</h3>

<p align="center">
  Languages:
  <a href="./docs/README_en.md">English</a> ·
  <a href="./docs/README_es.md">Español</a> ·
  <a href="./docs/README_fa.md">فارسی</a> ·
  <a href="./docs/README_ja.md">日本語</a> ·
  <a href="./docs/README_ko.md">한국어</a> ·
  <a href="./docs/README_pt.md">Português</a> ·
  <a href="./docs/README_ru.md">Русский</a> ·
  <a href="./README.md">简体中文</a>
</p>

## Preview

| Dark                             | Light                             |
| -------------------------------- | --------------------------------- |
| ![预览](./docs/preview_dark.png) | ![预览](./docs/preview_light.png) |

## Install

请到发布页面下载对应的安装包：[Release page](https://github.com/clash-verge-rev/clash-verge-rev/releases)<br>
Go to the [Release page](https://github.com/clash-verge-rev/clash-verge-rev/releases) to download the corresponding installation package<br>
Supports Windows (x64/x86), Linux (x64/arm64) and macOS 11+ (intel/apple).
支持 Windows (x64/x86)、Linux (x64/arm64) 和 macOS 11+ (intel/apple)。

#### 我应当怎样选择发行版

| 版本        | 特征                                     | 链接                                                                                   |
| :---------- | :--------------------------------------- | :------------------------------------------------------------------------------------- |
| Stable      | 正式版，高可靠性，适合日常使用。         | [Release](https://github.com/clash-verge-rev/clash-verge-rev/releases)                 |
| Alpha(废弃) | 测试发布流程。                           | [Alpha](https://github.com/clash-verge-rev/clash-verge-rev/releases/tag/alpha)         |
| AutoBuild   | 滚动更新版，适合测试反馈，可能存在缺陷。 | [AutoBuild](https://github.com/clash-verge-rev/clash-verge-rev/releases/tag/autobuild) |

#### 安装说明和常见问题，请到 [文档页](https://clash-verge-rev.github.io/) 查看

### TG 频道: [@clash_verge_rev](https://t.me/clash_verge_re)

---

## Promotion

### ✈️ [AI云边 -- 全新架构机场 ClaudeBorder](https://cruise.54678999.xyz/#/register?code=58q5UJZc)

🔥热销中使用本链接注册即送 **3 天免费试用**，每日 **1GB 流量**：👉 [点此注册](https://cruise.54678999.xyz/#/register?code=58q5UJZc)

#### AI云边 -- 全新架构机场。

- 💻 多次**技术迭代后**全新亮相。
- 🗺 全**高速稳定**正价节点。
- 🌏 **海外团队**，不跑路
- 🚀 线路**冗余**设计，**自动化运维**对抗各类封锁
- 👨‍🦲 团队架构师为**大厂**网络架构师
- 💰 极致**稳定**，亲民价**价格**
- 🌐 全面支持**流媒体及各AI访问**
- 🙋 7*12小时真人客服。解决您的各类问题。

🌐 官网：👉 [https://www.claudeborder.com](https://cruise.54678999.xyz/#/register?code=58q5UJZc)

### 🤖 [GPTKefu —— 与 Crisp 深度整合的 AI 智能客服平台](https://gptkefu.com)

- 🧠 深度理解完整对话上下文 + 图片识别，自动给出专业、精准的回复，告别机械式客服。
- ♾️ **不限回答数量**，无额度焦虑，区别于其他按条计费的 AI 客服产品。
- 💬 售前咨询、售后服务、复杂问题解答，全场景轻松覆盖，真实用户案例已验证效果。
- ⚡ 3 分钟极速接入，零门槛上手，即刻提升客服效率与客户满意度。
- 🎁 高级套餐免费试用 14 天，先体验后付费：👉 [立即试用](https://gptkefu.com)
- 📢 智能客服TG 频道：[@crisp_ai](https://t.me/crisp_ai)

### ⚡️ [Anyuse —— 给 AI Agent 一站打通海内外搜索、社媒追踪与多模态 API](https://anyuse.app/?utm_source=clash-verge-rev)

> 翻出去用 AI，网络只是第一步——更烦的是每个海外工具都要单独注册、过风控、绑外币卡、买包月订阅。用一个 Anyuse 账号，把这些外部能力一次接进你的 Agent。

- 📡 **海内外社媒追踪与内容读取**：免养号、免折腾反爬，直接追踪 **X (Twitter)、YouTube、TikTok、Instagram** 及 **小红书、抖音、公众号** 的账号动态、帖子、评论与热点趋势。
- 🌐 **实时联网搜索与网页抓取**：聚合 **Google、Exa、Tavily、Firecrawl、Jina** 等搜索与网页解析能力（能力目录持续更新），让 AI 随时拿到一手公开信息。
- 🎨 **主流生图 / 生视频 / 多模态统一调用**：一个入口调用 **GPT Image、Flux、Seedream、Kling、Seedance** 等多模态模型，以及语音合成/转写、文档转换与 OCR，不用到处开会员。
- 🔌 **原生支持 MCP / CLI / HTTP API**：一条配置直连 **Claude Code、Codex、Cursor、Claude.ai、Cherry Studio、OpenClaw** 等主流客户端，也支持 @anyuse/cli 与标准 API 接入脚本。
- 💳 **支持支付宝 / 微信充值，按次付费不囤月费**：告别外币卡门槛和一堆闲置订阅，一个余额池用多少扣多少；调用前先报价，支持单次预算与 API Key 消费上限，不怕 Agent 刷爆额度。
- 🎁 **新用户注册并验证邮箱即送 $1 免费体验额度**，先跑通再充值：👉 [立即体验 Anyuse](https://anyuse.app/?utm_source=clash-verge-rev)

---

## Features

- 基于性能强劲的 Rust 和 Tauri 2 框架
- 内置[Clash.Meta(mihomo)](https://github.com/MetaCubeX/mihomo)内核，并支持切换 `Alpha` 版本内核。
- 简洁美观的用户界面，支持自定义主题颜色、代理组/托盘图标以及 `CSS Injection`。
- 配置文件管理和增强（Merge 和 Script），配置文件语法提示。
- 系统代理和守卫、`TUN(虚拟网卡)` 模式。
- 可视化节点和规则编辑
- WebDav 配置备份和同步

### FAQ

Refer to [Doc FAQ Page](https://clash-verge-rev.github.io/faq/windows.html)

### Donation

[捐助Clash Verge Rev的开发](https://github.com/sponsors/clash-verge-rev)

## Development

See [CONTRIBUTING.md](./CONTRIBUTING.md) for more details.

To run the development server, execute the following commands after all prerequisites for **Tauri** are installed:

```shell
pnpm i
pnpm run prebuild
pnpm dev
```

`pnpm dev` runs the desktop app in debug mode against the single Service
channel: an installed service is reused, and an uninstalled one keeps the app
in Sidecar mode. Debug sessions keep their profiles and settings in the
isolated `.dev` application data directory.

## Contributions

Issue and PR welcome!

## Acknowledgement

Clash Verge rev was based on or inspired by these projects and so on:

- [zzzgydi/clash-verge](https://github.com/zzzgydi/clash-verge): A Clash GUI based on tauri. Supports Windows, macOS and Linux.
- [tauri-apps/tauri](https://github.com/tauri-apps/tauri): Build smaller, faster, and more secure desktop applications with a web frontend.
- [Dreamacro/clash](https://github.com/Dreamacro/clash): A rule-based tunnel in Go.
- [MetaCubeX/mihomo](https://github.com/MetaCubeX/mihomo): A rule-based tunnel in Go.
- [Fndroid/clash_for_windows_pkg](https://github.com/Fndroid/clash_for_windows_pkg): A Windows/macOS GUI based on Clash.
- [vitejs/vite](https://github.com/vitejs/vite): Next generation frontend tooling. It's fast!

## Privacy

Clash Verge Rev 不收集任何用户数据，配置与日志仅保存在本地。详见[隐私政策](./PRIVACY.md)。

Clash Verge Rev does not collect any user data; configuration and logs stay on
your own device. See the [Privacy Policy](./PRIVACY.md) for details.

## License

GPL-3.0 License. See [License here](./LICENSE) for details.

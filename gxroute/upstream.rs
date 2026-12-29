use crate::{
    config::Config,
    utils::{dirs, network::{NetworkManager, ProxyType}},
};
use anyhow::{Context as _, Result};
use tauri_plugin_notification::NotificationExt as _;

#[derive(serde::Deserialize)]
struct Release {
    tag_name: String,
    draft: bool,
    prerelease: bool,
}

fn stable_version(tag: &str) -> Option<[u64; 3]> {
    let mut parts = tag.trim_start_matches('v').split('.');
    let version = [parts.next()?.parse().ok()?, parts.next()?.parse().ok()?, parts.next()?.parse().ok()?];
    parts.next().is_none().then_some(version)
}

pub(super) async fn check(app: &tauri::AppHandle) -> Result<()> {
    if !Config::verge().await.latest_arc().auto_check_update.unwrap_or(true) {
        return Ok(());
    }
    let url = "https://api.github.com/repos/clash-verge-rev/clash-verge-rev/releases/latest";
    let network = NetworkManager::new();
    let current = stable_version(env!("CARGO_PKG_VERSION")).context("invalid GxRoute base version")?;
    for proxy in [ProxyType::Localhost, ProxyType::System, ProxyType::None] {
        let Ok(response) = network.get(url, proxy, Some(12), Some("GxRoute".into()), false).await else {
            continue;
        };
        if !response.status().is_success() {
            continue;
        }
        let release: Release = serde_json::from_str(response.text())?;
        let Some(latest) = stable_version(&release.tag_name) else {
            return Ok(());
        };
        if release.draft || release.prerelease || latest <= current {
            return Ok(());
        }
        let tag = format!("v{}.{}.{}", latest[0], latest[1], latest[2]);
        let marker = dirs::app_home_dir()?.join(".gxroute-upstream-notified");
        if tokio::fs::read_to_string(&marker).await.ok().as_deref() == Some(tag.as_str()) {
            return Ok(());
        }
        app.notification()
            .builder()
            .title(format!("GxRoute · 上游已发布 {tag}"))
            .body(format!("请到 GX-Swjtu/GxRoute 的 Actions 中运行 GxRoute Windows x64，填入 {tag} 拉取并编译新版本。"))
            .show()?;
        tokio::fs::write(marker, tag).await?;
        return Ok(());
    }
    anyhow::bail!("could not check the upstream stable release")
}

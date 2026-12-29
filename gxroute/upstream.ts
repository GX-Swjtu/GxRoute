import { ask } from '@tauri-apps/plugin-dialog'
import { fetch } from '@tauri-apps/plugin-http'
import i18n from 'i18next'

import { showNotice } from '@/services/notice-service'
import { openExternalUrl } from '@/utils/open-external-url'
import { version } from '@root/package.json'

const buildUrl = 'https://github.com/GX-Swjtu/GxRoute/actions/workflows/gxroute.yml'

export const checkUpstream = async (): Promise<string | null> => {
  const response = await fetch(
    'https://api.github.com/repos/clash-verge-rev/clash-verge-rev/releases/latest',
    {
      headers: { 'User-Agent': 'GxRoute/' + version },
      connectTimeout: 10000,
      signal: AbortSignal.timeout(15000),
    },
  )
  if (!response.ok) throw new Error('Upstream release check failed: ' + response.status)
  const release = await response.json()
  const tag = release.tag_name
  if (release.draft || release.prerelease || typeof tag !== 'string' || !/^v\d+\.\d+\.\d+$/.test(tag)) {
    return null
  }
  const current = version.split('.').map(Number)
  const latest = tag.slice(1).split('.').map(Number)
  const index = latest.findIndex((value, i) => value !== current[i])
  return index >= 0 && latest[index] > current[index] ? tag : null
}

export const offerUpstreamBuild = async (tag: string) => {
  const message = i18n.language?.startsWith('zh')
    ? '上游已发布 ' + tag + '。是否打开 GxRoute 构建页面？在 Run workflow 的 upstream_tag 中填入 ' + tag + ' 即可拉取源码并编译。'
    : 'Upstream ' + tag + ' is available. Open GxRoute Actions and enter ' + tag + ' in upstream_tag to build it?'
  try {
    if (await ask(message, { title: 'GxRoute' })) await openExternalUrl(buildUrl)
  } catch (error) {
    showNotice.error(error)
  }
}

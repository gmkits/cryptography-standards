import type { LocationQuery } from 'vue-router'

export const sections = [
  { tab: 'overview', label: '首页', icon: 'M3 10 12 3l9 7v10a1 1 0 0 1-1 1h-5v-8H9v8H4a1 1 0 0 1-1-1z' },
  { tab: 'library', label: '全部标准', icon: 'M4 4v16M9 4v16M14 5l4-1 3.5 15-4 1z' },
  { tab: 'latest', label: '最新发布', icon: 'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0M12 7v5l3.5 2' },
  { tab: 'topics', label: '专题导读', icon: 'm12 3 10 5-10 5L2 8zM2 12l10 5 10-5M2 16l10 5 10-5' },
  { tab: 'workspace', label: '阅读与批注', icon: 'M5 5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16l-7-4-7 4z' },
] as const

export function portalTab({ tab, q, cat }: LocationQuery) {
  return sections.find(item => item.tab === tab)?.tab ?? (q || cat ? 'library' : 'overview')
}

export const links = {
  gmkit: 'https://gmkit.cn',
  github: 'https://github.com/gmkits/cryptography-standards',
  blog: 'https://oldletter.cn',
  api: 'https://api.oldletter.cn',
}

export const contactEmail = 'yulin.1996@foxmail.com'

// 首页检索框右侧。未投放时只保留合作邮箱，配置示例见 site/README.md。
export const homePromotion: {
  title: string
  href: string
  image?: string
  sponsored?: boolean
} | null = null

// 侧栏底部的赞助位。留空时不渲染，logo 可使用 public 下的本地图标。
export const sponsors: { name: string; href: string; logo?: string }[] = []

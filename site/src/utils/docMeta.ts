import type { DocEntry } from '../types'

export const CATEGORY_OPTIONS = [
  {
    slug: 'gbt', prefix: 'GB/T', label: '国家标准',
    desc: '商用密码与信息安全相关的推荐性国家标准。',
  },
  {
    slug: 'gmt', prefix: 'GM/T', label: '行业标准',
    desc: '现行密码行业标准，涵盖算法、设备接口、证书格式、安全协议和测评规范。',
  },
  {
    slug: 'gmz', prefix: 'GM/Z', label: '指导文件',
    desc: '密码行业标准化指导性技术文件。',
  },
  {
    slug: 'gmy', prefix: 'GM/Y', label: '研究报告',
    desc: '密码标准使用指南和行业研究报告，涉及后量子密码、隐私计算等方向。',
  },
  {
    slug: 'gbt-deprecated', prefix: 'GB/T', label: '废止国标',
    desc: '已废止或被替代的国家标准，供核对历史条文和旧版系统时参考。',
  },
  {
    slug: 'gmt-deprecated', prefix: 'GM/T', label: '废止行标',
    desc: '已废止或被替代的密码行业标准，供对照新旧版本。',
  },
  {
    slug: 'english', prefix: 'EN', label: '英文译本',
    desc: 'SM2、SM3、SM4、SM9、祖冲之等密码算法的英文标准文本。',
  },
  {
    slug: 'public', prefix: 'DOC', label: '公开文档',
    desc: '公开发布的算法描述、参数草案和技术参考资料。',
  },
] as const

export function getCategoryMeta(category: unknown) {
  return CATEGORY_OPTIONS.find(item => item.slug === category)
}

// 只调整结果开头同一版标准的分册顺序，正文引用和其他年份仍按相关度排列。
export function orderSeries(docs: DocEntry[], query: string): DocEntry[] {
  const series = docs[0]?.standardCode.match(/^(.+ (\d+))\.\d+-(\d{4})$/)
  if (!series || /\d+\.\d+/.test(query)) return docs
  const [, prefix, number, year] = series
  const end = docs.findIndex(d => !d.standardCode.startsWith(prefix + '.') || d.year !== year)
  if (end !== -1 && !query.split(/\s+/).includes(number)) return docs

  const count = end === -1 ? docs.length : end
  const parts = docs.slice(0, count).sort((a, b) =>
    a.standardCode.localeCompare(b.standardCode, 'zh-CN', { numeric: true }))
  return parts.concat(docs.slice(count))
}

const DOMAIN_RULES: Array<{ label: string; pattern: RegExp }> = [
  { label: 'SM2', pattern: /\bSM2\b|椭圆曲线公钥密码/i },
  { label: 'SM3', pattern: /\bSM3\b|密码杂凑算法/i },
  { label: 'SM4', pattern: /\bSM4\b|分组密码算法/i },
  { label: 'SM9', pattern: /\bSM9\b|标识密码/i },
  { label: 'ZUC 祖冲之', pattern: /\bZUC\b|祖冲之/i },
  { label: '密评合规', pattern: /39786|0115|5001|安全性评估|密码应用基本要求|密码标准使用指南|设计指南/i },
  { label: '设备与钥匙接口', pattern: /0018|0016|0017|0028|密码设备应用接口|智能密码钥匙|密码模块/i },
  { label: '电子签章', pattern: /0031|电子签章|电子印章/i },
  { label: 'SSL / IPSec', pattern: /SSL|TLCP|IPSec|VPN|传输层密码/i },
  { label: 'PKI / 证书', pattern: /证书|PKI|公钥基础设施|CA|密钥管理|时间戳/i },
  { label: 'RFID 射频', pattern: /0035|射频识别|电子标签/i },
  { label: '前沿密码', pattern: /量子|区块链|隐私计算|同态|多方安全|白盒|门限|协同/i },
]

export function detectDomainTags(doc: DocEntry, maxCount = 2): string[] {
  const hay = `${doc.standardCode} ${doc.title} ${doc.titleEn || ''}`
  const out: string[] = []
  for (const rule of DOMAIN_RULES) {
    if (rule.pattern.test(hay)) {
      out.push(rule.label)
      if (out.length >= maxCount) break
    }
  }
  return out
}

export function isDeprecatedDoc(doc: DocEntry): boolean {
  return doc.category === 'gmt-deprecated' || doc.category === 'gbt-deprecated' || doc.statusLabel === '废止'
}

export function isRecentDoc(doc: DocEntry): boolean {
  if (isDeprecatedDoc(doc)) return false
  return doc.year >= '2025' || (doc.publishDate || '') >= '2025'
}

export function isUpgradedToNational(doc: DocEntry): boolean {
  // 密标委 gmbz.org.cn UP_GB_FLAG 字典：'1' = 否，'2' = 是（已转化为国家标准）
  const flag = (doc.upgradedToNationalFlag || '').trim()
  return flag === '是' || flag === '2' || flag.toLowerCase() === 'true'
}

export interface TopicQuickLink {
  label: string
  query: string
  category?: string
}

export interface CryptoTopicDefinition {
  id: string
  title: string
  shortLabel: string
  subtitle: string
  guide: string
  quickLinks: TopicQuickLink[]
  match: (doc: DocEntry) => boolean
}

export const CRYPTO_TOPICS: CryptoTopicDefinition[] = [
  {
    id: 'sm2',
    title: 'SM2 椭圆曲线公钥密码体系',
    shortLabel: 'SM2 公钥密码',
    subtitle: '数字签名、密钥交换与加密',
    guide: '先看 GM/T 0009 使用规范，再对照 GB/T 32918 系列的算法与参数。消息格式见 GM/T 0010。',
    quickLinks: [
      { label: 'GB/T 32918 国标', query: '32918' },
      { label: 'GM/T 0003 行标', query: '0003' },
      { label: 'GM/T 0009 使用规范', query: '0009' },
      { label: 'GM/T 0010 消息语法', query: '0010' },
    ],
    match: (d) =>
      /\bSM2\b|32918|0003|0009|0010|0015|椭圆曲线/i.test(`${d.standardCode} ${d.title}`),
  },
  {
    id: 'sm3-sm4',
    title: 'SM3 密码杂凑与 SM4 分组密码',
    shortLabel: 'SM3 与 SM4',
    subtitle: '密码杂凑与分组密码',
    guide: 'SM3 见 GB/T 32905，SM4 见 GB/T 32907。分组密码的工作模式可查阅 GB/T 17964。',
    quickLinks: [
      { label: 'GB/T 32905 SM3', query: '32905' },
      { label: 'GM/T 0004 SM3', query: '0004' },
      { label: 'GB/T 32907 SM4', query: '32907' },
      { label: 'GB/T 17964 工作模式', query: '17964' },
    ],
    match: (d) =>
      /\bSM3\b|\bSM4\b|32905|32907|0002|0004|17964|36624|杂凑|分组密码/i.test(
        `${d.standardCode} ${d.title}`
      ),
  },
  {
    id: 'sm9-zuc',
    title: 'SM9 标识密码与祖冲之序列密码',
    shortLabel: 'SM9 与祖冲之',
    subtitle: '标识密码与序列密码',
    guide: 'SM9 的五个部分见 GM/T 0044 系列。祖冲之序列密码见 GM/T 0001 系列，其中第 4 部分介绍鉴别式加密。',
    quickLinks: [
      { label: 'GM/T 0044-2025 新版', query: 'SM9 0044 2025', category: 'gmt' },
      { label: 'GB/T 38635 SM9 国标', query: '38635' },
      { label: 'GM/T 0001 ZUC', query: '0001' },
      { label: 'GB/T 33133 ZUC 国标', query: '33133' },
    ],
    match: (d) =>
      /\bSM9\b|\bZUC\b|祖冲之|标识密码|0044|38635|0001|33133/i.test(
        `${d.standardCode} ${d.title}`
      ),
  },
  {
    id: 'miping',
    title: '商用密码应用安全性评估（密评合规）',
    shortLabel: '密码应用评估',
    subtitle: '基本要求、设计与测评',
    guide: 'GB/T 39786 介绍密码应用基本要求，GM/T 0115 给出测评要求。也可以从 GM/Y 5001《密码标准使用指南》开始阅读。',
    quickLinks: [
      { label: 'GB/T 39786 基本要求', query: '39786' },
      { label: 'GM/Y 5001-2025 指南', query: '5001' },
      { label: 'GM/T 0115 测评要求', query: '0115' },
      { label: 'GB/T 43207 设计指南', query: '43207' },
    ],
    match: (d) =>
      /39786|0115|5001|43207|安全性评估|密码应用|测评|使用指南/i.test(
        `${d.standardCode} ${d.title}`
      ),
  },
  {
    id: 'device-api',
    title: '密码设备、智能钥匙与电子签章接口',
    shortLabel: '设备与签章接口',
    subtitle: '密码设备、智能钥匙与电子签章',
    guide: '密码设备应用接口见 GM/T 0018，智能密码钥匙接口见 GM/T 0016，安全电子签章见 GM/T 0031。',
    quickLinks: [
      { label: 'GM/T 0018 SDF接口', query: '0018' },
      { label: 'GM/T 0016 SKF钥匙', query: '0016' },
      { label: 'GM/T 0028 密码模块', query: '0028' },
      { label: 'GM/T 0031-2025 签章', query: '0031' },
    ],
    match: (d) =>
      /0018|0016|0017|0019|0028|0031|37092|38540|密码设备|智能密码钥匙|密码模块|电子签章|电子印章|协同签名/i.test(
        `${d.standardCode} ${d.title}`
      ),
  },
  {
    id: 'protocol-pki',
    title: '安全通信协议、PKI 证书与射频物联',
    shortLabel: '协议与证书',
    subtitle: '安全通信、数字证书与射频识别',
    guide: '传输层密码协议见 GB/T 38636，SSL VPN 见 GM/T 0024。射频识别相关标准收录在 GM/T 0035 系列。',
    quickLinks: [
      { label: 'GB/T 38636 TLCP', query: '38636' },
      { label: 'GM/T 0024 SSL VPN', query: '0024' },
      { label: 'GM/T 0022 IPSec', query: '0022' },
      { label: 'GM/T 0035-2025 RFID', query: '0035' },
    ],
    match: (d) =>
      /38636|0024|0022|0014|0015|0034|0035|SSL|IPSec|VPN|证书|PKI|射频识别/i.test(
        `${d.standardCode} ${d.title}`
      ),
  },
]

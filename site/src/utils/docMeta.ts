import type { DocEntry } from '../types'

export type BadgeTone = 'green' | 'blue' | 'indigo' | 'cyan' | 'amber' | 'purple' | 'slate'

export interface CategoryVisualMeta {
  slug: string
  label: string
  shortBadge: string
  codePrefix: string
  tone: BadgeTone
  desc: string
}

export const CATEGORY_META_MAP: Record<string, CategoryVisualMeta> = {
  gbt: {
    slug: 'gbt',
    label: 'GB/T 密码国家标准',
    shortBadge: '国标 GB/T',
    codePrefix: 'GB/T',
    tone: 'blue',
    desc: '国家市场监督管理总局与国家标准化管理委员会发布的商用密码与信息安全国家标准，多由成熟行标转化升级而来。',
  },
  gmt: {
    slug: 'gmt',
    label: 'GM/T 密码行业标准（现行）',
    shortBadge: '现行 GM/T',
    codePrefix: 'GM/T',
    tone: 'green',
    desc: '国家密码管理局发布的现行有效密码行业标准，覆盖核心算法、设备接口、证书格式、安全协议与测评规范。',
  },
  gmz: {
    slug: 'gmz',
    label: 'GM/Z 行业指导性标准',
    shortBadge: '指导 GM/Z',
    codePrefix: 'GM/Z',
    tone: 'indigo',
    desc: '密码行业标准化指导性技术文件，为密码术语定义、技术演进路线与标准化建设提供参考框架。',
  },
  gmy: {
    slug: 'gmy',
    label: 'GM/Y 密码行业研究报告',
    shortBadge: '报告 GM/Y',
    codePrefix: 'GM/Y',
    tone: 'cyan',
    desc: '密码行业标准化研究报告与标准使用指南（含 2025 新版《密码标准使用指南》及后量子、隐私计算前沿报告）。',
  },
  'gbt-deprecated': {
    slug: 'gbt-deprecated',
    label: 'GB/T 历史废止与替代归档',
    shortBadge: '国标废止',
    codePrefix: '历史国标',
    tone: 'amber',
    desc: '已被 2024—2026 新版国家标准修订替代或正式废止的历史 GB/T 国标原件，保留供存量系统兼容与历史条文对照。',
  },
  'gmt-deprecated': {
    slug: 'gmt-deprecated',
    label: 'GM/T 历史废止与替代归档',
    shortBadge: '历史废止',
    codePrefix: '历史版',
    tone: 'amber',
    desc: '已被 2023—2025 新版标准修订替代或正式废止的历史行业标准原件，保留供存量系统兼容与历史版本条文比对。',
  },
  english: {
    slug: 'english',
    label: '国密标准英文译本',
    shortBadge: '英文 EN',
    codePrefix: 'EN',
    tone: 'slate',
    desc: 'SM2、SM3、SM4、SM9 与 ZUC 祖冲之等核心商用密码算法的英文版标准文本，便于国际化工程对接与学术引用。',
  },
  public: {
    slug: 'public',
    label: '公开技术文档与草案',
    shortBadge: '公开文献',
    codePrefix: 'DOC',
    tone: 'purple',
    desc: '公开发布的密码算法描述、参数草案及配套密码工程参考技术资料。',
  },
}

export const ORDERED_CATEGORY_CARDS: CategoryVisualMeta[] = [
  CATEGORY_META_MAP.gbt,
  CATEGORY_META_MAP.gmt,
  CATEGORY_META_MAP.gmy,
  CATEGORY_META_MAP.gmz,
  CATEGORY_META_MAP['gbt-deprecated'],
  CATEGORY_META_MAP['gmt-deprecated'],
  CATEGORY_META_MAP.english,
  CATEGORY_META_MAP.public,
]

export function getCategoryMeta(category: string): CategoryVisualMeta {
  return (
    CATEGORY_META_MAP[category] || {
      slug: category,
      label: '标准文献',
      shortBadge: '标准',
      codePrefix: 'STD',
      tone: 'slate',
      desc: '密码标准技术文献。',
    }
  )
}

export interface DomainTag {
  label: string
  tone: BadgeTone
}

const DOMAIN_RULES: Array<{ label: string; tone: BadgeTone; pattern: RegExp }> = [
  { label: 'SM2', tone: 'green', pattern: /\bSM2\b|椭圆曲线公钥密码/i },
  { label: 'SM3', tone: 'blue', pattern: /\bSM3\b|密码杂凑算法/i },
  { label: 'SM4', tone: 'indigo', pattern: /\bSM4\b|分组密码算法/i },
  { label: 'SM9', tone: 'purple', pattern: /\bSM9\b|标识密码/i },
  { label: 'ZUC 祖冲之', tone: 'cyan', pattern: /\bZUC\b|祖冲之/i },
  { label: '密评合规', tone: 'amber', pattern: /39786|0115|5001|安全性评估|密码应用基本要求|密码标准使用指南|设计指南/i },
  { label: '设备与钥匙接口', tone: 'cyan', pattern: /0018|0016|0017|0028|密码设备应用接口|智能密码钥匙|密码模块/i },
  { label: '电子签章', tone: 'green', pattern: /0031|电子签章|电子印章/i },
  { label: 'SSL / IPSec', tone: 'indigo', pattern: /SSL|TLCP|IPSec|VPN|传输层密码/i },
  { label: 'PKI / 证书', tone: 'blue', pattern: /证书|PKI|公钥基础设施|CA|密钥管理|时间戳/i },
  { label: 'RFID 射频', tone: 'slate', pattern: /0035|射频识别|电子标签/i },
  { label: '前沿密码', tone: 'purple', pattern: /量子|区块链|隐私计算|同态|多方安全|白盒|门限|协同/i },
]

export function detectDomainTags(doc: DocEntry, maxCount = 2): DomainTag[] {
  const hay = `${doc.standardCode} ${doc.title} ${doc.titleEn || ''}`
  const out: DomainTag[] = []
  for (const rule of DOMAIN_RULES) {
    if (rule.pattern.test(hay)) {
      out.push({ label: rule.label, tone: rule.tone })
      if (out.length >= maxCount) break
    }
  }
  return out
}

export function isDeprecatedDoc(doc: DocEntry): boolean {
  return doc.category === 'gmt-deprecated' || doc.category === 'gbt-deprecated' || doc.statusLabel === '废止'
}

export function isLatest2025Doc(doc: DocEntry): boolean {
  if (isDeprecatedDoc(doc)) return false
  return doc.year === '2025' || doc.year === '2026' || (doc.publishDate || '') >= '2025'
}

export function isUpgradedToNational(doc: DocEntry): boolean {
  // 密标委 gmbz.org.cn UP_GB_FLAG 字典：'1' = 否，'2' = 是（已转化为国家标准）
  const flag = (doc.upgradedToNationalFlag || '').trim()
  return flag === '是' || flag === '2' || flag.toLowerCase() === 'true'
}

export interface TopicQuickLink {
  label: string
  query: string
}

export interface CryptoTopicDefinition {
  id: string
  title: string
  shortLabel: string
  badge: string
  tone: BadgeTone
  icon: 'key' | 'hash' | 'id' | 'shield' | 'chip' | 'network'
  summary: string
  guide: string
  quickLinks: TopicQuickLink[]
  match: (doc: DocEntry) => boolean
}

export const CRYPTO_TOPICS: CryptoTopicDefinition[] = [
  {
    id: 'sm2',
    title: 'SM2 椭圆曲线公钥密码体系',
    shortLabel: 'SM2 公钥体系',
    badge: '签名 · 协商 · 加密',
    tone: 'green',
    icon: 'key',
    summary: '基于 256 位素域椭圆曲线的国产非对称密码核心标准，覆盖算法总则、数字签名、密钥交换、公钥加密及工程使用规范。',
    guide: '工程落地建议先读 GM/T 0009（使用规范，明确默认 ID 与预处理 Z 值）与 GM/T 0010（ASN.1 消息语法），再对照 GB/T 32918.1~5 算法参数。',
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
    shortLabel: 'SM3 & SM4',
    badge: '摘要 · 对称分组',
    tone: 'blue',
    icon: 'hash',
    summary: '256 位密码杂凑算法 SM3 与 128 位分组密码算法 SM4（含 CBC / CTR / GCM 等分组密码工作模式与鉴别加密规范）。',
    guide: 'SM3 常用于数字签名预处理、HMAC 消息认证与密钥派生；SM4 工程选型推荐优先查阅支持认证加密的 GCM 工作模式（GB/T 36624 / GB/T 17964）。',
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
    title: 'SM9 标识密码（2025新版）与 ZUC 祖冲之',
    shortLabel: 'SM9 & ZUC',
    badge: '2025 修订 · 序列密码',
    tone: 'purple',
    icon: 'id',
    summary: '以手机号/邮箱直接作为公钥的无证书标识密码 SM9（已全面同步至 2025 修订版），以及 4G/5G 通信标准化的祖冲之序列密码。',
    guide: 'GM/T 0044.1~5-2025 全 5 部分已正式替代 2016 旧版行标；ZUC 除传统机密性/完整性（0001.1~3）外，新增了 2024 版鉴别式加密机制（GM/T 0001.4-2024）。',
    quickLinks: [
      { label: 'GM/T 0044-2025 新版', query: '0044' },
      { label: 'GB/T 38635 SM9国标', query: '38635' },
      { label: 'GM/T 0001 ZUC', query: '0001' },
      { label: 'GB/T 33133 ZUC国标', query: '33133' },
    ],
    match: (d) =>
      /\bSM9\b|\bZUC\b|祖冲之|标识密码|0044|38635|0001|33133/i.test(
        `${d.standardCode} ${d.title}`
      ),
  },
  {
    id: 'miping',
    title: '商用密码应用安全性评估（密评合规）',
    shortLabel: '商密密评合规',
    badge: '等保关基必读',
    tone: 'amber',
    icon: 'shield',
    summary: '政企与关键信息基础设施商密改造、方案编制与密评验收的核心法规标准集，覆盖物理、网络、设备、应用四层密码要求。',
    guide: '密评改造必读三件套：GB/T 39786-2021（基本要求）、GM/T 0115（测评要求）、以及最新发布的 GM/Y 5001-2025《密码标准使用指南》。',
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
    shortLabel: '硬件与签章接口',
    badge: 'SDF · SKF · HSM',
    tone: 'cyan',
    icon: 'chip',
    summary: '服务器密码机（SDF）、智能密码钥匙（SKF）、密码模块安全等级（Level 1~4）、云密码机及 2025 新版安全电子签章规范。',
    guide: '对接硬件密码机查 GM/T 0018-2023（SDF），对接 USBKey/移动端终端钥匙查 GM/T 0016-2023（SKF），电子合同印章查 GM/T 0031-2025。',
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
    shortLabel: '协议 · PKI · 物联',
    badge: 'TLCP · IPSec · RFID',
    tone: 'indigo',
    icon: 'network',
    summary: '国密双证书传输层协议（TLCP / SSL VPN）、IPSec VPN、数字证书认证系统（CA/KMC）及 2025 新版射频识别（RFID）系列标准。',
    guide: '国密 HTTPS/网关握手参见 GB/T 38636（TLCP）与 GM/T 0024（SSL VPN）；RFID 标签与读写器双向鉴别已更新至 GM/T 0035.1~5-2025。',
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

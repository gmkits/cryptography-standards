declare global {
  const __DATA_VERSION__: string
  const __PDFJS_WORKER_URL__: string
}

export interface DocEntry {
  id: string
  title: string
  standardCode: string
  category: string
  categoryLabel: string
  year: string
  titleEn: string
  publishDate: string
  implementDate: string
  status: string
  statusLabel: string
  standardType: string
  standardTypeLabel: string
  workingGroup: string
  workingGroupLabel: string
  draftingOrg: string
  responsibleOrg: string
  adoptionType: string
  adoptionTypeLabel: string
  upgradedToNationalFlag: string
  remotePdfPath: string
  metadataSource: string
  matchConfidence: string
  matchKey: string
  pageCount: number
  fileSize?: number
  sha256?: string
  pdfKey: string
  coverKey: string
  pdfUrl: string
  coverUrl: string
  localCoverPath?: string
  sourceRelPath?: string
  updatedAt: string
}

export interface SearchDoc {
  id: string
  standardCode: string
  title: string
  category: string
  categoryLabel: string
  year: string
  titleEn: string
  publishDate: string
  implementDate: string
  statusLabel: string
  standardTypeLabel: string
  workingGroupLabel: string
  draftingOrg: string
  responsibleOrg: string
  textExcerpt: string
  fulltext: string
}

export type AnnotationTool = 'select' | 'highlight' | 'rect' | 'ink' | 'note'

export interface NormalizedRect {
  x: number
  y: number
  w: number
  h: number
}

export interface PdfAnnotation {
  id: string
  docId: string
  page: number
  type: Exclude<AnnotationTool, 'select'>
  color: string
  rects?: NormalizedRect[]
  points?: Array<[number, number]>
  point?: [number, number]
  quote?: string
  comment: string
  createdAt: string
  updatedAt: string
}

export const ANNOTATION_COLORS = [
  { name: '琥珀黄', value: '#f59e0b' },
  { name: '青松绿', value: '#0f766e' },
  { name: '朱砂红', value: '#dc2626' },
  { name: '靛青蓝', value: '#2563eb' },
  { name: '紫罗兰', value: '#7c3aed' },
] as const

export const CATEGORY_OPTIONS = [
  { slug: 'all', label: '全部' },
  { slug: 'gbt', label: '国家标准' },
  { slug: 'gmt', label: '行业标准（现行）' },
  { slug: 'gmz', label: '行业指导性标准' },
  { slug: 'gmy', label: '行业研究报告' },
  { slug: 'gbt-deprecated', label: '国家标准（废止）' },
  { slug: 'gmt-deprecated', label: '行业标准（废止）' },
  { slug: 'public', label: '公开文档' },
  { slug: 'english', label: '英文标准' },
] as const

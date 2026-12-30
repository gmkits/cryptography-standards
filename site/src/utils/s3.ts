import type { DocEntry } from '../types'

function cleanBaseUrl(raw?: string): string {
  return (raw ?? '').trim().replace(/\/+$/, '')
}

/**
 * 解析 PDF 直连地址：
 * - 生产环境严格仅使用 S3 直连地址（优先 VITE_S3_PUBLIC_BASE_URL，其次构建时写入的 doc.pdfUrl），不回退 GitHub；
 * - 仅在本地 `vite dev` 且未配置 S3 域名时使用开发中间件 `/__local_pdf__/` 便于本地调试。
 */
export function resolvePdfUrl(doc: DocEntry): string {
  const runtimeBase = cleanBaseUrl(import.meta.env.VITE_S3_PUBLIC_BASE_URL as string | undefined)
  if (runtimeBase && doc.pdfKey) {
    return `${runtimeBase}/${doc.pdfKey.replace(/^\/+/, '')}`
  }
  if (doc.pdfUrl) {
    return doc.pdfUrl
  }
  if (import.meta.env.DEV && doc.sourceRelPath) {
    return `/__local_pdf__/${encodeURIComponent(doc.sourceRelPath)}`
  }
  return ''
}

export function resolveCoverUrl(doc: DocEntry): string {
  const runtimeBase = cleanBaseUrl(import.meta.env.VITE_S3_PUBLIC_BASE_URL as string | undefined)
  if (runtimeBase && doc.coverKey) {
    return `${runtimeBase}/${doc.coverKey.replace(/^\/+/, '')}`
  }
  return doc.coverUrl
}

export function formatFileSize(bytes?: number): string {
  if (!bytes || bytes <= 0) return ''
  if (bytes < 1024 * 1024) {
    return `${(bytes / 1024).toFixed(0)} KB`
  }
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

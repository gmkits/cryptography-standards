import { PDFDocument, rgb } from 'pdf-lib'
import type { PDFDocumentProxy } from 'pdfjs-dist'
import type { PdfAnnotation } from '../types'

function hexToRgbTuple(hex: string): [number, number, number] {
  const clean = hex.replace('#', '').trim()
  if (clean.length !== 6) return [0.96, 0.62, 0.04]
  const r = Number.parseInt(clean.slice(0, 2), 16) / 255
  const g = Number.parseInt(clean.slice(2, 4), 16) / 255
  const b = Number.parseInt(clean.slice(4, 6), 16) / 255
  return [r, g, b]
}

/**
 * 将中文批注便签渲染为高分 PNG 贴图嵌入 PDF，无需联网下载十几 MB 的中文字体包即可完美保留中文批注。
 */
async function renderNoteCalloutPng(
  badgeIndex: number,
  comment: string,
  colorHex: string
): Promise<{ pngBytes: Uint8Array; widthPt: number; heightPt: number }> {
  const dpr = 2
  const maxWidthPx = 260
  const paddingPx = 10
  const fontSizePx = 12
  const lineHeightPx = 17
  const titleText = `#${badgeIndex} 批注`
  const bodyText = (comment || '（无文字内容）').trim()

  const measureCanvas = document.createElement('canvas')
  const mCtx = measureCanvas.getContext('2d')!
  mCtx.font = `500 ${fontSizePx}px -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif`

  const lines: string[] = []
  for (const rawPara of bodyText.split(/\r?\n/)) {
    let current = ''
    for (const ch of rawPara) {
      const candidate = current + ch
      if (mCtx.measureText(candidate).width > maxWidthPx - paddingPx * 2 && current.length > 0) {
        lines.push(current)
        current = ch
      } else {
        current = candidate
      }
    }
    lines.push(current || ' ')
  }
  const cappedLines = lines.slice(0, 10)
  if (lines.length > 10) {
    cappedLines[9] = `${cappedLines[9].slice(0, -1)}…`
  }

  let contentWidth = mCtx.measureText(titleText).width + 24
  for (const line of cappedLines) {
    contentWidth = Math.max(contentWidth, mCtx.measureText(line).width)
  }
  const boxWidth = Math.min(maxWidthPx, Math.max(120, Math.ceil(contentWidth + paddingPx * 2)))
  const headerHeight = 22
  const boxHeight = headerHeight + cappedLines.length * lineHeightPx + paddingPx

  const canvas = document.createElement('canvas')
  canvas.width = boxWidth * dpr
  canvas.height = boxHeight * dpr
  const ctx = canvas.getContext('2d')!
  ctx.scale(dpr, dpr)

  // 背景卡片
  ctx.fillStyle = 'rgba(255, 253, 245, 0.96)'
  ctx.strokeStyle = colorHex
  ctx.lineWidth = 1.5
  ctx.beginPath()
  ctx.roundRect(1, 1, boxWidth - 2, boxHeight - 2, 6)
  ctx.fill()
  ctx.stroke()

  // 顶部色条
  ctx.fillStyle = colorHex
  ctx.beginPath()
  ctx.roundRect(1, 1, boxWidth - 2, headerHeight, [6, 6, 0, 0])
  ctx.fill()

  ctx.fillStyle = '#ffffff'
  ctx.font = `700 11px -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif`
  ctx.fillText(titleText, paddingPx, 15)

  ctx.fillStyle = '#1e293b'
  ctx.font = `500 ${fontSizePx}px -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif`
  cappedLines.forEach((line, idx) => {
    ctx.fillText(line, paddingPx, headerHeight + 14 + idx * lineHeightPx)
  })

  const blob: Blob = await new Promise((resolve, reject) => {
    canvas.toBlob((b) => (b ? resolve(b) : reject(new Error('生成批注贴图失败'))), 'image/png')
  })
  const pngBytes = new Uint8Array(await blob.arrayBuffer())
  return {
    pngBytes,
    widthPt: boxWidth * 0.78,
    heightPt: boxHeight * 0.78,
  }
}

async function applyAnnotationsToPdfDoc(pdfDoc: PDFDocument, annotations: PdfAnnotation[]) {
  const pages = pdfDoc.getPages()
  let noteCounter = 0

  for (const ann of annotations) {
    const page = pages[ann.page - 1]
    if (!page) continue
    const { width, height } = page.getSize()
    const [r, g, b] = hexToRgbTuple(ann.color)
    const strokeColor = rgb(r, g, b)

    if (ann.type === 'highlight' && ann.rects) {
      for (const rect of ann.rects) {
        const pdfX = rect.x * width
        const pdfW = rect.w * width
        const pdfH = rect.h * height
        const pdfY = height - (rect.y + rect.h) * height
        page.drawRectangle({
          x: pdfX,
          y: pdfY,
          width: pdfW,
          height: pdfH,
          color: strokeColor,
          opacity: 0.28,
        })
      }
      if (ann.comment.trim() && ann.rects[0]) {
        noteCounter += 1
        const first = ann.rects[0]
        const callout = await renderNoteCalloutPng(noteCounter, ann.comment, ann.color)
        const img = await pdfDoc.embedPng(callout.pngBytes)
        const targetX = Math.min(width - callout.widthPt - 8, Math.max(8, first.x * width))
        const targetY = Math.max(8, height - (first.y + first.h) * height - callout.heightPt - 4)
        page.drawImage(img, {
          x: targetX,
          y: targetY,
          width: callout.widthPt,
          height: callout.heightPt,
        })
      }
    } else if (ann.type === 'rect' && ann.rects) {
      for (const rect of ann.rects) {
        const pdfX = rect.x * width
        const pdfW = rect.w * width
        const pdfH = rect.h * height
        const pdfY = height - (rect.y + rect.h) * height
        page.drawRectangle({
          x: pdfX,
          y: pdfY,
          width: pdfW,
          height: pdfH,
          borderColor: strokeColor,
          borderWidth: 1.8,
          color: strokeColor,
          opacity: 0.06,
        })
      }
      if (ann.comment.trim() && ann.rects[0]) {
        noteCounter += 1
        const first = ann.rects[0]
        const callout = await renderNoteCalloutPng(noteCounter, ann.comment, ann.color)
        const img = await pdfDoc.embedPng(callout.pngBytes)
        const targetX = Math.min(width - callout.widthPt - 8, Math.max(8, first.x * width))
        const targetY = Math.max(8, height - (first.y + first.h) * height - callout.heightPt - 4)
        page.drawImage(img, {
          x: targetX,
          y: targetY,
          width: callout.widthPt,
          height: callout.heightPt,
        })
      }
    } else if (ann.type === 'ink' && ann.points && ann.points.length >= 2) {
      for (let i = 0; i < ann.points.length - 1; i += 1) {
        const [x1, y1] = ann.points[i]
        const [x2, y2] = ann.points[i + 1]
        page.drawLine({
          start: { x: x1 * width, y: height - y1 * height },
          end: { x: x2 * width, y: height - y2 * height },
          thickness: 2,
          color: strokeColor,
          opacity: 0.88,
        })
      }
    } else if (ann.type === 'note' && ann.point) {
      noteCounter += 1
      const [nx, ny] = ann.point
      const cx = nx * width
      const cy = height - ny * height
      page.drawCircle({
        x: cx,
        y: cy,
        size: 7,
        color: strokeColor,
        opacity: 0.92,
      })
      const callout = await renderNoteCalloutPng(noteCounter, ann.comment, ann.color)
      const img = await pdfDoc.embedPng(callout.pngBytes)
      const targetX = Math.min(width - callout.widthPt - 8, Math.max(8, cx + 10))
      const targetY = Math.min(height - callout.heightPt - 8, Math.max(8, cy - callout.heightPt + 8))
      page.drawImage(img, {
        x: targetX,
        y: targetY,
        width: callout.widthPt,
        height: callout.heightPt,
      })
    }
  }
}

async function buildUnlockedFallbackPdf(pdfjsDoc: PDFDocumentProxy): Promise<PDFDocument> {
  const newDoc = await PDFDocument.create()
  for (let p = 1; p <= pdfjsDoc.numPages; p += 1) {
    const page = await pdfjsDoc.getPage(p)
    const baseVp = page.getViewport({ scale: 1 })
    const renderVp = page.getViewport({ scale: 2 })
    const canvas = document.createElement('canvas')
    canvas.width = Math.ceil(renderVp.width)
    canvas.height = Math.ceil(renderVp.height)
    await page.render({ canvas, viewport: renderVp }).promise
    const blob: Blob = await new Promise((resolve, reject) => {
      canvas.toBlob((b) => (b ? resolve(b) : reject(new Error('页面光栅化失败'))), 'image/jpeg', 0.88)
    })
    const jpgBytes = new Uint8Array(await blob.arrayBuffer())
    const jpgImg = await newDoc.embedJpg(jpgBytes)
    const outPage = newDoc.addPage([baseVp.width, baseVp.height])
    outPage.drawImage(jpgImg, {
      x: 0,
      y: 0,
      width: baseVp.width,
      height: baseVp.height,
    })
    page.cleanup()
  }
  return newDoc
}

export async function exportAnnotatedPdf(options: {
  pdfjsDoc: PDFDocumentProxy | null
  pdfUrl: string
  annotations: PdfAnnotation[]
  filenameBase: string
}): Promise<void> {
  const { pdfjsDoc, pdfUrl, annotations, filenameBase } = options
  let rawBytes: Uint8Array
  if (pdfjsDoc) {
    rawBytes = await pdfjsDoc.getData()
  } else {
    const resp = await fetch(pdfUrl)
    if (!resp.ok) {
      throw new Error(`下载原版 PDF 失败 (HTTP ${resp.status})`)
    }
    rawBytes = new Uint8Array(await resp.arrayBuffer())
  }

  let pdfDoc: PDFDocument
  try {
    pdfDoc = await PDFDocument.load(rawBytes)
    await applyAnnotationsToPdfDoc(pdfDoc, annotations)
  } catch {
    if (!pdfjsDoc) {
      throw new Error('该 PDF 含权限锁，请等待在线阅读器加载完成后再导出带批注版本')
    }
    pdfDoc = await buildUnlockedFallbackPdf(pdfjsDoc)
    await applyAnnotationsToPdfDoc(pdfDoc, annotations)
  }

  const outBytes = await pdfDoc.save()
  const blob = new Blob([outBytes as BlobPart], { type: 'application/pdf' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  const suffix = annotations.length > 0 ? '-批注版.pdf' : '.pdf'
  link.download = `${filenameBase}${suffix}`
  link.click()
  URL.revokeObjectURL(url)
}

<template>
  <div class="pdf-annotator">
    <!-- 顶部吸顶批注与阅读工具栏 -->
    <div class="annotator-bar">
      <div class="tool-group" role="toolbar" aria-label="PDF 批注工具">
        <button
          v-for="item in TOOLS"
          :key="item.id"
          type="button"
          :class="['tool-btn', { active: activeTool === item.id }]"
          :title="item.tip"
          @click="selectTool(item.id)"
        >
          <span class="tool-dot" v-if="item.id !== 'select'" :style="{ background: activeColor }"></span>
          <span>{{ item.label }}</span>
        </button>

        <button
          v-if="hasSelectionInReader"
          type="button"
          class="selection-highlight-btn"
          @click="highlightCurrentTextSelection"
        >
          荧光高亮所选文字
        </button>
      </div>

      <div class="bar-right">
        <div class="color-picker" aria-label="批注颜色">
          <button
            v-for="c in ANNOTATION_COLORS"
            :key="c.value"
            type="button"
            :class="['color-swatch', { active: activeColor === c.value }]"
            :style="{ backgroundColor: c.value }"
            :title="c.name"
            @click="activeColor = c.value"
          />
        </div>

        <div class="zoom-controls">
          <button type="button" class="mini-btn" @click="stepZoom(-1)" :disabled="zoomIndex <= 0" title="缩小">−</button>
          <select v-model.number="zoomPercent" class="zoom-select" aria-label="缩放比例">
            <option v-for="z in ZOOM_PRESETS" :key="z" :value="z">{{ z }}%</option>
          </select>
          <button type="button" class="mini-btn" @click="stepZoom(1)" :disabled="zoomIndex >= ZOOM_PRESETS.length - 1" title="放大">+</button>
        </div>

        <div class="export-controls">
          <a
            v-if="pdfUrl"
            :href="pdfUrl"
            target="_blank"
            rel="noopener noreferrer"
            class="action-btn secondary"
          >
            原版 PDF ↗
          </a>
          <button
            type="button"
            class="action-btn primary"
            :disabled="!pdfUrl || exporting"
            @click="handleExportAnnotatedPdf"
          >
            {{ exporting ? '正在导出…' : `导出带批注 PDF${annotations.length ? ` (${annotations.length})` : ''}` }}
          </button>
        </div>
      </div>
    </div>

    <!-- 加载进度条 -->
    <div v-if="loadingPdf" class="load-banner">
      <div class="load-banner-text">
        <span>正在从对象存储流式加载原版 PDF…</span>
        <strong v-if="loadPercent > 0">{{ loadPercent }}%</strong>
      </div>
      <div class="load-track">
        <div class="load-fill" :style="{ width: `${Math.max(8, loadPercent)}%` }"></div>
      </div>
    </div>

    <!-- 未配置 S3 或加载异常提示 -->
    <div v-if="!pdfUrl" class="s3-notice">
      <h3>尚未配置 S3 对象存储公开直连域名</h3>
      <p>
        当前站点已启用纯 S3 直连模式（不回退 GitHub）。请在构建或部署环境变量中设置
        <code>S3_PUBLIC_BASE_URL</code>（如 Cloudflare R2 公开域名）并执行
        <code>python3 scripts/sync_s3.py --configure-cors</code>。
      </p>
    </div>

    <div v-else-if="pdfError" class="s3-notice error">
      <h3>原版 PDF 加载失败</h3>
      <p>{{ pdfError }}</p>
      <p class="hint">
        请检查 S3 存储桶是否已执行 <code>python3 scripts/sync_s3.py --configure-cors</code> 同步文件与跨域（CORS）规则。
      </p>
    </div>

    <!-- 主体：左侧流式 PDF 画布 + 右侧阅读/批注/目录面板 -->
    <div v-else class="viewer-layout">
      <div
        ref="pagesRootRef"
        class="pages-container"
        :class="[`tool-mode-${activeTool}`]"
        @mouseup="checkTextSelection"
        @keyup="checkTextSelection"
      >
        <div
          v-for="page in effectivePageCount"
          :key="page"
          :ref="(el) => setPageFrameRef(el as HTMLElement | null, page)"
          class="page-frame"
          :style="getPageFrameStyle(page)"
        >
          <div class="page-badge">第 {{ page }} / {{ effectivePageCount }} 页</div>

          <canvas
            :ref="(el) => setCanvasRef(el as HTMLCanvasElement | null, page)"
            class="pdf-canvas"
          />

          <div
            :ref="(el) => setTextLayerRef(el as HTMLDivElement | null, page)"
            class="textLayer pdf-text-layer"
            :class="{ disabled: activeTool !== 'select' }"
          />

          <!-- SVG 交互批注层（归一化 0..1000 坐标系，任意缩放保持精准对齐） -->
          <svg
            class="annotation-svg"
            :class="{ interactive: activeTool !== 'select' }"
            viewBox="0 0 1000 1000"
            preserveAspectRatio="none"
            @pointerdown="onPointerDown($event, page)"
            @pointermove="onPointerMove($event, page)"
            @pointerup="onPointerUp($event, page)"
            @pointercancel="cancelDrawing"
          >
            <template v-for="ann in getPageAnnotations(page)" :key="ann.id">
              <!-- 高亮色块 -->
              <template v-if="ann.type === 'highlight' && ann.rects">
                <rect
                  v-for="(r, rIdx) in ann.rects"
                  :key="`${ann.id}-${rIdx}`"
                  :x="r.x * 1000"
                  :y="r.y * 1000"
                  :width="r.w * 1000"
                  :height="r.h * 1000"
                  :fill="ann.color"
                  fill-opacity="0.30"
                  :stroke="selectedAnnotationId === ann.id ? ann.color : 'none'"
                  stroke-width="2"
                  class="ann-shape"
                  @click.stop="focusAnnotationInSidebar(ann.id)"
                />
              </template>

              <!-- 矩形边框 -->
              <template v-else-if="ann.type === 'rect' && ann.rects">
                <rect
                  v-for="(r, rIdx) in ann.rects"
                  :key="`${ann.id}-${rIdx}`"
                  :x="r.x * 1000"
                  :y="r.y * 1000"
                  :width="r.w * 1000"
                  :height="r.h * 1000"
                  :fill="ann.color"
                  fill-opacity="0.06"
                  :stroke="ann.color"
                  :stroke-width="selectedAnnotationId === ann.id ? 3.5 : 2.2"
                  class="ann-shape"
                  @click.stop="focusAnnotationInSidebar(ann.id)"
                />
              </template>

              <!-- 自由画笔轨迹 -->
              <polyline
                v-else-if="ann.type === 'ink' && ann.points && ann.points.length >= 2"
                :points="formatSvgPoints(ann.points)"
                fill="none"
                :stroke="ann.color"
                :stroke-width="selectedAnnotationId === ann.id ? 4 : 2.5"
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-opacity="0.9"
                class="ann-shape"
                @click.stop="focusAnnotationInSidebar(ann.id)"
              />
            </template>

            <!-- 正在绘制的实时预览 -->
            <rect
              v-if="draftRect && draftPage === page"
              :x="draftRect.x * 1000"
              :y="draftRect.y * 1000"
              :width="draftRect.w * 1000"
              :height="draftRect.h * 1000"
              :fill="activeColor"
              :fill-opacity="activeTool === 'highlight' ? 0.30 : 0.08"
              :stroke="activeTool === 'rect' ? activeColor : 'none'"
              stroke-width="2.2"
              stroke-dasharray="5 3"
            />
            <polyline
              v-if="draftInkPoints.length >= 2 && draftPage === page"
              :points="formatSvgPoints(draftInkPoints)"
              fill="none"
              :stroke="activeColor"
              stroke-width="2.5"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
          </svg>

          <!-- 页内便签图钉（HTML 层，保证文字圆标正圆不拉伸且支持悬浮卡片） -->
          <button
            v-for="noteAnn in getPagePinAnnotations(page)"
            :key="`pin-${noteAnn.id}`"
            type="button"
            class="note-pin"
            :class="{ selected: selectedAnnotationId === noteAnn.id }"
            :style="getPinStyle(noteAnn)"
            :title="noteAnn.comment || '点击编辑批注'"
            @click.stop="focusAnnotationInSidebar(noteAnn.id)"
          >
            {{ getAnnotationBadgeNumber(noteAnn.id) }}
          </button>

          <div v-if="!renderedPages.has(page)" class="page-placeholder">
            <span>第 {{ page }} 页加载中…</span>
          </div>
        </div>
      </div>

      <!-- 右侧吸顶多功能面板 -->
      <aside class="viewer-sidebar">
        <div class="viewer-toolbar">
          <div class="sidebar-tabs" role="tablist">
            <button
              type="button"
              :class="['sidebar-tab', { active: sidebarTab === 'nav' }]"
              @click="sidebarTab = 'nav'"
            >
              阅读
            </button>
            <button
              type="button"
              :class="['sidebar-tab', { active: sidebarTab === 'notes' }]"
              @click="sidebarTab = 'notes'"
            >
              批注 ({{ annotations.length }})
            </button>
            <button
              type="button"
              :class="['sidebar-tab', { active: sidebarTab === 'outline' }]"
              @click="sidebarTab = 'outline'"
            >
              目录
            </button>
          </div>

          <!-- Tab 1: 阅读进度与跳页 -->
          <div v-if="sidebarTab === 'nav'" class="tab-panel">
            <div class="toolbar-header">
              <div class="toolbar-heading">
                <span class="toolbar-label">当前位置</span>
                <span class="follow-indicator">已同步</span>
              </div>
              <strong>第 {{ currentPage }} / {{ effectivePageCount }} 页</strong>
            </div>

            <div class="progress-panel">
              <div class="progress-summary">
                <span>阅读进度</span>
                <strong>{{ progressPercent }}%</strong>
              </div>
              <div class="progress-bar" aria-hidden="true">
                <div class="progress-bar-fill" :style="{ width: `${progressPercent}%` }"></div>
              </div>
              <input
                class="progress-slider"
                type="range"
                min="1"
                :max="effectivePageCount"
                :value="currentPage"
                @input="handleSliderInput"
                aria-label="阅读进度滑块"
              />
            </div>

            <div class="toolbar-actions">
              <button
                type="button"
                class="nav-button"
                @click="scrollToPage(currentPage - 1)"
                :disabled="currentPage <= 1"
              >
                上一页
              </button>
              <button
                type="button"
                class="nav-button"
                @click="scrollToPage(currentPage + 1)"
                :disabled="currentPage >= effectivePageCount"
              >
                下一页
              </button>
            </div>

            <div class="page-jump">
              <label for="page-jump-input">跳转至页码</label>
              <div class="page-jump-controls">
                <input
                  id="page-jump-input"
                  type="number"
                  min="1"
                  :max="effectivePageCount"
                  v-model.number="jumpPage"
                  @keydown.enter="scrollToPage(jumpPage)"
                />
                <button type="button" @click="scrollToPage(jumpPage)">前往</button>
              </div>
            </div>

            <div class="annotation-quick-guide">
              <strong>本地持久化批注说明</strong>
              <p>
                所有高亮、框选、画笔与便签均实时保存在您的浏览器本地
                <code>IndexedDB</code>，刷新不丢失，并可随时导出带批注的 PDF 文件。
              </p>
            </div>

            <button type="button" class="top-button" @click="scrollToTop">
              回到顶部
            </button>
          </div>

          <!-- Tab 2: 批注管理（IndexedDB 本地持久化 + 导入导出） -->
          <div v-else-if="sidebarTab === 'notes'" class="tab-panel notes-panel">
            <div class="notes-actions-row">
              <button
                type="button"
                class="mini-outline-btn"
                :disabled="annotations.length === 0"
                @click="exportJson(exportFilenameBase)"
              >
                备份 JSON
              </button>
              <label class="mini-outline-btn file-label">
                导入 JSON
                <input type="file" accept="application/json" hidden @change="handleImportJson" />
              </label>
              <button
                type="button"
                class="mini-outline-btn danger"
                :disabled="annotations.length === 0"
                @click="confirmClearAnnotations"
              >
                清空
              </button>
            </div>

            <div v-if="sortedAnnotations.length === 0" class="empty-side-msg">
              暂无批注。在上方切换 <strong>区域高亮 / 矩形框注 / 画笔 / 文字便签</strong>，或在选词模式下划选正文即可添加批注。
            </div>

            <div v-else class="notes-list">
              <div
                v-for="(ann, idx) in sortedAnnotations"
                :key="ann.id"
                :class="['note-card', { active: selectedAnnotationId === ann.id }]"
                @click="jumpToAnnotation(ann)"
              >
                <div class="note-card-head">
                  <span class="note-badge" :style="{ backgroundColor: ann.color }">
                    #{{ idx + 1 }} · P{{ ann.page }} · {{ toolLabelMap[ann.type] }}
                  </span>
                  <button
                    type="button"
                    class="note-del-btn"
                    title="删除此批注"
                    @click.stop="removeAnnotation(ann.id)"
                  >
                    删除
                  </button>
                </div>

                <blockquote v-if="ann.quote" class="note-quote">{{ ann.quote }}</blockquote>

                <textarea
                  :ref="(el) => setNoteInputRef(el as HTMLTextAreaElement | null, ann.id)"
                  class="note-textarea"
                  rows="2"
                  placeholder="添加批注说明（自动保存，导出 PDF 时一并嵌入）…"
                  :value="ann.comment"
                  @click.stop
                  @input="onCommentInput(ann.id, $event)"
                />
              </div>
            </div>
          </div>

          <!-- Tab 3: PDF 书签目录 -->
          <div v-else class="tab-panel outline-panel">
            <div v-if="outlineItems.length === 0" class="empty-side-msg">
              该标准原版 PDF 未内置书签目录，可使用“阅读”面板按页码快速跳转。
            </div>
            <ul v-else class="outline-list">
              <li v-for="(item, idx) in outlineItems" :key="idx">
                <button
                  type="button"
                  class="outline-item-btn"
                  :style="{ paddingLeft: `${10 + item.level * 12}px` }"
                  @click="scrollToPage(item.page)"
                >
                  <span class="outline-title">{{ item.title }}</span>
                  <span class="outline-page">P{{ item.page }}</span>
                </button>
              </li>
            </ul>
          </div>
        </div>
      </aside>
    </div>
  </div>
</template>

<script setup lang="ts">
import {
  computed,
  nextTick,
  onBeforeUnmount,
  onMounted,
  ref,
  shallowRef,
  toRef,
  watch,
} from 'vue'
import * as pdfjsLib from 'pdfjs-dist'
import type { PDFDocumentProxy, RenderTask } from 'pdfjs-dist'
import pdfWorkerUrl from 'pdfjs-dist/build/pdf.worker.min.mjs?url'
import {
  ANNOTATION_COLORS,
  type AnnotationTool,
  type DocEntry,
  type NormalizedRect,
  type PdfAnnotation,
} from '../types'
import { useAnnotations } from '../composables/useAnnotations'
import { exportAnnotatedPdf } from '../utils/exportAnnotatedPdf'

pdfjsLib.GlobalWorkerOptions.workerSrc = pdfWorkerUrl

const props = defineProps<{
  doc: DocEntry
  pdfUrl: string
  pageCount: number
}>()

const TOOLS: Array<{ id: AnnotationTool; label: string; tip: string }> = [
  { id: 'select', label: '阅读/选词', tip: '选择复制正文，或划选文字一键荧光高亮' },
  { id: 'highlight', label: '区域高亮', tip: '拖拽框选荧光高亮（支持扫描版与公式表格）' },
  { id: 'rect', label: '矩形框注', tip: '拖拽绘制重点矩形边框并附加批注' },
  { id: 'ink', label: '自由画笔', tip: '手绘圈点划线批注' },
  { id: 'note', label: '文字便签', tip: '点击页面任意位置插入编号批注便签' },
]

const toolLabelMap: Record<PdfAnnotation['type'], string> = {
  highlight: '高亮',
  rect: '框注',
  ink: '画笔',
  note: '便签',
}

const ZOOM_PRESETS = [75, 100, 125, 150, 175, 200]
const BASE_RENDER_WIDTH = 860
const VIEWPORT_ANCHOR_OFFSET = 128

const docId = computed(() => props.doc.id)
const {
  annotations,
  sortedAnnotations,
  annotationsByPage,
  addAnnotation,
  updateComment,
  removeAnnotation,
  clearAllAnnotations,
  exportJson,
  importJsonFile,
} = useAnnotations(toRef(docId))

const activeTool = ref<AnnotationTool>('select')
const activeColor = ref<string>(ANNOTATION_COLORS[0].value)
const zoomPercent = ref<number>(100)
const sidebarTab = ref<'nav' | 'notes' | 'outline'>('nav')
const selectedAnnotationId = ref<string | null>(null)
const hasSelectionInReader = ref(false)
const exporting = ref(false)

const loadingPdf = ref(false)
const loadPercent = ref(0)
const pdfError = ref<string | null>(null)
const loadedPageCount = ref(0)
const defaultAspectRatio = ref(210 / 297)
const pageAspectRatios = shallowRef<Record<number, number>>({})

interface FlatOutlineItem {
  title: string
  page: number
  level: number
}
const outlineItems = ref<FlatOutlineItem[]>([])

const pagesRootRef = ref<HTMLElement | null>(null)
const currentPage = ref(1)
const jumpPage = ref(1)

const effectivePageCount = computed(() =>
  loadedPageCount.value > 0 ? loadedPageCount.value : Math.max(1, props.pageCount || 1)
)
const zoomIndex = computed(() => ZOOM_PRESETS.indexOf(zoomPercent.value))
const displayPageWidth = computed(() => Math.round((BASE_RENDER_WIDTH * zoomPercent.value) / 100))
const progressPercent = computed(() =>
  effectivePageCount.value > 0
    ? Math.round((currentPage.value / effectivePageCount.value) * 100)
    : 0
)
const exportFilenameBase = computed(() => {
  const code = props.doc.standardCode ? `${props.doc.standardCode.replace(/\//g, '')} ` : ''
  return `${code}${props.doc.title}`.trim()
})

const annotationIndexMap = computed(() => {
  const m = new Map<string, number>()
  sortedAnnotations.value.forEach((a, idx) => m.set(a.id, idx + 1))
  return m
})

function getAnnotationBadgeNumber(id: string): number {
  return annotationIndexMap.value.get(id) ?? 1
}

function getPageAnnotations(page: number): PdfAnnotation[] {
  return annotationsByPage.value.get(page) ?? []
}

function getPagePinAnnotations(page: number): PdfAnnotation[] {
  return getPageAnnotations(page).filter(
    (ann) => ann.type === 'note' || Boolean(ann.comment.trim())
  )
}

function getPinStyle(ann: PdfAnnotation): Record<string, string> {
  let x = 0.94
  let y = 0.04
  if (ann.type === 'note' && ann.point) {
    x = ann.point[0]
    y = ann.point[1]
  } else if (ann.rects && ann.rects[0]) {
    x = Math.min(0.97, ann.rects[0].x + ann.rects[0].w)
    y = Math.max(0.02, ann.rects[0].y)
  } else if (ann.points && ann.points[0]) {
    x = ann.points[0][0]
    y = ann.points[0][1]
  }
  return {
    left: `${(x * 100).toFixed(2)}%`,
    top: `${(y * 100).toFixed(2)}%`,
    backgroundColor: ann.color,
  }
}

function getPageFrameStyle(page: number): Record<string, string> {
  const ratio = pageAspectRatios.value[page] || defaultAspectRatio.value
  const heightPx = Math.round(displayPageWidth.value / ratio)
  return {
    width: `${displayPageWidth.value}px`,
    minHeight: `${heightPx}px`,
  }
}

// DOM 引用与虚拟化渲染管理
const pageFrameRefs = new Map<number, HTMLElement>()
const canvasRefs = new Map<number, HTMLCanvasElement>()
const textLayerRefs = new Map<number, HTMLDivElement>()
const noteInputRefs = new Map<string, HTMLTextAreaElement>()
const visiblePageSet = new Set<number>()
const renderedPages = shallowRef(new Set<number>())
const activeRenderTasks = new Map<number, RenderTask>()
const activeTextLayers = new Map<number, pdfjsLib.TextLayer>()
const renderedAtWidth = new Map<number, number>()

let pdfDoc: PDFDocumentProxy | null = null
let loadingTask: pdfjsLib.PDFDocumentLoadingTask | null = null
let ioObserver: IntersectionObserver | null = null
let scrollRaf: number | null = null

function setPageFrameRef(el: HTMLElement | null, page: number) {
  if (el) {
    pageFrameRefs.set(page, el)
    el.dataset.page = String(page)
  } else {
    pageFrameRefs.delete(page)
  }
}

function setCanvasRef(el: HTMLCanvasElement | null, page: number) {
  if (el) canvasRefs.set(page, el)
  else canvasRefs.delete(page)
}

function setTextLayerRef(el: HTMLDivElement | null, page: number) {
  if (el) textLayerRefs.set(page, el)
  else textLayerRefs.delete(page)
}

function setNoteInputRef(el: HTMLTextAreaElement | null, id: string) {
  if (el) noteInputRefs.set(id, el)
  else noteInputRefs.delete(id)
}

function selectTool(tool: AnnotationTool) {
  activeTool.value = tool
  if (tool !== 'select') {
    window.getSelection()?.removeAllRanges()
    hasSelectionInReader.value = false
  }
}

function stepZoom(delta: number) {
  const nextIdx = Math.max(0, Math.min(ZOOM_PRESETS.length - 1, zoomIndex.value + delta))
  zoomPercent.value = ZOOM_PRESETS[nextIdx]
}

async function renderSinglePage(pageNumber: number) {
  if (!pdfDoc) return
  const targetWidth = displayPageWidth.value
  if (renderedAtWidth.get(pageNumber) === targetWidth && renderedPages.value.has(pageNumber)) {
    return
  }

  const prevTask = activeRenderTasks.get(pageNumber)
  if (prevTask) {
    prevTask.cancel()
    activeRenderTasks.delete(pageNumber)
  }
  const prevText = activeTextLayers.get(pageNumber)
  if (prevText) {
    prevText.cancel()
    activeTextLayers.delete(pageNumber)
  }

  const canvas = canvasRefs.get(pageNumber)
  const textContainer = textLayerRefs.get(pageNumber)
  if (!canvas) return

  try {
    const page = await pdfDoc.getPage(pageNumber)
    const unscaledVp = page.getViewport({ scale: 1 })
    const ratio = unscaledVp.width / unscaledVp.height
    if (pageAspectRatios.value[pageNumber] !== ratio) {
      pageAspectRatios.value = { ...pageAspectRatios.value, [pageNumber]: ratio }
    }

    const cssScale = targetWidth / unscaledVp.width
    const cssViewport = page.getViewport({ scale: cssScale })
    const dpr = Math.min(window.devicePixelRatio || 1, 2.2)

    canvas.width = Math.floor(cssViewport.width * dpr)
    canvas.height = Math.floor(cssViewport.height * dpr)
    canvas.style.width = `${Math.floor(cssViewport.width)}px`
    canvas.style.height = `${Math.floor(cssViewport.height)}px`

    const transform = dpr !== 1 ? [dpr, 0, 0, dpr, 0, 0] : undefined
    const renderTask = page.render({
      canvas,
      viewport: cssViewport,
      transform,
    })
    activeRenderTasks.set(pageNumber, renderTask)
    await renderTask.promise
    activeRenderTasks.delete(pageNumber)

    if (textContainer) {
      textContainer.innerHTML = ''
      textContainer.style.setProperty('--scale-factor', String(cssViewport.scale))
      const textContent = await page.getTextContent()
      const textLayer = new pdfjsLib.TextLayer({
        textContentSource: textContent,
        container: textContainer,
        viewport: cssViewport,
      })
      activeTextLayers.set(pageNumber, textLayer)
      await textLayer.render()
      activeTextLayers.delete(pageNumber)
    }

    renderedAtWidth.set(pageNumber, targetWidth)
    const nextSet = new Set(renderedPages.value)
    nextSet.add(pageNumber)
    renderedPages.value = nextSet
  } catch (err: any) {
    if (err?.name === 'RenderingCancelledException') return
    console.warn(`渲染第 ${pageNumber} 页异常:`, err)
  }
}

function scheduleVisiblePageRenders(centerPage?: number) {
  if (!pdfDoc) return
  const pagesToRender = new Set<number>(visiblePageSet)
  const anchor = centerPage ?? currentPage.value
  for (let p = Math.max(1, anchor - 2); p <= Math.min(effectivePageCount.value, anchor + 2); p += 1) {
    pagesToRender.add(p)
  }
  for (const p of pagesToRender) {
    void renderSinglePage(p)
  }
}

async function resolveOutlineItems(docProxy: PDFDocumentProxy): Promise<FlatOutlineItem[]> {
  try {
    const rawOutline = await docProxy.getOutline()
    if (!rawOutline || rawOutline.length === 0) return []
    const flat: FlatOutlineItem[] = []

    const walk = async (items: any[], level: number) => {
      for (const item of items) {
        let pageNum = 1
        try {
          let dest = item.dest
          if (typeof dest === 'string') {
            dest = await docProxy.getDestination(dest)
          }
          if (Array.isArray(dest) && dest[0]) {
            const idx = await docProxy.getPageIndex(dest[0])
            pageNum = idx + 1
          }
        } catch {
          // 忽略损坏的目录目标
        }
        if (item.title) {
          flat.push({ title: String(item.title).trim(), page: pageNum, level })
        }
        if (Array.isArray(item.items) && item.items.length > 0 && level < 3) {
          await walk(item.items, level + 1)
        }
      }
    }

    await walk(rawOutline, 0)
    return flat
  } catch {
    return []
  }
}

function setupIntersectionObserver() {
  ioObserver?.disconnect()
  ioObserver = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        const p = Number((entry.target as HTMLElement).dataset.page)
        if (!p) continue
        if (entry.isIntersecting) {
          visiblePageSet.add(p)
          void renderSinglePage(p)
        } else {
          visiblePageSet.delete(p)
        }
      }
    },
    { rootMargin: '1000px 0px' }
  )
  for (const [, el] of pageFrameRefs) {
    ioObserver.observe(el)
  }
}

async function cleanupPdfInstance() {
  ioObserver?.disconnect()
  for (const [, task] of activeRenderTasks) task.cancel()
  activeRenderTasks.clear()
  for (const [, tl] of activeTextLayers) tl.cancel()
  activeTextLayers.clear()
  renderedAtWidth.clear()
  renderedPages.value = new Set()
  visiblePageSet.clear()

  if (loadingTask) {
    await loadingTask.destroy().catch(() => {})
    loadingTask = null
  }
  if (pdfDoc) {
    await pdfDoc.cleanup().catch(() => {})
    pdfDoc = null
  }
}

async function loadPdfDocument() {
  await cleanupPdfInstance()
  pdfError.value = null
  outlineItems.value = []

  if (!props.pdfUrl) {
    return
  }

  loadingPdf.value = true
  loadPercent.value = 0

  try {
    const task = pdfjsLib.getDocument({
      url: props.pdfUrl,
      cMapUrl: '/pdfjs/cmaps/',
      cMapPacked: true,
      standardFontDataUrl: '/pdfjs/standard_fonts/',
      wasmUrl: '/pdfjs/wasm/',
      rangeChunkSize: 65536 * 4,
    })
    loadingTask = task
    task.onProgress = (prog: pdfjsLib.OnProgressParameters) => {
      if (prog.total > 0) {
        loadPercent.value = Math.min(99, Math.round((prog.loaded / prog.total) * 100))
      }
    }

    const loaded = await task.promise
    pdfDoc = loaded
    loadedPageCount.value = loaded.numPages

    const firstPage = await loaded.getPage(1)
    const vp1 = firstPage.getViewport({ scale: 1 })
    defaultAspectRatio.value = vp1.width / vp1.height

    loadingPdf.value = false
    loadPercent.value = 100

    await nextTick()
    setupIntersectionObserver()
    scheduleVisiblePageRenders(1)

    outlineItems.value = await resolveOutlineItems(loaded)
  } catch (err: any) {
    loadingPdf.value = false
    if (err?.name === 'AbortException') return
    pdfError.value = err?.message || '无法读取远端 PDF 流'
  }
}

watch(
  () => props.pdfUrl,
  () => {
    void loadPdfDocument()
  }
)

watch(zoomPercent, async () => {
  renderedAtWidth.clear()
  await nextTick()
  scheduleVisiblePageRenders(currentPage.value)
})

// 文本划选转荧光高亮
function checkTextSelection() {
  if (activeTool.value !== 'select') {
    hasSelectionInReader.value = false
    return
  }
  const sel = window.getSelection()
  if (!sel || sel.isCollapsed || !sel.toString().trim() || !pagesRootRef.value) {
    hasSelectionInReader.value = false
    return
  }
  const anchorNode = sel.anchorNode
  hasSelectionInReader.value = Boolean(anchorNode && pagesRootRef.value.contains(anchorNode))
}

async function highlightCurrentTextSelection() {
  const sel = window.getSelection()
  if (!sel || sel.rangeCount === 0 || sel.isCollapsed) return
  const quote = sel.toString().replace(/\s+/g, ' ').trim()
  if (!quote) return

  const range = sel.getRangeAt(0)
  let node: Node | null = range.commonAncestorContainer
  let pageEl: HTMLElement | null = null
  while (node) {
    if (node instanceof HTMLElement && node.dataset.page) {
      pageEl = node
      break
    }
    node = node.parentNode
  }
  if (!pageEl) return

  const pageNum = Number(pageEl.dataset.page)
  const pageBox = pageEl.getBoundingClientRect()
  if (!pageNum || pageBox.width <= 0 || pageBox.height <= 0) return

  const rects: NormalizedRect[] = []
  for (const clientRect of Array.from(range.getClientRects())) {
    if (clientRect.width < 2 || clientRect.height < 2) continue
    const x = Math.max(0, Math.min(1, (clientRect.left - pageBox.left) / pageBox.width))
    const y = Math.max(0, Math.min(1, (clientRect.top - pageBox.top) / pageBox.height))
    const w = Math.max(0.005, Math.min(1 - x, clientRect.width / pageBox.width))
    const h = Math.max(0.005, Math.min(1 - y, clientRect.height / pageBox.height))
    rects.push({ x, y, w, h })
  }

  sel.removeAllRanges()
  hasSelectionInReader.value = false
  if (rects.length === 0) return

  const created = await addAnnotation({
    page: pageNum,
    type: 'highlight',
    color: activeColor.value,
    rects,
    quote: quote.slice(0, 240),
    comment: '',
  })
  focusAnnotationInSidebar(created.id, false)
}

// SVG 指针绘图批注（区域高亮 / 矩形框注 / 自由画笔 / 文字便签）
const draftPage = ref<number | null>(null)
const draftStart = ref<[number, number] | null>(null)
const draftRect = ref<NormalizedRect | null>(null)
const draftInkPoints = ref<Array<[number, number]>>([])

function getNormalizedPoint(event: PointerEvent): [number, number] {
  const svg = event.currentTarget as SVGSVGElement
  const box = svg.getBoundingClientRect()
  const x = Math.max(0, Math.min(1, (event.clientX - box.left) / Math.max(1, box.width)))
  const y = Math.max(0, Math.min(1, (event.clientY - box.top) / Math.max(1, box.height)))
  return [x, y]
}

function formatSvgPoints(points: Array<[number, number]>): string {
  return points.map(([x, y]) => `${(x * 1000).toFixed(1)},${(y * 1000).toFixed(1)}`).join(' ')
}

async function onPointerDown(event: PointerEvent, page: number) {
  if (activeTool.value === 'select' || event.button !== 0) return
  const pt = getNormalizedPoint(event)

  if (activeTool.value === 'note') {
    const created = await addAnnotation({
      page,
      type: 'note',
      color: activeColor.value,
      point: pt,
      comment: '',
    })
    focusAnnotationInSidebar(created.id, true)
    return
  }

  ;(event.currentTarget as Element).setPointerCapture(event.pointerId)
  draftPage.value = page
  draftStart.value = pt
  if (activeTool.value === 'ink') {
    draftInkPoints.value = [pt]
  } else {
    draftRect.value = { x: pt[0], y: pt[1], w: 0, h: 0 }
  }
}

function onPointerMove(event: PointerEvent, page: number) {
  if (draftPage.value !== page || !draftStart.value) return
  const [cx, cy] = getNormalizedPoint(event)

  if (activeTool.value === 'ink') {
    const last = draftInkPoints.value[draftInkPoints.value.length - 1]
    if (!last || Math.hypot(cx - last[0], cy - last[1]) >= 0.003) {
      draftInkPoints.value = [...draftInkPoints.value, [cx, cy]]
    }
    return
  }

  const [sx, sy] = draftStart.value
  draftRect.value = {
    x: Math.min(sx, cx),
    y: Math.min(sy, cy),
    w: Math.abs(cx - sx),
    h: Math.abs(cy - sy),
  }
}

async function onPointerUp(event: PointerEvent, page: number) {
  if (draftPage.value !== page) return
  try {
    ;(event.currentTarget as Element).releasePointerCapture(event.pointerId)
  } catch {
    // ignore
  }

  if (activeTool.value === 'ink') {
    const pts = draftInkPoints.value
    cancelDrawing()
    if (pts.length >= 2) {
      const created = await addAnnotation({
        page,
        type: 'ink',
        color: activeColor.value,
        points: pts,
        comment: '',
      })
      selectedAnnotationId.value = created.id
    }
    return
  }

  const rect = draftRect.value
  const toolType = activeTool.value === 'rect' ? 'rect' : 'highlight'
  cancelDrawing()
  if (rect && rect.w >= 0.01 && rect.h >= 0.008) {
    const created = await addAnnotation({
      page,
      type: toolType,
      color: activeColor.value,
      rects: [rect],
      comment: '',
    })
    focusAnnotationInSidebar(created.id, toolType === 'rect')
  }
}

function cancelDrawing() {
  draftPage.value = null
  draftStart.value = null
  draftRect.value = null
  draftInkPoints.value = []
}

function focusAnnotationInSidebar(id: string, focusInput = true) {
  selectedAnnotationId.value = id
  sidebarTab.value = 'notes'
  if (focusInput) {
    nextTick(() => {
      noteInputRefs.get(id)?.focus()
    })
  }
}

function jumpToAnnotation(ann: PdfAnnotation) {
  selectedAnnotationId.value = ann.id
  scrollToPage(ann.page)
}

function onCommentInput(id: string, event: Event) {
  const val = (event.target as HTMLTextAreaElement).value
  void updateComment(id, val)
}

async function handleImportJson(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return
  try {
    const count = await importJsonFile(file)
    window.alert(`已成功导入 ${count} 条批注！`)
  } catch (err: any) {
    window.alert(`导入批注失败: ${err?.message || 'JSON 格式错误'}`)
  }
}

function confirmClearAnnotations() {
  if (window.confirm('确定清空当前标准文档的所有本地批注吗？')) {
    void clearAllAnnotations()
    selectedAnnotationId.value = null
  }
}

async function handleExportAnnotatedPdf() {
  if (!props.pdfUrl || exporting.value) return
  exporting.value = true
  try {
    await exportAnnotatedPdf({
      pdfjsDoc: pdfDoc,
      pdfUrl: props.pdfUrl,
      annotations: sortedAnnotations.value,
      filenameBase: exportFilenameBase.value,
    })
  } catch (err: any) {
    window.alert(`导出 PDF 失败: ${err?.message || '请检查 S3 CORS 配置'}`)
  } finally {
    exporting.value = false
  }
}

// 滚动定位与页码同步
function clampPage(page: number) {
  return Math.max(1, Math.min(page || 1, effectivePageCount.value))
}

function syncCurrentPageFromViewport() {
  let bestPage = 1
  let bestDist = Number.POSITIVE_INFINITY
  for (const [page, el] of pageFrameRefs) {
    const dist = Math.abs(el.getBoundingClientRect().top - VIEWPORT_ANCHOR_OFFSET)
    if (dist < bestDist) {
      bestDist = dist
      bestPage = page
    }
  }
  currentPage.value = bestPage
  jumpPage.value = bestPage
}

function onWindowScroll() {
  if (scrollRaf !== null) return
  scrollRaf = window.requestAnimationFrame(() => {
    scrollRaf = null
    syncCurrentPageFromViewport()
  })
}

function scrollToPage(target: number) {
  const p = clampPage(target)
  currentPage.value = p
  jumpPage.value = p
  scheduleVisiblePageRenders(p)
  nextTick(() => {
    const el = pageFrameRefs.get(p)
    if (!el) return
    const top = window.scrollY + el.getBoundingClientRect().top - VIEWPORT_ANCHOR_OFFSET
    window.scrollTo({ top: Math.max(0, top), behavior: 'smooth' })
  })
}

function handleSliderInput(event: Event) {
  scrollToPage(Number((event.target as HTMLInputElement).value))
}

function scrollToTop() {
  scrollToPage(1)
}

onMounted(() => {
  window.addEventListener('scroll', onWindowScroll, { passive: true })
  void loadPdfDocument()
})

onBeforeUnmount(() => {
  if (scrollRaf !== null) window.cancelAnimationFrame(scrollRaf)
  window.removeEventListener('scroll', onWindowScroll)
  void cleanupPdfInstance()
})
</script>

<style scoped>
.pdf-annotator {
  width: 100%;
}

.annotator-bar {
  position: sticky;
  top: 58px;
  z-index: 25;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 16px;
  padding: 10px 14px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: rgba(255, 255, 255, 0.94);
  backdrop-filter: blur(12px);
  box-shadow: var(--shadow-sm);
}

.tool-group,
.bar-right,
.color-picker,
.zoom-controls,
.export-controls {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}

.tool-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 11px;
  border: 1px solid var(--border);
  border-radius: 7px;
  background: var(--surface-soft);
  color: var(--text-muted);
  font-size: 12.5px;
  font-weight: 650;
  cursor: pointer;
  transition: all 0.15s ease;
}

.tool-btn:hover {
  border-color: var(--accent);
  color: var(--text);
}

.tool-btn.active {
  background: var(--accent);
  border-color: var(--accent);
  color: #ffffff;
}

.tool-dot {
  width: 8px;
  height: 8px;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.7);
}

.selection-highlight-btn {
  padding: 6px 11px;
  border: 1px solid #d97706;
  border-radius: 7px;
  background: #fef3c7;
  color: #92400e;
  font-size: 12.5px;
  font-weight: 750;
  cursor: pointer;
}

.color-swatch {
  width: 20px;
  height: 20px;
  border-radius: 999px;
  border: 2px solid transparent;
  cursor: pointer;
  transition: transform 0.15s ease, box-shadow 0.15s ease;
}

.color-swatch.active {
  transform: scale(1.16);
  box-shadow: 0 0 0 2px #ffffff, 0 0 0 4px var(--text);
}

.mini-btn {
  width: 28px;
  height: 30px;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: var(--surface);
  color: var(--text);
  font-size: 15px;
  font-weight: 700;
  cursor: pointer;
}

.mini-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.zoom-select {
  height: 30px;
  padding: 0 8px;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: var(--surface);
  color: var(--text);
  font-size: 12.5px;
  font-weight: 650;
}

.action-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 32px;
  padding: 0 12px;
  border-radius: 7px;
  font-size: 12.5px;
  font-weight: 700;
  text-decoration: none;
  cursor: pointer;
  border: 1px solid transparent;
  transition: all 0.15s ease;
}

.action-btn.primary {
  background: var(--accent);
  color: #ffffff;
}

.action-btn.primary:hover:not(:disabled) {
  background: var(--accent-strong);
}

.action-btn.primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.action-btn.secondary {
  background: var(--surface-soft);
  border-color: var(--border);
  color: var(--text);
}

.action-btn.secondary:hover {
  border-color: var(--accent);
  color: var(--accent-strong);
}

.load-banner {
  margin-bottom: 14px;
  padding: 10px 14px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--surface);
}

.load-banner-text {
  display: flex;
  justify-content: space-between;
  font-size: 12.5px;
  color: var(--text-muted);
  margin-bottom: 6px;
}

.load-track {
  height: 6px;
  border-radius: 999px;
  background: #e2e8f0;
  overflow: hidden;
}

.load-fill {
  height: 100%;
  background: var(--accent);
  transition: width 0.2s ease;
}

.s3-notice {
  padding: 28px 24px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--surface);
  color: var(--text);
}

.s3-notice.error {
  border-color: rgba(220, 38, 38, 0.3);
  background: #fef2f2;
}

.s3-notice h3 {
  margin: 0 0 8px;
  font-size: 17px;
}

.s3-notice p {
  margin: 6px 0 0;
  font-size: 14px;
  line-height: 1.65;
  color: var(--text-muted);
}

.viewer-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 296px;
  gap: 20px;
  align-items: start;
}

.pages-container {
  display: flex;
  flex-direction: column;
  gap: 18px;
  align-items: center;
  overflow-x: auto;
  padding-bottom: 24px;
}

.page-frame {
  position: relative;
  max-width: 100%;
  background: #ffffff;
  border: 1px solid var(--border);
  border-radius: 4px;
  box-shadow: 0 10px 28px rgba(16, 24, 40, 0.08);
  overflow: hidden;
}

.page-badge {
  position: absolute;
  right: 10px;
  bottom: 8px;
  z-index: 6;
  padding: 2px 8px;
  border-radius: 999px;
  background: rgba(15, 23, 42, 0.58);
  color: #ffffff;
  font-size: 11px;
  pointer-events: none;
}

.pdf-canvas {
  display: block;
  max-width: 100%;
  height: auto;
}

/* PDF.js 透明可选文本层核心样式（无需引入 168KB 完整 pdf_viewer.css） */
.pdf-text-layer {
  position: absolute;
  inset: 0;
  overflow: hidden;
  line-height: 1;
  text-size-adjust: none;
  forced-color-adjust: none;
  transform-origin: 0 0;
  z-index: 2;
}

.pdf-text-layer.disabled {
  pointer-events: none;
  user-select: none;
}

.pdf-text-layer :deep(span),
.pdf-text-layer :deep(br) {
  color: transparent;
  position: absolute;
  white-space: pre;
  cursor: text;
  transform-origin: 0% 0%;
}

.pdf-text-layer :deep(::selection) {
  background: rgba(15, 118, 110, 0.26);
}

.annotation-svg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  z-index: 3;
  pointer-events: none;
}

.annotation-svg.interactive {
  pointer-events: auto;
  cursor: crosshair;
}

.ann-shape {
  pointer-events: auto;
  cursor: pointer;
}

.note-pin {
  position: absolute;
  z-index: 5;
  transform: translate(-50%, -50%);
  width: 22px;
  height: 22px;
  border-radius: 999px;
  border: 2px solid #ffffff;
  color: #ffffff;
  font-size: 11px;
  font-weight: 800;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.25);
  cursor: pointer;
}

.note-pin.selected {
  transform: translate(-50%, -50%) scale(1.18);
  box-shadow: 0 0 0 2px var(--text), 0 4px 10px rgba(0, 0, 0, 0.3);
}

.page-placeholder {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-subtle);
  font-size: 14px;
  background: var(--surface-soft);
  z-index: 1;
}

.viewer-sidebar {
  position: sticky;
  top: 122px;
  min-width: 0;
  align-self: start;
  z-index: 10;
}

.viewer-toolbar {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 14px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--surface);
  box-shadow: var(--shadow-sm);
  max-height: calc(100vh - 140px);
  overflow-y: auto;
}

.sidebar-tabs {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 4px;
  padding: 3px;
  border-radius: 8px;
  background: var(--surface-soft);
  border: 1px solid var(--border);
}

.sidebar-tab {
  padding: 6px 4px;
  border: none;
  border-radius: 6px;
  background: transparent;
  color: var(--text-muted);
  font-size: 12.5px;
  font-weight: 700;
  cursor: pointer;
}

.sidebar-tab.active {
  background: var(--surface);
  color: var(--accent-strong);
  box-shadow: var(--shadow-sm);
}

.tab-panel {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.toolbar-header {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.toolbar-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.toolbar-label {
  font-size: 12px;
  font-weight: 700;
  color: var(--text-subtle);
}

.follow-indicator {
  padding: 3px 8px;
  border-radius: 999px;
  background: var(--accent-soft);
  color: var(--accent-strong);
  font-size: 11px;
  font-weight: 750;
}

.progress-panel {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 10px 12px;
  border: 1px solid var(--border);
  border-radius: 7px;
  background: var(--surface-soft);
}

.progress-summary {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
}

.progress-bar {
  height: 7px;
  border-radius: 999px;
  background: #e2e8f0;
  overflow: hidden;
}

.progress-bar-fill {
  height: 100%;
  background: var(--accent);
}

.progress-slider {
  width: 100%;
  accent-color: var(--accent);
}

.toolbar-actions {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}

.nav-button,
.page-jump button,
.top-button {
  padding: 8px 10px;
  background: var(--accent);
  color: #ffffff;
  border: none;
  border-radius: 7px;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
}

.nav-button:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.page-jump {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 13px;
  color: var(--text-muted);
}

.page-jump-controls {
  display: flex;
  gap: 8px;
}

.page-jump input {
  min-width: 0;
  flex: 1;
  height: 34px;
  padding: 0 8px;
  border: 1px solid var(--border);
  border-radius: 7px;
  text-align: center;
}

.annotation-quick-guide {
  padding: 10px 12px;
  border-radius: 7px;
  border: 1px dashed var(--border-strong);
  background: var(--surface-soft);
  font-size: 12px;
  line-height: 1.55;
  color: var(--text-muted);
}

.annotation-quick-guide strong {
  display: block;
  margin-bottom: 4px;
  color: var(--text);
}

.annotation-quick-guide p {
  margin: 0;
}

.notes-actions-row {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.mini-outline-btn {
  flex: 1;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 28px;
  padding: 0 8px;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: var(--surface-soft);
  color: var(--text-muted);
  font-size: 12px;
  font-weight: 650;
  cursor: pointer;
}

.mini-outline-btn.danger {
  color: #dc2626;
}

.mini-outline-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.empty-side-msg {
  padding: 18px 10px;
  text-align: center;
  font-size: 12.5px;
  line-height: 1.6;
  color: var(--text-subtle);
}

.notes-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.note-card {
  padding: 10px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--surface-soft);
  cursor: pointer;
  transition: border-color 0.15s ease;
}

.note-card.active {
  border-color: var(--accent);
  background: #f0fdfa;
}

.note-card-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  margin-bottom: 6px;
}

.note-badge {
  padding: 2px 7px;
  border-radius: 999px;
  color: #ffffff;
  font-size: 11px;
  font-weight: 750;
}

.note-del-btn {
  border: none;
  background: transparent;
  color: var(--text-subtle);
  font-size: 11.5px;
  cursor: pointer;
}

.note-del-btn:hover {
  color: #dc2626;
}

.note-quote {
  margin: 0 0 6px;
  padding: 4px 8px;
  border-left: 3px solid var(--border-strong);
  font-size: 11.5px;
  line-height: 1.45;
  color: var(--text-muted);
  background: rgba(255, 255, 255, 0.65);
}

.note-textarea {
  width: 100%;
  box-sizing: border-box;
  padding: 6px 8px;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: #ffffff;
  color: var(--text);
  font-size: 12px;
  line-height: 1.45;
  resize: vertical;
}

.outline-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.outline-item-btn {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 7px 10px;
  border: none;
  border-radius: 6px;
  background: transparent;
  color: var(--text);
  font-size: 12.5px;
  text-align: left;
  cursor: pointer;
}

.outline-item-btn:hover {
  background: var(--accent-soft);
  color: var(--accent-strong);
}

.outline-title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.outline-page {
  flex-shrink: 0;
  font-size: 11px;
  color: var(--text-subtle);
}

@media (max-width: 1080px) {
  .viewer-layout {
    grid-template-columns: 1fr;
  }

  .viewer-sidebar {
    position: static;
    order: -1;
  }

  .viewer-toolbar {
    max-height: none;
  }
}
</style>

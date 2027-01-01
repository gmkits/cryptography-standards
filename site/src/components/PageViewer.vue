<template>
  <div class="pdf-workbench" :style="{ '--bar-height': barHeight + 'px' }">
    <!-- 扫描件实时卷积锐化与去底灰 SVG 滤镜（仅作用于 PDF Canvas，不影响批注色彩） -->
    <svg class="pdf-filter-defs" width="0" height="0" aria-hidden="true">
      <defs>
        <filter id="pdf-scan-crisp" color-interpolation-filters="sRGB">
          <feConvolveMatrix
            order="3"
            kernelMatrix="0 -0.42 0 -0.42 2.68 -0.42 0 -0.42 0"
            preserveAlpha="true"
          />
          <feComponentTransfer>
            <feFuncR type="linear" slope="1.15" intercept="-0.08" />
            <feFuncG type="linear" slope="1.15" intercept="-0.08" />
            <feFuncB type="linear" slope="1.15" intercept="-0.08" />
          </feComponentTransfer>
        </filter>
      </defs>
    </svg>

    <!-- 极简一体式吸顶工作台工具栏 -->
    <div ref="toolbar" class="workbench-bar">
      <div class="bar-section tools-section" role="toolbar" aria-label="阅读与批注工具">
        <div class="segmented-tools">
          <button
            v-for="(item, idx) in TOOLS"
            :key="item.id"
            type="button"
            :class="['tool-item', { active: activeTool === item.id }]"
            :title="`${item.tip} (快捷键 ${idx + 1})`"
            @click="selectTool(item.id)"
          >
            <svg v-if="item.id === 'select'" viewBox="0 0 15 15" fill="none" stroke="currentColor" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M3.5 2.2l8 5.2-3.5 1-1.3 3.6-3.2-9.8z" />
            </svg>
            <svg v-else-if="item.id === 'highlight'" viewBox="0 0 15 15" fill="none" stroke="currentColor" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M9.5 2.5l3 3-6 6H3.5v-3l6-6zM2.5 13h10" />
            </svg>
            <svg v-else-if="item.id === 'rect'" viewBox="0 0 15 15" fill="none" stroke="currentColor" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <rect x="2.2" y="2.8" width="10.6" height="9.4" rx="1.4" />
            </svg>
            <svg v-else-if="item.id === 'ink'" viewBox="0 0 15 15" fill="none" stroke="currentColor" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M2.2 10.8c1.8-3.5 3.4 2.2 5.4-1.5 1.4-2.5 2.8-5.3 5.2-5.3" />
            </svg>
            <svg v-else viewBox="0 0 15 15" fill="none" stroke="currentColor" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M3 2.5h9a1 1 0 0 1 1 1v6.2L9.7 13H3a1 1 0 0 1-1-1v-8.5a1 1 0 0 1 1-1z" />
              <path d="M9.5 9.5V13M9.5 9.5H13" />
            </svg>
            <span class="tool-text">{{ item.label }}</span>
          </button>
        </div>

        <div class="swatch-group" aria-label="批注颜色">
          <button
            v-for="c in ANNOTATION_COLORS"
            :key="c.value"
            type="button"
            :class="['swatch-dot', { active: activeColor === c.value }]"
            :style="{ backgroundColor: c.value }"
            :title="c.name"
            @click="activeColor = c.value"
          />
        </div>

        <button
          v-if="hasSelectionInReader"
          type="button"
          class="selection-pill"
          @click="highlightCurrentTextSelection"
        >
          高亮所选
        </button>
      </div>

      <div class="bar-section nav-zoom-section">
        <!-- 紧凑翻页器 -->
        <div class="pager-box">
          <button
            type="button"
            class="icon-btn"
            :disabled="currentPage <= 1"
            title="上一页 (← / K)"
            @click="scrollToPage(currentPage - 1)"
          >
            <svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M8.5 3.5L5 7l3.5 3.5" />
            </svg>
          </button>
          <div class="pager-readout">
            <input
              type="number"
              min="1"
              :max="effectivePageCount"
              :value="currentPage"
              aria-label="当前页码"
              class="pager-input mono"
              @change="onInlinePageCommit"
            />
            <span class="pager-slash">/</span>
            <span class="mono">{{ effectivePageCount }}</span>
          </div>
          <button
            type="button"
            class="icon-btn"
            :disabled="currentPage >= effectivePageCount"
            title="下一页 (→ / J)"
            @click="scrollToPage(currentPage + 1)"
          >
            <svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M5.5 3.5L9 7l-3.5 3.5" />
            </svg>
          </button>
        </div>

        <!-- 缩放控制 + 一键适宽 -->
        <div class="zoom-box">
          <button type="button" class="icon-btn" :disabled="zoomMode === 'standard' && zoomIndex <= 0" title="缩小 (-)" @click="stepZoom(-1)">
            <svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true">
              <path d="M3.5 7h7" />
            </svg>
          </button>
          <select :value="zoomSelectValue" class="zoom-select mono" aria-label="缩放比例" @change="onZoomSelectChange">
            <option value="fit">适宽</option>
            <option v-for="z in ZOOM_PRESETS" :key="z" :value="String(z)">{{ z }}%</option>
          </select>
          <button type="button" class="icon-btn" :disabled="zoomMode === 'standard' && zoomIndex >= ZOOM_PRESETS.length - 1" title="放大 (+)" @click="stepZoom(1)">
            <svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true">
              <path d="M7 3.5v7M3.5 7h7" />
            </svg>
          </button>
          <button
            type="button"
            :class="['fit-btn', { active: zoomMode === 'fit' }]"
            title="适应阅读区宽度 (W)"
            @click="toggleFitWidth"
          >
            适宽
          </button>
        </div>
      </div>

      <div class="bar-section actions-section">
        <button
          type="button"
          :class="['ghost-btn', 'enhance-btn', { active: scanEnhance }]"
          title="扫描件锐化与去底灰增强，改善低分辨率扫描版清晰度 (E)"
          :aria-pressed="scanEnhance"
          @click="toggleScanEnhance"
        >
          <svg viewBox="0 0 15 15" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M7.5 1.8l1.3 3.4 3.4 1.3-3.4 1.3-1.3 3.4-1.3-3.4-3.4-1.3 3.4-1.3 1.3-3.4z" />
            <path d="M12.2 10.2l.6 1.5 1.5.6-1.5.6-.6 1.5-.6-1.5-1.5-.6 1.5-.6.6-1.5z" />
          </svg>
          <span class="enhance-label">清晰增强</span>
        </button>

        <!-- 桌面端键盘快捷键提示浮层 -->
        <div class="shortcut-pop-wrap">
          <button
            type="button"
            :class="['ghost-btn', 'kbd-trigger', { active: showShortcuts }]"
            title="键盘快捷键说明 (?)"
            @click="showShortcuts = !showShortcuts"
          >
            <span class="mono">?</span>
          </button>
          <div v-if="showShortcuts" class="shortcut-popover" role="dialog" aria-label="键盘快捷键">
            <div class="pop-head">
              <strong>键盘快捷键</strong>
              <button type="button" class="pop-close" @click="showShortcuts = false">✕</button>
            </div>
            <div class="pop-grid">
              <span>翻页</span><span><kbd>←</kbd> <kbd>→</kbd> / <kbd>K</kbd> <kbd>J</kbd></span>
              <span>首末页</span><span><kbd>Home</kbd> / <kbd>End</kbd></span>
              <span>缩放</span><span><kbd>-</kbd> <kbd>+</kbd> / <kbd>0</kbd> 重置</span>
              <span>适应宽度</span><span><kbd>W</kbd></span>
              <span>清晰增强</span><span><kbd>E</kbd> 扫描件锐化</span>
              <span>切换工具</span><span><kbd>1</kbd> ~ <kbd>5</kbd></span>
              <span>收起侧栏</span><span><kbd>B</kbd></span>
            </div>
          </div>
        </div>

        <button
          type="button"
          :class="['ghost-btn', { active: showSidebar }]"
          title="展开或收起侧边栏 (B)"
          @click="showSidebar = !showSidebar"
        >
          <svg viewBox="0 0 15 15" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true">
            <rect x="1.8" y="2.2" width="11.4" height="10.6" rx="1.5" />
            <path d="M9.5 2.2v10.6" />
          </svg>
          <span class="btn-label">侧栏</span>
          <span v-if="annotations.length" class="count-pill mono">{{ annotations.length }}</span>
        </button>

        <a
          v-if="pdfUrl"
          :href="pdfUrl"
          target="_blank"
          rel="noopener noreferrer"
          class="ghost-btn hide-xs"
          title="在新标签页打开原版 PDF"
        >
          <span>原件</span>
          <svg class="tiny-ext" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M3.5 8.5L8.5 3.5M4.5 3.5h4v4" />
          </svg>
        </a>

        <button
          type="button"
          class="primary-btn"
          :disabled="!pdfUrl || exporting"
          @click="handleExportAnnotatedPdf"
        >
          {{ exporting ? '导出中…' : `导出 PDF${annotations.length ? ` (${annotations.length})` : ''}` }}
        </button>
      </div>
    </div>

    <!-- 上次阅读页续读提示条 -->
    <div v-if="resumePage && resumePage > 1 && !loadingPdf && !pdfError" class="resume-banner">
      <div class="resume-info">
        <span>上次阅读至第 <strong class="mono">{{ resumePage }}</strong> 页</span>
      </div>
      <div class="resume-actions">
        <button type="button" class="resume-jump-btn" @click="jumpToResumePage">
          继续阅读 P.{{ resumePage }} →
        </button>
        <button type="button" class="resume-close-btn" aria-label="忽略续读提示" @click="dismissResumeBanner">
          ✕
        </button>
      </div>
    </div>

    <!-- 细线分片加载指示条 -->
    <div v-if="loadingPdf" class="stream-progress" role="status">
      <div class="stream-bar">
        <div class="stream-bar-fill" :style="{ width: `${Math.max(12, loadPercent)}%` }"></div>
      </div>
      <div class="stream-meta">
        <span>正在按需读取 PDF 首屏分片…</span>
        <span v-if="loadPercent > 0" class="mono">{{ loadPercent }}%</span>
      </div>
    </div>

    <!-- 异常提示面板 -->
    <div v-if="!pdfUrl" class="notice-card">
      <h3>未配置对象存储加速域名</h3>
      <p>当前环境未注入 <code>S3_PUBLIC_BASE_URL</code>，无法获取原版 PDF 地址。</p>
    </div>

    <div v-else-if="pdfError" class="notice-card is-error">
      <h3>原版 PDF 暂时无法加载</h3>
      <p class="error-detail mono">{{ pdfError }}</p>
      <p class="error-hint">{{ errorSuggestion }}</p>
      <div class="notice-actions">
        <button type="button" class="primary-btn" @click="loadPdfDocument">重新加载</button>
        <a :href="pdfUrl" target="_blank" rel="noopener noreferrer" class="ghost-btn">
          直接打开原版 PDF ↗
        </a>
      </div>
    </div>

    <!-- 阅读主画布 + 可折叠侧栏 -->
    <div v-else class="workspace-grid" :class="{ 'no-sidebar': !showSidebar }">
      <div
        ref="pagesRootRef"
        class="desk-canvas"
        :class="[`tool-mode-${activeTool}`]"
        @mouseup="checkTextSelection"
        @keyup="checkTextSelection"
      >
        <div
          v-for="page in effectivePageCount"
          :key="page"
          :ref="(el) => setPageFrameRef(el as HTMLElement | null, page)"
          class="paper-sheet"
          :style="getPageFrameStyle(page)"
        >
          <span class="sheet-page-tag mono">{{ page }} / {{ effectivePageCount }}</span>

          <canvas
            :ref="(el) => setCanvasRef(el as HTMLCanvasElement | null, page)"
            :class="['pdf-canvas', { 'is-enhanced': scanEnhance }]"
          />

          <div
            :ref="(el) => setTextLayerRef(el as HTMLDivElement | null, page)"
            class="textLayer pdf-text-layer"
            :class="{ disabled: activeTool !== 'select' }"
          />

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
              <template v-if="ann.type === 'highlight' && ann.rects">
                <rect
                  v-for="(r, rIdx) in ann.rects"
                  :key="`${ann.id}-${rIdx}`"
                  :x="r.x * 1000"
                  :y="r.y * 1000"
                  :width="r.w * 1000"
                  :height="r.h * 1000"
                  :fill="ann.color"
                  fill-opacity="0.28"
                  :stroke="selectedAnnotationId === ann.id ? ann.color : 'none'"
                  stroke-width="2"
                  class="ann-shape"
                  @click.stop="focusAnnotationInSidebar(ann.id)"
                />
              </template>

              <template v-else-if="ann.type === 'rect' && ann.rects">
                <rect
                  v-for="(r, rIdx) in ann.rects"
                  :key="`${ann.id}-${rIdx}`"
                  :x="r.x * 1000"
                  :y="r.y * 1000"
                  :width="r.w * 1000"
                  :height="r.h * 1000"
                  :fill="ann.color"
                  fill-opacity="0.05"
                  :stroke="ann.color"
                  :stroke-width="selectedAnnotationId === ann.id ? 3.2 : 2"
                  class="ann-shape"
                  @click.stop="focusAnnotationInSidebar(ann.id)"
                />
              </template>

              <polyline
                v-else-if="ann.type === 'ink' && ann.points && ann.points.length >= 2"
                :points="formatSvgPoints(ann.points)"
                fill="none"
                :stroke="ann.color"
                :stroke-width="selectedAnnotationId === ann.id ? 3.6 : 2.2"
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-opacity="0.9"
                class="ann-shape"
                @click.stop="focusAnnotationInSidebar(ann.id)"
              />
            </template>

            <rect
              v-if="draftRect && draftPage === page"
              :x="draftRect.x * 1000"
              :y="draftRect.y * 1000"
              :width="draftRect.w * 1000"
              :height="draftRect.h * 1000"
              :fill="activeColor"
              :fill-opacity="activeTool === 'highlight' ? 0.28 : 0.06"
              :stroke="activeTool === 'rect' ? activeColor : 'none'"
              stroke-width="2"
              stroke-dasharray="5 3"
            />
            <polyline
              v-if="draftInkPoints.length >= 2 && draftPage === page"
              :points="formatSvgPoints(draftInkPoints)"
              fill="none"
              :stroke="activeColor"
              stroke-width="2.2"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
          </svg>

          <button
            v-for="noteAnn in getPagePinAnnotations(page)"
            :key="`pin-${noteAnn.id}`"
            type="button"
            class="note-pin mono"
            :class="{ selected: selectedAnnotationId === noteAnn.id }"
            :style="getPinStyle(noteAnn)"
            :title="noteAnn.comment || '点击编辑批注'"
            @click.stop="focusAnnotationInSidebar(noteAnn.id)"
          >
            {{ getAnnotationBadgeNumber(noteAnn.id) }}
          </button>

          <div v-if="!renderedPages.has(page)" class="sheet-skeleton">
            <span class="mono">P.{{ page }}</span>
          </div>
        </div>
      </div>

      <!-- 极简右侧检查器面板 -->
      <aside v-if="showSidebar" class="inspector-aside">
        <div class="inspector-card">
          <div class="inspector-tabs" role="tablist">
            <button
              type="button"
              :class="['insp-tab', { active: sidebarTab === 'outline' }]"
              @click="openOutlineTab"
            >
              目录
            </button>
            <button
              type="button"
              :class="['insp-tab', { active: sidebarTab === 'notes' }]"
              @click="sidebarTab = 'notes'"
            >
              批注 <span class="mono">({{ annotations.length }})</span>
            </button>
            <button
              type="button"
              :class="['insp-tab', { active: sidebarTab === 'nav' }]"
              @click="sidebarTab = 'nav'"
            >
              定位
            </button>
          </div>

          <!-- 目录面板（按需解析目标页码，不提前拉取全书页树） -->
          <div v-if="sidebarTab === 'outline'" class="insp-body">
            <div v-if="outlineItems.length === 0" class="insp-empty">
              该原版 PDF 未内置书签目录，可通过顶部页码框或键盘 <kbd>←</kbd> <kbd>→</kbd> 快速翻页。
            </div>
            <ul v-else class="outline-tree">
              <li v-for="(item, idx) in outlineItems" :key="idx">
                <button
                  type="button"
                  :class="['outline-row', { current: item.page !== null && currentPage === item.page }]"
                  :style="{ paddingLeft: `${8 + item.level * 12}px` }"
                  @click="handleOutlineClick(item)"
                >
                  <span class="outline-label">{{ item.title }}</span>
                  <span v-if="item.page !== null" class="outline-pg mono">{{ item.page }}</span>
                </button>
              </li>
            </ul>
          </div>

          <!-- 批注面板 -->
          <div v-else-if="sidebarTab === 'notes'" class="insp-body">
            <div class="notes-bar">
              <button
                type="button"
                class="line-btn"
                :disabled="annotations.length === 0"
                @click="exportJson(exportFilenameBase)"
              >
                备份 JSON
              </button>
              <label class="line-btn">
                导入
                <input type="file" accept="application/json" hidden @change="handleImportJson" />
              </label>
              <button
                type="button"
                class="line-btn is-danger"
                :disabled="annotations.length === 0"
                @click="confirmClearAnnotations"
              >
                清空
              </button>
            </div>

            <div v-if="sortedAnnotations.length === 0" class="insp-empty">
              暂无本地批注。划选正文或按 <kbd>2</kbd>~<kbd>5</kbd> 切换批注工具即可记录，自动保存于浏览器本地。
            </div>

            <div v-else class="note-items">
              <div
                v-for="(ann, idx) in sortedAnnotations"
                :key="ann.id"
                :class="['note-item', { active: selectedAnnotationId === ann.id }]"
                @click="jumpToAnnotation(ann)"
              >
                <div class="note-head">
                  <span class="note-meta">
                    <i class="note-dot" :style="{ backgroundColor: ann.color }"></i>
                    <strong class="mono">#{{ idx + 1 }}</strong>
                    <span class="mono">P.{{ ann.page }}</span>
                    <span>{{ toolLabelMap[ann.type] }}</span>
                  </span>
                  <button
                    type="button"
                    class="del-link"
                    title="删除批注"
                    @click.stop="removeAnnotation(ann.id)"
                  >
                    删除
                  </button>
                </div>

                <blockquote v-if="ann.quote" class="note-quote">{{ ann.quote }}</blockquote>

                <textarea
                  :ref="(el) => setNoteInputRef(el as HTMLTextAreaElement | null, ann.id)"
                  class="note-input"
                  rows="2"
                  placeholder="输入批注说明（自动保存）…"
                  :value="ann.comment"
                  @click.stop
                  @input="onCommentInput(ann.id, $event)"
                />
              </div>
            </div>
          </div>

          <!-- 定位面板 -->
          <div v-else class="insp-body">
            <div class="pos-head">
              <span>阅读进度</span>
              <strong class="mono">{{ currentPage }} / {{ effectivePageCount }} ({{ progressPercent }}%)</strong>
            </div>
            <input
              class="pos-slider"
              type="range"
              min="1"
              :max="effectivePageCount"
              :value="currentPage"
              aria-label="阅读进度滑块"
              @input="handleSliderInput"
            />
            <div class="pos-grid">
              <button
                type="button"
                class="line-btn"
                :disabled="currentPage <= 1"
                @click="scrollToPage(currentPage - 1)"
              >
                上一页
              </button>
              <button
                type="button"
                class="line-btn"
                :disabled="currentPage >= effectivePageCount"
                @click="scrollToPage(currentPage + 1)"
              >
                下一页
              </button>
            </div>
            <div class="jump-row">
              <input
                type="number"
                min="1"
                :max="effectivePageCount"
                v-model.number="jumpPage"
                class="jump-input mono"
                placeholder="页码"
                @keydown.enter="scrollToPage(jumpPage)"
              />
              <button type="button" class="line-btn" @click="scrollToPage(jumpPage)">跳转</button>
              <button type="button" class="line-btn" @click="scrollToTop">回首页</button>
            </div>
            <div class="lazy-badge">
              <span>已启用 HTTP 206 按页分片懒加载（仅请求当前可见页数据）</span>
            </div>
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
import {
  ANNOTATION_COLORS,
  type AnnotationTool,
  type DocEntry,
  type NormalizedRect,
  type PdfAnnotation,
} from '../types'
import { useAnnotations } from '../composables/useAnnotations'
import { useReadingWorkspace } from '../composables/useReadingWorkspace'

// 指向构建期生成的标准 .js 后缀 Worker，彻底兼容未配置 .mjs MIME 的 Nginx
pdfjsLib.GlobalWorkerOptions.workerSrc = __PDFJS_WORKER_URL__

const props = defineProps<{
  doc: DocEntry
  pdfUrl: string
  pageCount: number
}>()

const TOOLS: Array<{ id: AnnotationTool; label: string; tip: string }> = [
  { id: 'select', label: '阅读', tip: '选择复制正文，或划选文字一键高亮' },
  { id: 'highlight', label: '高亮', tip: '拖拽框选荧光高亮（支持扫描版与图表）' },
  { id: 'rect', label: '框注', tip: '拖拽绘制重点矩形边框' },
  { id: 'ink', label: '画笔', tip: '手绘圈点划线批注' },
  { id: 'note', label: '便签', tip: '点击页面任意位置插入编号便签' },
]

const toolLabelMap: Record<PdfAnnotation['type'], string> = {
  highlight: '高亮',
  rect: '框注',
  ink: '画笔',
  note: '便签',
}

const ZOOM_PRESETS = [75, 90, 100, 115, 130, 150, 175, 200]
const IDEAL_DESKTOP_PAGE_WIDTH = 880
const RANGE_CHUNK_SIZE = 65536 * 8 // 512 KB 黄金分片：首屏仅需 2~3 次往返，同时跳过未浏览的 90%+ 页面
const MAX_CACHED_CANVASES = 10
const toolbar = ref<HTMLElement>()
const barHeight = ref(0)

// 窄屏下工具栏可能折成多行，跳页和页码同步使用同一处定位基准。
function pageAnchor() {
  if (!toolbar.value) return 0
  return parseFloat(getComputedStyle(toolbar.value).top) + toolbar.value.offsetHeight + 12
}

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
const zoomMode = ref<'standard' | 'fit'>('standard')
const containerInnerWidth = ref<number>(IDEAL_DESKTOP_PAGE_WIDTH)
const showSidebar = ref(true)
const showShortcuts = ref(false)
const scanEnhance = ref(
  typeof window !== 'undefined' && window.localStorage.getItem('bz_gmkit_scan_enhance') === '1'
)

function toggleScanEnhance() {
  scanEnhance.value = !scanEnhance.value
  try {
    window.localStorage.setItem('bz_gmkit_scan_enhance', scanEnhance.value ? '1' : '0')
  } catch {
    // ignore
  }
}
const sidebarTab = ref<'outline' | 'notes' | 'nav'>('notes')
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
  page: number | null
  rawDest: any
  level: number
}
const outlineItems = ref<FlatOutlineItem[]>([])
let outlineResolvedAll = false

const pagesRootRef = ref<HTMLElement | null>(null)
const currentPage = ref(1)
const jumpPage = ref(1)
const resumePage = ref<number | null>(null)
const { getLastRead, recordReading } = useReadingWorkspace()
let recordReadingTimer: number | null = null

const effectivePageCount = computed(() =>
  loadedPageCount.value > 0 ? loadedPageCount.value : Math.max(1, props.pageCount || 1)
)
const zoomIndex = computed(() => ZOOM_PRESETS.indexOf(zoomPercent.value))
const zoomSelectValue = computed(() => (zoomMode.value === 'fit' ? 'fit' : String(zoomPercent.value)))

// 关键：基准宽度自动适配容器可用宽度（手机 100% 即满屏等比宽度，绝不超出容器后再被 CSS 挤压变形）
const baseReadingWidth = computed(() =>
  Math.max(240, Math.min(IDEAL_DESKTOP_PAGE_WIDTH, containerInnerWidth.value))
)
const displayPageWidth = computed(() => {
  if (zoomMode.value === 'fit') {
    return Math.max(240, Math.min(1240, containerInnerWidth.value))
  }
  return Math.max(200, Math.round((baseReadingWidth.value * zoomPercent.value) / 100))
})

const progressPercent = computed(() =>
  effectivePageCount.value > 0
    ? Math.round((currentPage.value / effectivePageCount.value) * 100)
    : 0
)
const exportFilenameBase = computed(() => {
  const code = props.doc.standardCode ? `${props.doc.standardCode.replace(/\//g, '')} ` : ''
  return `${code}${props.doc.title}`.trim()
})

const errorSuggestion = computed(() => {
  const msg = (pdfError.value || '').toLowerCase()
  if (msg.includes('worker') || msg.includes('imported module')) {
    return '浏览器缓存了旧版脚本资源，请按 Shift + 刷新页面后重试。'
  }
  if (msg.includes('404') || msg.includes('missing pdf')) {
    return '远端存储尚未找到该 PDF 原件，请确认对象存储同步已完成。'
  }
  return '若您刚切换网络或代理 DNS 缓存尚未刷新，可点击“重新加载”或直接在新标签页打开原版 PDF。'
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

// 严格按每页真实宽高比同时锁定 width 与 height，且禁止 CSS max-width 单边挤压导致纵横比畸变
function getPageFrameStyle(page: number): Record<string, string> {
  const ratio = pageAspectRatios.value[page] || defaultAspectRatio.value
  const w = displayPageWidth.value
  const h = Math.round(w / ratio)
  return {
    width: `${w}px`,
    height: `${h}px`,
  }
}

const pageFrameRefs = new Map<number, HTMLElement>()
const canvasRefs = new Map<number, HTMLCanvasElement>()
const textLayerRefs = new Map<number, HTMLDivElement>()
const noteInputRefs = new Map<string, HTMLTextAreaElement>()
const visiblePageSet = new Set<number>()
const renderedPages = shallowRef(new Set<number>())
const activeRenderTasks = new Map<number, RenderTask>()
const activeTextLayers = new Map<number, pdfjsLib.TextLayer>()
const renderedAtWidth = new Map<number, number>()
const pageRenderGen = new Map<number, number>()

let pdfDoc: PDFDocumentProxy | null = null
let loadingTask: pdfjsLib.PDFDocumentLoadingTask | null = null
let ioObserver: IntersectionObserver | null = null
let resizeObserver: ResizeObserver | null = null
let resizeTimer: number | null = null
let scrollRaf: number | null = null
let programmaticScrollUntil = 0

function scheduleRecordReading(page: number) {
  if (recordReadingTimer !== null) window.clearTimeout(recordReadingTimer)
  recordReadingTimer = window.setTimeout(() => {
    recordReadingTimer = null
    recordReading(props.doc.id, page, effectivePageCount.value)
  }, 420)
}

function jumpToResumePage() {
  if (!resumePage.value) return
  const target = resumePage.value
  resumePage.value = null
  scrollToPage(target)
  recordReading(props.doc.id, target, effectivePageCount.value)
}

function dismissResumeBanner() {
  resumePage.value = null
  recordReading(props.doc.id, currentPage.value, effectivePageCount.value)
}

function measureContainerWidth() {
  const el = pagesRootRef.value
  if (!el) return
  const style = window.getComputedStyle(el)
  const padX =
    (Number.parseFloat(style.paddingLeft) || 0) + (Number.parseFloat(style.paddingRight) || 0)
  const inner = Math.floor(el.clientWidth - padX)
  if (inner > 120 && Math.abs(inner - containerInnerWidth.value) >= 2) {
    containerInnerWidth.value = inner
  }
}

function setupContainerResizeObserver() {
  resizeObserver?.disconnect()
  if (!pagesRootRef.value || typeof ResizeObserver === 'undefined') return
  measureContainerWidth()
  resizeObserver = new ResizeObserver(() => {
    measureContainerWidth()
    if (toolbar.value) barHeight.value = toolbar.value.offsetHeight
  })
  if (toolbar.value) resizeObserver.observe(toolbar.value)
  resizeObserver.observe(pagesRootRef.value)
}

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
  if (zoomMode.value === 'fit') {
    const approx = Math.round((displayPageWidth.value / baseReadingWidth.value) * 100)
    let closestIdx = 0
    let bestDiff = Infinity
    ZOOM_PRESETS.forEach((p, idx) => {
      const d = Math.abs(p - approx)
      if (d < bestDiff) {
        bestDiff = d
        closestIdx = idx
      }
    })
    zoomMode.value = 'standard'
    const nextIdx = Math.max(0, Math.min(ZOOM_PRESETS.length - 1, closestIdx + delta))
    zoomPercent.value = ZOOM_PRESETS[nextIdx]
    return
  }
  const cur = zoomIndex.value >= 0 ? zoomIndex.value : 2
  const nextIdx = Math.max(0, Math.min(ZOOM_PRESETS.length - 1, cur + delta))
  zoomPercent.value = ZOOM_PRESETS[nextIdx]
}

function resetZoom() {
  zoomMode.value = 'standard'
  zoomPercent.value = 100
}

function toggleFitWidth() {
  zoomMode.value = zoomMode.value === 'fit' ? 'standard' : 'fit'
}

function onZoomSelectChange(event: Event) {
  const val = (event.target as HTMLSelectElement).value
  if (val === 'fit') {
    zoomMode.value = 'fit'
  } else {
    zoomMode.value = 'standard'
    zoomPercent.value = Number(val) || 100
  }
}

function onInlinePageCommit(event: Event) {
  const val = Number((event.target as HTMLInputElement).value)
  if (!Number.isNaN(val)) {
    scrollToPage(val)
  }
}

// 回收远离当前视口的离屏高分 Canvas 显存，确保手机端长文档流畅不崩溃
function evictFarOffscreenCanvases(anchorPage: number) {
  if (renderedPages.value.size <= MAX_CACHED_CANVASES) return
  let changed = false
  const nextSet = new Set(renderedPages.value)
  for (const p of nextSet) {
    if (Math.abs(p - anchorPage) > 8 && !visiblePageSet.has(p)) {
      const canvas = canvasRefs.get(p)
      if (canvas) {
        canvas.width = 1
        canvas.height = 1
      }
      const textEl = textLayerRefs.get(p)
      if (textEl) {
        textEl.innerHTML = ''
      }
      renderedAtWidth.delete(p)
      nextSet.delete(p)
      changed = true
    }
  }
  if (changed) {
    renderedPages.value = nextSet
  }
}

async function renderSinglePage(pageNumber: number) {
  if (!pdfDoc) return
  const targetWidth = displayPageWidth.value
  if (renderedAtWidth.get(pageNumber) === targetWidth && renderedPages.value.has(pageNumber)) {
    return
  }

  const gen = (pageRenderGen.get(pageNumber) ?? 0) + 1
  pageRenderGen.set(pageNumber, gen)

  const prevTask = activeRenderTasks.get(pageNumber)
  if (prevTask) {
    activeRenderTasks.delete(pageNumber)
    prevTask.cancel()
    await prevTask.promise.catch(() => {})
  }
  const prevText = activeTextLayers.get(pageNumber)
  if (prevText) {
    activeTextLayers.delete(pageNumber)
    prevText.cancel()
  }

  if (!pdfDoc || pageRenderGen.get(pageNumber) !== gen) return

  const canvas = canvasRefs.get(pageNumber)
  const textContainer = textLayerRefs.get(pageNumber)
  if (!canvas) return

  try {
    const page = await pdfDoc.getPage(pageNumber)
    if (!pdfDoc || pageRenderGen.get(pageNumber) !== gen) return

    const unscaledVp = page.getViewport({ scale: 1 })
    const ratio = unscaledVp.width / unscaledVp.height
    if (pageAspectRatios.value[pageNumber] !== ratio) {
      pageAspectRatios.value = { ...pageAspectRatios.value, [pageNumber]: ratio }
    }

    const cssScale = targetWidth / unscaledVp.width
    const cssViewport = page.getViewport({ scale: cssScale })
    const maxDpr = window.innerWidth < 768 ? 2 : 2.25
    const dpr = Math.min(window.devicePixelRatio || 1, maxDpr)

    canvas.width = Math.max(1, Math.round(cssViewport.width * dpr))
    canvas.height = Math.max(1, Math.round(cssViewport.height * dpr))

    const transform = dpr !== 1 ? [dpr, 0, 0, dpr, 0, 0] : undefined
    const renderTask = page.render({
      canvas,
      viewport: cssViewport,
      transform,
    })
    activeRenderTasks.set(pageNumber, renderTask)
    await renderTask.promise
    if (activeRenderTasks.get(pageNumber) === renderTask) {
      activeRenderTasks.delete(pageNumber)
    }
    if (pageRenderGen.get(pageNumber) !== gen) return

    if (textContainer) {
      textContainer.innerHTML = ''
      textContainer.style.setProperty('--scale-factor', String(cssViewport.scale))
      const textContent = await page.getTextContent()
      if (pageRenderGen.get(pageNumber) !== gen) return
      const textLayer = new pdfjsLib.TextLayer({
        textContentSource: textContent,
        container: textContainer,
        viewport: cssViewport,
      })
      activeTextLayers.set(pageNumber, textLayer)
      await textLayer.render()
      if (activeTextLayers.get(pageNumber) === textLayer) {
        activeTextLayers.delete(pageNumber)
      }
    }

    renderedAtWidth.set(pageNumber, targetWidth)
    const nextSet = new Set(renderedPages.value)
    nextSet.add(pageNumber)
    renderedPages.value = nextSet
    evictFarOffscreenCanvases(currentPage.value)
  } catch (err: any) {
    if (err?.name === 'RenderingCancelledException') return
    if (pageRenderGen.get(pageNumber) !== gen) return
    console.warn(`渲染第 ${pageNumber} 页异常:`, err)
  }
}

function scheduleVisiblePageRenders(centerPage?: number) {
  if (!pdfDoc) return
  const pagesToRender = new Set<number>(visiblePageSet)
  const anchor = centerPage ?? currentPage.value
  // 严格只预渲染当前页与相邻 1 页，避免一次性触发大量远端 Range 分片请求
  for (let p = Math.max(1, anchor - 1); p <= Math.min(effectivePageCount.value, anchor + 1); p += 1) {
    pagesToRender.add(p)
  }
  for (const p of pagesToRender) {
    void renderSinglePage(p)
  }
}

// 仅提取轻量书签标题树，目标页码在打开目录面板或点击时按需解析，避免初始加载遍历整本书页树
async function loadShallowOutline(docProxy: PDFDocumentProxy): Promise<FlatOutlineItem[]> {
  try {
    const rawOutline = await docProxy.getOutline()
    if (!rawOutline || rawOutline.length === 0) return []
    const flat: FlatOutlineItem[] = []
    const walk = (items: any[], level: number) => {
      for (const item of items) {
        if (item.title) {
          flat.push({
            title: String(item.title).trim(),
            page: null,
            rawDest: item.dest,
            level,
          })
        }
        if (Array.isArray(item.items) && item.items.length > 0 && level < 3) {
          walk(item.items, level + 1)
        }
      }
    }
    walk(rawOutline, 0)
    return flat
  } catch {
    return []
  }
}

async function resolveOutlineItemPage(item: FlatOutlineItem): Promise<number> {
  if (item.page !== null) return item.page
  if (!pdfDoc || !item.rawDest) {
    item.page = 1
    return 1
  }
  try {
    let dest = item.rawDest
    if (typeof dest === 'string') {
      dest = await pdfDoc.getDestination(dest)
    }
    if (Array.isArray(dest) && dest[0]) {
      const idx = await pdfDoc.getPageIndex(dest[0])
      item.page = idx + 1
      return item.page
    }
  } catch {
    // ignore
  }
  item.page = 1
  return 1
}

async function resolveAllOutlinePagesLazily() {
  if (outlineResolvedAll || !pdfDoc || outlineItems.value.length === 0) return
  outlineResolvedAll = true
  for (const item of outlineItems.value) {
    if (!pdfDoc) break
    await resolveOutlineItemPage(item)
  }
  outlineItems.value = [...outlineItems.value]
}

function openOutlineTab() {
  sidebarTab.value = 'outline'
  void resolveAllOutlinePagesLazily()
}

async function handleOutlineClick(item: FlatOutlineItem) {
  const targetPage = await resolveOutlineItemPage(item)
  outlineItems.value = [...outlineItems.value]
  scrollToPage(targetPage)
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
    { rootMargin: '480px 0px' }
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
  pageRenderGen.clear()
  renderedPages.value = new Set()
  visiblePageSet.clear()
  outlineResolvedAll = false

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
    // 严格开启按需 HTTP 206 Range 分片懒加载：
    // disableStream: true + disableAutoFetch: true 确保绝不发起整文件下载，仅拉取当前浏览页所需字节块
    const task = pdfjsLib.getDocument({
      url: props.pdfUrl,
      rangeChunkSize: RANGE_CHUNK_SIZE,
      disableStream: true,
      disableAutoFetch: true,
      cMapUrl: '/pdfjs/cmaps/',
      cMapPacked: true,
      standardFontDataUrl: '/pdfjs/standard_fonts/',
      wasmUrl: '/pdfjs/wasm/',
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
    setupContainerResizeObserver()
    await nextTick()
    setupIntersectionObserver()

    const prevRead = getLastRead(props.doc.id)
    const queryPage =
      typeof window !== 'undefined'
        ? Number(new URLSearchParams(window.location.search).get('page') || 0)
        : 0

    if (queryPage > 1 && queryPage <= loaded.numPages) {
      resumePage.value = null
      scrollToPage(queryPage)
      recordReading(props.doc.id, queryPage, loaded.numPages)
    } else if (prevRead && prevRead.page > 1 && prevRead.page <= loaded.numPages) {
      resumePage.value = prevRead.page
      scheduleVisiblePageRenders(1)
    } else {
      resumePage.value = null
      scheduleVisiblePageRenders(1)
      recordReading(props.doc.id, 1, loaded.numPages)
    }

    const shallowOutline = await loadShallowOutline(loaded)
    outlineItems.value = shallowOutline
    if (shallowOutline.length > 0 && annotations.value.length === 0) {
      sidebarTab.value = 'outline'
      if (showSidebar.value) {
        void resolveAllOutlinePagesLazily()
      }
    }
  } catch (err: any) {
    loadingPdf.value = false
    if (err?.name === 'AbortException') return
    pdfError.value = err?.message || '无法读取远端 PDF 数据流'
  }
}

watch(
  () => props.pdfUrl,
  () => {
    void loadPdfDocument()
  }
)

watch(currentPage, (nextPage) => {
  if (loadingPdf.value || !pdfDoc) return
  if (resumePage.value && nextPage === resumePage.value) {
    resumePage.value = null
  }
  if (!resumePage.value || nextPage > 1) {
    scheduleRecordReading(nextPage)
  }
})

// 当缩放比例或容器实际可用宽度变化时，防抖重绘当前可见页，保持高清无变形
watch(displayPageWidth, () => {
  if (resizeTimer !== null) window.clearTimeout(resizeTimer)
  resizeTimer = window.setTimeout(async () => {
    resizeTimer = null
    renderedAtWidth.clear()
    await nextTick()
    scheduleVisiblePageRenders(currentPage.value)
  }, 90)
})

watch(showSidebar, async () => {
  await nextTick()
  measureContainerWidth()
  if (showSidebar.value && sidebarTab.value === 'outline') {
    void resolveAllOutlinePagesLazily()
  }
})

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
  showSidebar.value = true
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
    window.alert(`已导入 ${count} 条批注`)
  } catch (err: any) {
    window.alert(`导入失败: ${err?.message || 'JSON 格式不正确'}`)
  }
}

function confirmClearAnnotations() {
  if (window.confirm('确定清空当前标准文档的所有本地批注吗？')) {
    void clearAllAnnotations()
    selectedAnnotationId.value = null
  }
}

// 导出引擎 pdf-lib (~430KB) 仅在用户点击“导出 PDF”时动态按需加载，阅读阶段 0 开销
async function handleExportAnnotatedPdf() {
  if (!props.pdfUrl || exporting.value) return
  exporting.value = true
  try {
    const { exportAnnotatedPdf } = await import('../utils/exportAnnotatedPdf')
    await exportAnnotatedPdf({
      pdfjsDoc: pdfDoc,
      pdfUrl: props.pdfUrl,
      annotations: sortedAnnotations.value,
      filenameBase: exportFilenameBase.value,
    })
  } catch (err: any) {
    window.alert(`导出 PDF 失败: ${err?.message || '读取原文件流异常'}`)
  } finally {
    exporting.value = false
  }
}

function clampPage(page: number) {
  return Math.max(1, Math.min(page || 1, effectivePageCount.value))
}

function syncCurrentPageFromViewport() {
  const anchor = pageAnchor()
  let bestPage = 1
  let bestDist = Number.POSITIVE_INFINITY
  for (const [page, el] of pageFrameRefs) {
    const dist = Math.abs(el.getBoundingClientRect().top - anchor)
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
    if (performance.now() < programmaticScrollUntil) return
    syncCurrentPageFromViewport()
  })
}

function scrollToPage(target: number) {
  const p = clampPage(target)
  currentPage.value = p
  jumpPage.value = p
  programmaticScrollUntil = performance.now() + 520
  scheduleVisiblePageRenders(p)
  nextTick(() => {
    const el = pageFrameRefs.get(p)
    if (!el) return
    const top = window.scrollY + el.getBoundingClientRect().top - pageAnchor()
    window.scrollTo({ top: Math.max(0, top), behavior: 'smooth' })
  })
}

function handleSliderInput(event: Event) {
  scrollToPage(Number((event.target as HTMLInputElement).value))
}

function scrollToTop() {
  scrollToPage(1)
}

// 键盘翻页、缩放与批注工具切换快捷键
function onReaderKeydown(e: KeyboardEvent) {
  const target = e.target as HTMLElement | null
  if (
    target &&
    (target.tagName === 'INPUT' ||
      target.tagName === 'TEXTAREA' ||
      target.tagName === 'SELECT' ||
      target.isContentEditable)
  ) {
    return
  }
  if (e.metaKey || e.ctrlKey || e.altKey) return

  switch (e.key) {
    case 'ArrowLeft':
    case 'PageUp':
    case 'k':
    case 'K':
      e.preventDefault()
      scrollToPage(currentPage.value - 1)
      break
    case 'ArrowRight':
    case 'PageDown':
    case 'j':
    case 'J':
      e.preventDefault()
      scrollToPage(currentPage.value + 1)
      break
    case 'Home':
      e.preventDefault()
      scrollToPage(1)
      break
    case 'End':
      e.preventDefault()
      scrollToPage(effectivePageCount.value)
      break
    case '+':
    case '=':
      e.preventDefault()
      stepZoom(1)
      break
    case '-':
    case '_':
      e.preventDefault()
      stepZoom(-1)
      break
    case '0':
      e.preventDefault()
      resetZoom()
      break
    case 'w':
    case 'W':
      e.preventDefault()
      toggleFitWidth()
      break
    case 'e':
    case 'E':
      e.preventDefault()
      toggleScanEnhance()
      break
    case 'b':
    case 'B':
    case '[':
      e.preventDefault()
      showSidebar.value = !showSidebar.value
      break
    case '?':
      e.preventDefault()
      showShortcuts.value = !showShortcuts.value
      break
    case '1':
    case '2':
    case '3':
    case '4':
    case '5': {
      const idx = Number(e.key) - 1
      if (TOOLS[idx]) {
        e.preventDefault()
        selectTool(TOOLS[idx].id)
      }
      break
    }
    case 'Escape':
      if (showShortcuts.value) {
        showShortcuts.value = false
      } else if (draftPage.value !== null) {
        cancelDrawing()
      } else if (activeTool.value !== 'select') {
        selectTool('select')
      }
      break
  }
}

onMounted(() => {
  if (window.innerWidth < 1080) {
    showSidebar.value = false
  }
  window.addEventListener('scroll', onWindowScroll, { passive: true })
  window.addEventListener('keydown', onReaderKeydown)
  nextTick(() => {
    setupContainerResizeObserver()
  })
  void loadPdfDocument()
})

onBeforeUnmount(() => {
  if (scrollRaf !== null) window.cancelAnimationFrame(scrollRaf)
  if (resizeTimer !== null) window.clearTimeout(resizeTimer)
  if (recordReadingTimer !== null) window.clearTimeout(recordReadingTimer)
  resizeObserver?.disconnect()
  window.removeEventListener('scroll', onWindowScroll)
  window.removeEventListener('keydown', onReaderKeydown)
  void cleanupPdfInstance()
})
</script>

<style scoped>
.pdf-workbench {
  width: 100%;
}

/* 极简吸顶工具栏 */
.workbench-bar {
  position: sticky;
  top: calc(var(--topbar-height) + 6px);
  z-index: 25;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px 12px;
  margin-bottom: 14px;
  padding: 8px 12px;
  background: var(--topbar-bg);
  backdrop-filter: saturate(180%) blur(12px);
  -webkit-backdrop-filter: saturate(180%) blur(12px);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  box-shadow: var(--shadow-sm);
}

.resume-banner {
  margin-bottom: 12px;
  padding: 8px 12px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  font-size: var(--text-xs);
  color: var(--ink-secondary);
}

.resume-info {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.resume-actions {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.resume-jump-btn {
  height: 26px;
  padding: 0 10px;
  border: 1px solid var(--brand-border);
  border-radius: 5px;
  background: var(--brand-soft);
  color: var(--brand);
  font-size: var(--text-xs);
  font-weight: var(--fw-semibold);
  cursor: pointer;
}

.resume-jump-btn:hover {
  background: var(--ink);
  color: var(--bg-canvas);
}

.resume-close-btn {
  width: 24px;
  height: 24px;
  border: none;
  border-radius: 4px;
  background: transparent;
  color: var(--ink-faint);
  cursor: pointer;
}

.resume-close-btn:hover {
  background: var(--surface-hover);
  color: var(--ink);
}

.bar-section {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.segmented-tools {
  display: inline-flex;
  padding: 2px;
  background: var(--bg-subtle);
  border-radius: 6px;
  gap: 2px;
}

.tool-item {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  height: 30px;
  padding: 0 10px;
  border: none;
  border-radius: 4px;
  background: transparent;
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  cursor: pointer;
  transition: background-color 0.14s ease, color 0.14s ease, box-shadow 0.14s ease;
}

.tool-item svg {
  width: 14px;
  height: 14px;
  flex-shrink: 0;
}

.tool-item:hover {
  color: var(--ink);
}

.tool-item.active {
  background: var(--surface);
  color: var(--brand);
  font-weight: var(--fw-semibold);
  box-shadow: var(--shadow-xs);
}

.swatch-group {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 0 2px;
}

.swatch-dot {
  width: 16px;
  height: 16px;
  border-radius: 999px;
  border: 1.5px solid var(--surface);
  box-shadow: 0 0 0 1px var(--border-strong);
  cursor: pointer;
  transition: transform 0.14s ease, box-shadow 0.14s ease;
}

.swatch-dot.active {
  transform: scale(1.18);
  box-shadow: 0 0 0 1.5px var(--surface), 0 0 0 3px var(--ink);
}

.selection-pill {
  height: 30px;
  padding: 0 10px;
  border: 1px solid rgba(168, 85, 13, 0.35);
  border-radius: 5px;
  background: var(--warn-soft);
  color: var(--warn);
  font-size: var(--text-xs);
  font-weight: var(--fw-semibold);
  cursor: pointer;
}

.pager-box,
.zoom-box {
  display: inline-flex;
  align-items: center;
  height: 32px;
  border: 1px solid var(--border);
  border-radius: var(--radius-xs);
  background: var(--surface);
  overflow: hidden;
}

.icon-btn {
  width: 30px;
  height: 30px;
  border: none;
  background: transparent;
  color: var(--ink-secondary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background-color 0.12s ease, color 0.12s ease;
}

.icon-btn svg {
  width: 13px;
  height: 13px;
}

.icon-btn:hover:not(:disabled) {
  background: var(--surface-hover);
  color: var(--ink);
}

.icon-btn:disabled {
  opacity: 0.35;
  cursor: not-allowed;
}

.pager-readout {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  padding: 0 6px;
  border-left: 1px solid var(--border-subtle);
  border-right: 1px solid var(--border-subtle);
  font-size: var(--text-xs);
  color: var(--ink-muted);
}

.pager-input {
  width: 36px;
  height: 24px;
  border: none;
  outline: none;
  background: transparent;
  text-align: center;
  font-size: var(--text-xs);
  font-weight: var(--fw-semibold);
  color: var(--ink);
  -moz-appearance: textfield;
}

.pager-input::-webkit-outer-spin-button,
.pager-input::-webkit-inner-spin-button {
  -webkit-appearance: none;
  margin: 0;
}

.pager-slash {
  color: var(--border-strong);
}

.zoom-select {
  height: 30px;
  padding: 0 5px;
  border: none;
  border-left: 1px solid var(--border-subtle);
  border-right: 1px solid var(--border-subtle);
  background: transparent;
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  cursor: pointer;
  outline: none;
}

.fit-btn {
  height: 30px;
  padding: 0 9px;
  border: none;
  border-left: 1px solid var(--border-subtle);
  background: transparent;
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  cursor: pointer;
  transition: background-color 0.14s ease, color 0.14s ease;
}

.fit-btn:hover {
  background: var(--surface-hover);
  color: var(--ink);
}

.fit-btn.active {
  background: var(--brand-soft);
  color: var(--brand);
  font-weight: var(--fw-semibold);
}

/* 快捷键浮层 */
.shortcut-pop-wrap {
  position: relative;
}

.kbd-trigger {
  width: 32px;
  padding: 0 !important;
}

.shortcut-popover {
  position: absolute;
  top: calc(100% + 8px);
  right: 0;
  z-index: 50;
  width: 248px;
  padding: 12px 14px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  box-shadow: var(--shadow-md);
  font-size: var(--text-xs);
}

.pop-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
  padding-bottom: 7px;
  border-bottom: 1px solid var(--border-subtle);
  color: var(--ink);
}

.pop-close {
  border: none;
  background: transparent;
  color: var(--ink-faint);
  font-size: 12px;
  cursor: pointer;
}

.pop-grid {
  display: grid;
  grid-template-columns: 68px 1fr;
  gap: 7px 8px;
  align-items: center;
  color: var(--ink-secondary);
}

.pop-grid kbd,
.insp-empty kbd {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 19px;
  height: 19px;
  padding: 0 5px;
  border: 1px solid var(--border);
  border-radius: 4px;
  background: var(--surface-soft);
  font-size: 11px;
  color: var(--ink);
}

.ghost-btn,
.primary-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  height: 32px;
  padding: 0 11px;
  border-radius: var(--radius-xs);
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  cursor: pointer;
  transition: all 0.14s ease;
  white-space: nowrap;
}

.ghost-btn {
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--ink-secondary);
}

.ghost-btn svg {
  width: 13.5px;
  height: 13.5px;
}

.ghost-btn .tiny-ext {
  width: 11px;
  height: 11px;
  color: var(--ink-faint);
}

.ghost-btn:hover {
  border-color: var(--border-strong);
  background: var(--surface-soft);
  color: var(--ink);
}

.ghost-btn.active {
  border-color: var(--brand-border);
  background: var(--brand-soft);
  color: var(--brand);
}

.count-pill {
  padding: 0 5px;
  border-radius: 999px;
  background: rgba(15, 98, 89, 0.14);
  font-size: 11px;
  font-weight: var(--fw-semibold);
}

.primary-btn {
  border: 1px solid var(--ink);
  background: var(--ink);
  color: var(--bg-canvas);
  font-weight: var(--fw-semibold);
}

.primary-btn:hover:not(:disabled) {
  background: var(--ink-secondary);
  border-color: var(--ink-secondary);
}

.primary-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

/* 流式加载细条 */
.stream-progress {
  margin-bottom: 12px;
  padding: 8px 12px;
  background: var(--surface);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-xs);
}

.stream-bar {
  height: 3px;
  border-radius: 999px;
  background: var(--bg-subtle);
  overflow: hidden;
}

.stream-bar-fill {
  height: 100%;
  background: var(--brand);
  transition: width 0.2s ease;
}

.stream-meta {
  margin-top: 6px;
  display: flex;
  justify-content: space-between;
  font-size: var(--text-xs);
  color: var(--ink-muted);
}

/* 提示与异常状态 */
.notice-card {
  padding: 28px 24px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
}

.notice-card.is-error {
  border-color: rgba(200, 30, 30, 0.3);
  background: var(--danger-soft);
}

.notice-card h3 {
  font-size: var(--text-md);
  font-weight: var(--fw-semibold);
  color: var(--ink);
  margin-bottom: 6px;
}

.error-detail {
  font-size: var(--text-xs);
  color: var(--danger);
  word-break: break-all;
}

.error-hint {
  margin-top: 6px;
  font-size: var(--text-sm);
  color: var(--ink-muted);
}

.notice-actions {
  margin-top: 14px;
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

/* 主阅读工作区 */
.workspace-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 292px;
  gap: 16px;
  align-items: start;
}

.workspace-grid.no-sidebar {
  grid-template-columns: minmax(0, 1fr);
}

/* 关键：不设 align-items: center，改用子项 margin: 0 auto，确保放大超过视口时左右横向滚动完整不截断 */
.desk-canvas {
  display: flex;
  flex-direction: column;
  gap: 18px;
  padding: 22px 18px 30px;
  background: var(--bg-desk);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
}

/* 关键：不加 max-width: 100%，尺寸完全由 ResizeObserver 等比计算出的精确 width × height 控制 */
.paper-sheet {
  position: relative;
  flex-shrink: 0;
  margin: 0 auto;
  background: #ffffff;
  border-radius: 2px;
  box-shadow: var(--shadow-sheet);
  overflow: hidden;
}

.sheet-page-tag {
  position: absolute;
  right: 10px;
  bottom: 8px;
  z-index: 6;
  padding: 2px 7px;
  border-radius: 3px;
  background: rgba(15, 23, 42, 0.52);
  color: #ffffff;
  font-size: 11px;
  pointer-events: none;
}

.pdf-filter-defs {
  position: absolute;
  width: 0;
  height: 0;
  overflow: hidden;
  pointer-events: none;
}

.pdf-canvas {
  display: block;
  width: 100%;
  height: 100%;
}

.pdf-canvas.is-enhanced {
  filter: url(#pdf-scan-crisp);
}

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
  background: rgba(15, 98, 89, 0.24);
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
  width: 21px;
  height: 21px;
  border-radius: 999px;
  border: 1.5px solid #ffffff;
  color: #ffffff;
  font-size: 10.5px;
  font-weight: var(--fw-bold);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 6px rgba(15, 23, 42, 0.25);
  cursor: pointer;
}

.note-pin.selected {
  transform: translate(-50%, -50%) scale(1.16);
  box-shadow: 0 0 0 2px var(--ink), 0 4px 10px rgba(15, 23, 42, 0.28);
}

.sheet-skeleton {
  position: absolute;
  inset: 0;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #fafbfc;
  color: var(--ink-faint);
  font-size: var(--text-xs);
}

/* 右侧极简检查器 */
.inspector-aside {
  position: sticky;
  top: calc(var(--topbar-height) + var(--bar-height) + 18px);
  min-width: 0;
}

.inspector-card {
  background: var(--surface);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  max-height: calc(100vh - var(--topbar-height) - var(--bar-height) - 36px);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  box-shadow: var(--shadow-xs);
}

.inspector-tabs {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  border-bottom: 1px solid var(--border-subtle);
  background: var(--surface-soft);
}

.insp-tab {
  position: relative;
  height: 38px;
  border: none;
  background: transparent;
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  color: var(--ink-muted);
  cursor: pointer;
  transition: color 0.14s ease, background-color 0.14s ease;
}

.insp-tab:hover {
  color: var(--ink);
}

.insp-tab.active {
  background: var(--surface);
  color: var(--brand);
  font-weight: var(--fw-semibold);
}

.insp-tab.active::after {
  content: "";
  position: absolute;
  left: 0;
  right: 0;
  bottom: -1px;
  height: 2px;
  background: var(--brand);
}

.insp-body {
  padding: 12px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.insp-empty {
  padding: 22px 10px;
  text-align: center;
  font-size: var(--text-xs);
  line-height: 1.65;
  color: var(--ink-muted);
}

.outline-tree {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.outline-row {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 7px 8px;
  border: none;
  border-radius: 5px;
  background: transparent;
  font-size: var(--text-xs);
  color: var(--ink-secondary);
  text-align: left;
  cursor: pointer;
}

.outline-row:hover,
.outline-row.current {
  background: var(--surface-hover);
  color: var(--brand);
}

.outline-label {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.outline-pg {
  flex-shrink: 0;
  font-size: var(--text-2xs);
  color: var(--ink-faint);
}

.notes-bar {
  display: grid;
  grid-template-columns: 1.2fr 1fr 0.9fr;
  gap: 6px;
}

.line-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 30px;
  padding: 0 8px;
  border: 1px solid var(--border);
  border-radius: 5px;
  background: var(--surface);
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  cursor: pointer;
  transition: border-color 0.14s ease, background-color 0.14s ease;
}

.line-btn:hover:not(:disabled) {
  border-color: var(--border-strong);
  background: var(--surface-soft);
  color: var(--ink);
}

.line-btn.is-danger {
  color: var(--danger);
}

.line-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.note-items {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.note-item {
  padding: 10px;
  border: 1px solid var(--border-subtle);
  border-radius: 6px;
  background: var(--surface-soft);
  cursor: pointer;
  transition: border-color 0.14s ease, background-color 0.14s ease;
}

.note-item.active {
  border-color: var(--brand-border);
  background: var(--brand-soft);
}

.note-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  margin-bottom: 6px;
}

.note-meta {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: var(--text-2xs);
  color: var(--ink-secondary);
}

.note-dot {
  width: 7px;
  height: 7px;
  border-radius: 999px;
}

.del-link {
  border: none;
  background: transparent;
  font-size: var(--text-2xs);
  color: var(--ink-faint);
  cursor: pointer;
}

.del-link:hover {
  color: var(--danger);
}

.note-quote {
  margin-bottom: 6px;
  padding: 5px 8px;
  border-left: 2px solid var(--border-strong);
  background: var(--surface);
  font-size: var(--text-xs);
  line-height: 1.5;
  color: var(--ink-muted);
}

.note-input {
  width: 100%;
  padding: 6px 8px;
  border: 1px solid var(--border);
  border-radius: 5px;
  background: var(--surface);
  font-family: var(--font-sans);
  font-size: var(--text-xs);
  line-height: 1.5;
  color: var(--ink);
  resize: vertical;
}

.pos-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: var(--text-xs);
  color: var(--ink-muted);
}

.pos-head strong {
  color: var(--ink);
  font-weight: var(--fw-semibold);
}

.pos-slider {
  width: 100%;
  accent-color: var(--brand);
}

.pos-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
}

.jump-row {
  display: grid;
  grid-template-columns: 1fr auto auto;
  gap: 6px;
}

.jump-input {
  min-width: 0;
  height: 30px;
  padding: 0 8px;
  border: 1px solid var(--border);
  border-radius: 5px;
  background: var(--surface);
  font-size: var(--text-xs);
  text-align: center;
}

.lazy-badge {
  margin-top: 4px;
  padding: 8px 10px;
  border-radius: 5px;
  background: var(--surface-soft);
  border: 1px solid var(--border-subtle);
  font-size: 11.5px;
  line-height: 1.5;
  color: var(--ink-muted);
}

@media (max-width: 1080px) {
  .workspace-grid {
    grid-template-columns: minmax(0, 1fr);
  }

  .inspector-aside {
    position: static;
    order: -1;
  }

  .inspector-card {
    max-height: 360px;
  }
}

@media (max-width: 680px) {
  .workbench-bar {
    top: var(--topbar-height);
    padding: 6px 8px;
    gap: 6px;
    margin: 0 -8px 8px;
    border-left: none;
    border-right: none;
    border-radius: 0;
  }

  .tools-section {
    width: 100%;
    justify-content: space-between;
  }

  .nav-zoom-section {
    flex: 1;
  }

  .tool-text,
  .shortcut-pop-wrap,
  .hide-xs,
  .fit-btn,
  .btn-label,
  .enhance-label {
    display: none;
  }

  .tool-item {
    height: 28px;
    padding: 0 8px;
  }

  .swatch-dot {
    width: 14px;
    height: 14px;
  }

  .pager-box,
  .zoom-box,
  .ghost-btn,
  .primary-btn {
    height: 28px;
  }

  .pager-input {
    width: 28px;
  }

  .icon-btn {
    width: 25px;
    height: 25px;
  }

  .primary-btn {
    padding: 0 9px;
  }

  .desk-canvas {
    padding: 8px 4px 18px;
    gap: 10px;
  }
}
</style>

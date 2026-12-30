<template>
  <div v-if="doc" class="doc-page">
    <header class="doc-masthead">
      <div class="doc-masthead-inner">
        <div class="masthead-nav">
          <router-link to="/" class="back-btn">
            <svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M8.75 3.25L5 7l3.75 3.75" />
            </svg>
            <span>标准目录</span>
          </router-link>

          <button
            v-if="hasExtendedMeta"
            type="button"
            class="meta-toggle-btn"
            :aria-expanded="showDetails"
            @click="showDetails = !showDetails"
          >
            <span>档案元数据</span>
            <svg
              class="chevron"
              :class="{ open: showDetails }"
              viewBox="0 0 12 12"
              fill="none"
              stroke="currentColor"
              stroke-width="1.5"
              stroke-linecap="round"
              stroke-linejoin="round"
              aria-hidden="true"
            >
              <path d="M3 4.5l3 3 3-3" />
            </svg>
          </button>
        </div>

        <div class="title-row">
          <div class="heading-wrap">
            <span v-if="doc.standardCode" class="doc-code" :class="`cat-${doc.category}`">
              {{ doc.standardCode }}
            </span>
            <h1 class="doc-title">{{ doc.title }}</h1>
            <span v-if="isDeprecated" class="status-badge is-warn">废止</span>
            <span v-else-if="doc.statusLabel" class="status-badge">{{ doc.statusLabel }}</span>
          </div>

          <div class="inline-specs">
            <span>{{ doc.categoryLabel }}</span>
            <span class="dot" aria-hidden="true">·</span>
            <span class="mono">{{ doc.pageCount }} 页</span>
            <template v-if="fileSizeLabel">
              <span class="dot" aria-hidden="true">·</span>
              <span class="mono">{{ fileSizeLabel }}</span>
            </template>
            <template v-if="doc.publishDate || doc.year">
              <span class="dot" aria-hidden="true">·</span>
              <span>发布 <strong class="mono">{{ doc.publishDate || doc.year }}</strong></span>
            </template>
          </div>
        </div>

        <dl v-if="hasExtendedMeta && showDetails" class="meta-drawer">
          <div class="meta-cell">
            <dt>发布日期</dt>
            <dd class="mono">{{ doc.publishDate || '—' }}</dd>
          </div>
          <div class="meta-cell">
            <dt>实施日期</dt>
            <dd class="mono">{{ doc.implementDate || '—' }}</dd>
          </div>
          <div class="meta-cell">
            <dt>标准属性</dt>
            <dd>{{ doc.standardTypeLabel || '—' }}</dd>
          </div>
          <div class="meta-cell">
            <dt>归口工作组</dt>
            <dd>{{ doc.workingGroupLabel || '—' }}</dd>
          </div>
          <div v-if="doc.draftingOrg" class="meta-cell meta-cell-wide">
            <dt>起草单位</dt>
            <dd>{{ doc.draftingOrg }}</dd>
          </div>
          <div v-if="doc.responsibleOrg" class="meta-cell meta-cell-wide">
            <dt>负责单位</dt>
            <dd>{{ doc.responsibleOrg }}</dd>
          </div>
        </dl>
      </div>
    </header>

    <main class="reader-stage">
      <PageViewer
        :key="doc.id"
        :doc="doc"
        :pdf-url="pdfUrl"
        :page-count="doc.pageCount"
      />
    </main>
  </div>

  <div v-else-if="loading" class="state-box">正在加载文献信息…</div>
  <div v-else-if="error" class="state-box is-error">
    <p>{{ error }}</p>
    <router-link to="/" class="state-link">返回首页</router-link>
  </div>
  <div v-else class="state-box">
    <p>未找到该标准文献</p>
    <router-link to="/" class="state-link">返回首页</router-link>
  </div>
</template>

<script setup lang="ts">
import { computed, defineAsyncComponent, ref, watchEffect } from 'vue'
import { useManifest } from '../composables/useManifest'
import { formatFileSize, resolvePdfUrl } from '../utils/s3'

// 异步按需加载 PDF.js 阅读工作台，首屏不阻塞主包
const PageViewer = defineAsyncComponent(() => import('../components/PageViewer.vue'))

const DEFAULT_TITLE = '密码标准文献库 — 中国商用密码国标与行标检索阅读 | bz.gmkit.cn'
const props = defineProps<{ id: string }>()
const { manifest, loading, error } = useManifest()
const showDetails = ref(false)

const doc = computed(() => manifest.value.find((d) => d.id === props.id))
const pdfUrl = computed(() => (doc.value ? resolvePdfUrl(doc.value) : ''))
const fileSizeLabel = computed(() => formatFileSize(doc.value?.fileSize))

const isDeprecated = computed(
  () => doc.value?.category === 'gmt-deprecated' || doc.value?.statusLabel === '废止'
)

watchEffect(() => {
  if (doc.value) {
    const prefix = doc.value.standardCode ? `${doc.value.standardCode} ` : ''
    document.title = `${prefix}${doc.value.title} — 密码标准文献库`
  } else if (!loading.value) {
    document.title = DEFAULT_TITLE
  }
})

const hasExtendedMeta = computed(() => {
  if (!doc.value) return false
  return [
    doc.value.publishDate,
    doc.value.implementDate,
    doc.value.standardTypeLabel,
    doc.value.workingGroupLabel,
    doc.value.draftingOrg,
    doc.value.responsibleOrg,
  ].some(Boolean)
})
</script>

<style scoped>
.doc-page {
  display: flex;
  flex-direction: column;
}

.doc-masthead {
  background: var(--surface);
  border-bottom: 1px solid var(--border-subtle);
}

.doc-masthead-inner {
  max-width: 1380px;
  margin: 0 auto;
  padding: 14px 24px 16px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.masthead-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.back-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  color: var(--ink-muted);
  transition: color 0.14s ease;
}

.back-btn svg {
  width: 13px;
  height: 13px;
}

.back-btn:hover {
  color: var(--brand);
}

.meta-toggle-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  height: 28px;
  padding: 0 10px;
  border: 1px solid var(--border);
  border-radius: 5px;
  background: var(--surface);
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  cursor: pointer;
  transition: border-color 0.14s ease, background-color 0.14s ease;
}

.meta-toggle-btn:hover {
  border-color: var(--border-strong);
  background: var(--surface-soft);
}

.chevron {
  width: 11px;
  height: 11px;
  color: var(--ink-muted);
  transition: transform 0.16s ease;
}

.chevron.open {
  transform: rotate(180deg);
}

.title-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}

.heading-wrap {
  display: flex;
  align-items: baseline;
  gap: 10px;
  flex-wrap: wrap;
  min-width: 0;
}

.doc-code {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: var(--text-sm);
  font-weight: var(--fw-semibold);
  color: var(--brand);
  padding: 2px 8px;
  border-radius: 5px;
  background: var(--brand-soft);
}

.doc-code.cat-gbt {
  color: var(--cat-gbt);
  background: var(--cat-gbt-bg);
}

.doc-code.cat-gmz {
  color: var(--cat-gmz);
  background: var(--cat-gmz-bg);
}

.doc-code.cat-gmy {
  color: var(--cat-gmy);
  background: var(--cat-gmy-bg);
}

.doc-code.cat-gmt-deprecated {
  color: var(--cat-deprecated);
  background: var(--cat-deprecated-bg);
}

.doc-title {
  font-size: var(--text-lg);
  font-weight: var(--fw-semibold);
  letter-spacing: -0.01em;
  line-height: 1.38;
  color: var(--ink);
}

.status-badge {
  padding: 1px 7px;
  border-radius: 4px;
  background: var(--bg-subtle);
  color: var(--ink-secondary);
  font-size: var(--text-2xs);
  font-weight: var(--fw-medium);
}

.status-badge.is-warn {
  background: var(--warn-soft);
  color: var(--warn);
}

.inline-specs {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 7px;
  font-size: var(--text-xs);
  color: var(--ink-muted);
}

.inline-specs strong {
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
}

.dot {
  color: var(--border-strong);
}

.meta-drawer {
  margin-top: 4px;
  padding-top: 12px;
  border-top: 1px solid var(--border-subtle);
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px 20px;
}

.meta-cell {
  min-width: 0;
}

.meta-cell-wide {
  grid-column: span 2;
}

.meta-cell dt {
  font-size: var(--text-2xs);
  font-weight: var(--fw-medium);
  color: var(--ink-faint);
  margin-bottom: 2px;
}

.meta-cell dd {
  font-size: var(--text-xs);
  color: var(--ink-secondary);
  line-height: 1.55;
  word-break: break-word;
}

.reader-stage {
  max-width: 1380px;
  width: 100%;
  margin: 0 auto;
  padding: 16px 24px 56px;
}

.state-box {
  padding: 80px 20px;
  text-align: center;
  font-size: var(--text-base);
  color: var(--ink-muted);
}

.state-box.is-error {
  color: var(--danger);
}

.state-link {
  display: inline-block;
  margin-top: 12px;
  font-size: var(--text-sm);
  font-weight: var(--fw-medium);
  color: var(--brand);
}

.state-link:hover {
  text-decoration: underline;
}

@media (max-width: 900px) {
  .meta-drawer {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 680px) {
  .doc-masthead-inner {
    padding: 10px 14px 12px;
    gap: 8px;
  }

  .doc-title {
    font-size: var(--text-md);
  }

  .meta-drawer {
    grid-template-columns: 1fr;
  }

  .meta-cell-wide {
    grid-column: auto;
  }

  .reader-stage {
    padding: 8px 8px 36px;
  }
}
</style>

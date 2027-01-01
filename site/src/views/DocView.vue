<template>
  <div v-if="doc" class="doc-page">
    <header class="doc-masthead">
      <div class="doc-masthead-inner">
        <div class="masthead-nav">
          <nav class="doc-breadcrumbs" aria-label="面包屑导航">
            <router-link to="/" class="crumb-link">
              <svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M2.2 6.3L7 2.4l4.8 3.9v5.1a.8.8 0 0 1-.8.8H3a.8.8 0 0 1-.8-.8V6.3z" />
              </svg>
              <span>主页导览</span>
            </router-link>
            <span class="crumb-sep" aria-hidden="true">/</span>
            <router-link
              :to="{ path: '/', query: { tab: 'library', cat: doc.category } }"
              class="crumb-link"
            >
              {{ catMeta.shortBadge }}
            </router-link>
            <span class="crumb-sep" aria-hidden="true">/</span>
            <span class="crumb-current mono">{{ doc.standardCode || doc.id }}</span>
          </nav>

          <div class="masthead-actions">
            <router-link
              :to="{ path: '/', query: { tab: 'library', cat: doc.category } }"
              class="back-list-btn"
            >
              <svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M8.75 3.25L5 7l3.75 3.75" />
              </svg>
              <span>返回列表</span>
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
        </div>

        <div class="badge-strip">
          <span class="ui-badge" :class="`tone-${catMeta.tone}`">
            <span class="ui-badge-dot"></span>
            {{ catMeta.shortBadge }}
          </span>
          <span v-if="doc.standardCode" class="doc-code mono" :class="`tone-${catMeta.tone}`">
            {{ doc.standardCode }}
          </span>
          <span v-if="isDeprecated" class="ui-badge tone-amber">
            <span class="ui-badge-dot"></span>
            历史废止
          </span>
          <span v-else class="ui-badge tone-green">
            <span class="ui-badge-dot"></span>
            {{ doc.statusLabel || '现行有效' }}
          </span>
          <span v-if="isLatest2025" class="ui-badge tone-amber">{{ doc.year === '2026' ? '2026 新版' : '2025 新版' }}</span>
          <span v-if="isUpgradedGb && doc.category !== 'gbt'" class="ui-badge tone-blue">已升国标</span>
          <span
            v-for="tag in domainTags"
            :key="tag.label"
            class="ui-badge"
            :class="`tone-${tag.tone}`"
          >
            {{ tag.label }}
          </span>
        </div>

        <div class="title-row">
          <div class="heading-wrap">
            <h1 class="doc-title">{{ doc.title }}</h1>
            <p v-if="doc.titleEn && doc.category !== 'english'" class="doc-title-en">
              {{ doc.titleEn }}
            </p>
          </div>

          <div class="inline-specs">
            <span>{{ catMeta.label }}</span>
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
            <template v-if="doc.implementDate">
              <span class="dot" aria-hidden="true">·</span>
              <span>实施 <strong class="mono">{{ doc.implementDate }}</strong></span>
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
            <dd>{{ doc.standardTypeLabel || catMeta.label }}</dd>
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

  <div v-else-if="loading" class="state-box">正在加载文献档案信息…</div>
  <div v-else-if="error" class="state-box is-error">
    <p>{{ error }}</p>
    <router-link to="/" class="state-link">返回主页导览</router-link>
  </div>
  <div v-else class="state-box">
    <p>未找到该标准文献</p>
    <router-link to="/" class="state-link">返回主页导览</router-link>
  </div>
</template>

<script setup lang="ts">
import { computed, defineAsyncComponent, ref, watchEffect } from 'vue'
import { useManifest } from '../composables/useManifest'
import {
  detectDomainTags,
  getCategoryMeta,
  isDeprecatedDoc,
  isLatest2025Doc,
  isUpgradedToNational,
} from '../utils/docMeta'
import { formatFileSize, resolvePdfUrl } from '../utils/s3'

// 异步按需加载 PDF.js 阅读工作台，首屏不阻塞主包
const PageViewer = defineAsyncComponent(() => import('../components/PageViewer.vue'))

const DEFAULT_TITLE = '密码标准工作台 — 中国商用密码国标与行标导览检索 | bz.gmkit.cn'
const props = defineProps<{ id: string }>()
const { manifest, loading, error } = useManifest()
const showDetails = ref(false)

const doc = computed(() => manifest.value.find((d) => d.id === props.id))
const pdfUrl = computed(() => (doc.value ? resolvePdfUrl(doc.value) : ''))
const fileSizeLabel = computed(() => formatFileSize(doc.value?.fileSize))

const catMeta = computed(() => getCategoryMeta(doc.value?.category || 'gmt'))
const domainTags = computed(() => (doc.value ? detectDomainTags(doc.value, 3) : []))
const isDeprecated = computed(() => (doc.value ? isDeprecatedDoc(doc.value) : false))
const isLatest2025 = computed(() => (doc.value ? isLatest2025Doc(doc.value) : false))
const isUpgradedGb = computed(() => (doc.value ? isUpgradedToNational(doc.value) : false))

watchEffect(() => {
  if (doc.value) {
    const prefix = doc.value.standardCode ? `${doc.value.standardCode} ` : ''
    document.title = `${prefix}${doc.value.title} — 密码标准工作台`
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
  flex-wrap: wrap;
}

.doc-breadcrumbs {
  display: flex;
  align-items: center;
  gap: 7px;
  flex-wrap: wrap;
  font-size: var(--text-xs);
  color: var(--ink-muted);
  min-width: 0;
}

.crumb-link {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-weight: var(--fw-medium);
  color: var(--ink-muted);
  transition: color 0.14s ease;
}

.crumb-link svg {
  width: 13px;
  height: 13px;
}

.crumb-link:hover {
  color: var(--brand);
}

.crumb-sep {
  color: var(--border-strong);
}

.crumb-current {
  color: var(--ink-secondary);
  font-weight: var(--fw-semibold);
}

.masthead-actions {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.back-list-btn,
.meta-toggle-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  height: 28px;
  padding: 0 10px;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: var(--surface);
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  cursor: pointer;
  transition: border-color 0.14s ease, background-color 0.14s ease, color 0.14s ease;
}

.back-list-btn svg {
  width: 13px;
  height: 13px;
}

.back-list-btn:hover,
.meta-toggle-btn:hover {
  border-color: var(--border-strong);
  background: var(--surface-soft);
  color: var(--ink);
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

.badge-strip {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}

.doc-code {
  display: inline-flex;
  align-items: center;
  height: 22px;
  padding: 0 8px;
  border-radius: 6px;
  border: 1px solid transparent;
  font-size: 12px;
  font-weight: var(--fw-semibold);
}

.title-row {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 14px 20px;
  flex-wrap: wrap;
}

.heading-wrap {
  display: flex;
  flex-direction: column;
  gap: 3px;
  min-width: 0;
  flex: 1 1 420px;
}

.doc-title {
  font-size: 20px;
  font-weight: var(--fw-bold);
  letter-spacing: -0.015em;
  line-height: 1.36;
  color: var(--ink);
}

.doc-title-en {
  font-size: var(--text-xs);
  color: var(--ink-muted);
  line-height: 1.45;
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
  font-weight: var(--fw-semibold);
  color: var(--ink-secondary);
}

.dot {
  color: var(--border-strong);
}

.meta-drawer {
  margin-top: 4px;
  padding: 12px 14px;
  background: var(--surface-soft);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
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
    font-size: 16.5px;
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

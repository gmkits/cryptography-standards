<template>
  <div class="doc-view" v-if="doc">
    <header class="doc-header">
      <div class="doc-topbar">
        <router-link to="/" class="back-link">返回列表</router-link>
        <div class="doc-meta">
          <span v-if="doc.standardCode" class="code-badge">{{ doc.standardCode }}</span>
          <span class="category-tag">{{ doc.categoryLabel }}</span>
          <span v-if="doc.year" class="year-tag">{{ doc.year }} 年</span>
          <span v-if="doc.statusLabel" class="status-tag">{{ doc.statusLabel }}</span>
        </div>
      </div>
      <h1 class="doc-title">{{ doc.title }}</h1>
      <div class="doc-info">
        <span>共 {{ doc.pageCount }} 页</span>
        <span v-if="fileSizeLabel">大小 {{ fileSizeLabel }}</span>
        <span>更新于 {{ doc.updatedAt }}</span>
      </div>
      <div v-if="hasExtendedMeta" class="doc-details">
        <div class="detail-item">
          <span class="detail-label">发布日期</span>
          <strong class="detail-value">{{ displayMeta(doc.publishDate) }}</strong>
        </div>
        <div class="detail-item">
          <span class="detail-label">实施日期</span>
          <strong class="detail-value">{{ displayMeta(doc.implementDate) }}</strong>
        </div>
        <div class="detail-item">
          <span class="detail-label">标准属性</span>
          <strong class="detail-value">{{ displayMeta(doc.standardTypeLabel) }}</strong>
        </div>
        <div class="detail-item">
          <span class="detail-label">工作组</span>
          <strong class="detail-value">{{ displayMeta(doc.workingGroupLabel) }}</strong>
        </div>
        <div class="detail-item detail-item-wide">
          <span class="detail-label">起草单位</span>
          <strong class="detail-value">{{ displayMeta(doc.draftingOrg) }}</strong>
        </div>
        <div class="detail-item detail-item-wide">
          <span class="detail-label">负责单位</span>
          <strong class="detail-value">{{ displayMeta(doc.responsibleOrg) }}</strong>
        </div>
      </div>
    </header>

    <section class="doc-body">
      <div class="doc-reader">
        <PageViewer
          :key="doc.id"
          :doc="doc"
          :pdf-url="pdfUrl"
          :page-count="doc.pageCount"
        />
      </div>
    </section>
  </div>

  <div v-else-if="loading" class="status-msg">加载中…</div>
  <div v-else-if="error" class="status-msg error">
    <p>{{ error }}</p>
    <router-link to="/">返回首页</router-link>
  </div>
  <div v-else class="status-msg">
    <p>未找到该文档</p>
    <router-link to="/">返回首页</router-link>
  </div>
</template>

<script setup lang="ts">
import { computed, watchEffect } from 'vue'
import { useManifest } from '../composables/useManifest'
import PageViewer from '../components/PageViewer.vue'
import { formatFileSize, resolvePdfUrl } from '../utils/s3'

const DEFAULT_TITLE = '密码标准文档库 — GB/T 国标与 GM/T 商密行标在线检索 | bz.gmkit.cn'
const props = defineProps<{ id: string }>()
const { manifest, loading, error } = useManifest()

const doc = computed(() =>
  manifest.value.find((d) => d.id === props.id)
)
const pdfUrl = computed(() => (doc.value ? resolvePdfUrl(doc.value) : ''))
const fileSizeLabel = computed(() => formatFileSize(doc.value?.fileSize))

watchEffect(() => {
  if (doc.value) {
    const prefix = doc.value.standardCode ? `${doc.value.standardCode} ` : ''
    document.title = `${prefix}${doc.value.title} — 密码标准文档库`
  } else if (!loading.value) {
    document.title = DEFAULT_TITLE
  }
})

const hasExtendedMeta = computed(() => {
  if (!doc.value) return false
  return [
    doc.value.publishDate,
    doc.value.implementDate,
    doc.value.statusLabel,
    doc.value.standardTypeLabel,
    doc.value.workingGroupLabel,
    doc.value.draftingOrg,
    doc.value.responsibleOrg,
  ].some(Boolean)
})

function displayMeta(value: string) {
  return value || '—'
}
</script>

<style scoped>
.doc-view {
  max-width: 1440px;
  margin: 0 auto;
  padding: 24px 20px 72px;
}

.back-link {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: var(--accent-strong);
  text-decoration: none;
  font-size: 14px;
  font-weight: 700;
  transition: color 0.2s, background-color 0.2s;
  padding: 7px 10px;
  border-radius: 7px;
  background: var(--accent-soft);
}

.back-link::before {
  content: "";
  width: 8px;
  height: 8px;
  border-left: 2px solid currentColor;
  border-bottom: 2px solid currentColor;
  transform: rotate(45deg);
}

.back-link:hover {
  color: var(--accent);
  background: #dff0ec;
}

.doc-header {
  margin-bottom: 24px;
  padding: 22px 24px 24px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--surface);
  box-shadow: var(--shadow-sm);
}

.doc-topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 18px;
}

.doc-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  justify-content: flex-end;
}

.code-badge {
  font-size: 14px;
  font-weight: 750;
  color: var(--accent-strong);
  background: var(--accent-soft);
  padding: 5px 10px;
  border-radius: 6px;
}

.category-tag {
  font-size: 13px;
  font-weight: 650;
  color: var(--text-muted);
  background: var(--surface-soft);
  border: 1px solid var(--border);
  padding: 4px 9px;
  border-radius: 6px;
}

.year-tag {
  font-size: 13px;
  color: var(--text-muted);
}

.status-tag {
  font-size: 12px;
  font-weight: 750;
  color: var(--warn);
  background: var(--warn-soft);
  padding: 5px 9px;
  border-radius: 6px;
}

.doc-title {
  max-width: 980px;
  font-size: clamp(24px, 3vw, 34px);
  font-weight: 760;
  line-height: 1.25;
  color: var(--text);
  margin: 0 0 14px;
}

.doc-info {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
  font-size: 14px;
  color: var(--text-muted);
}

.doc-details {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
  margin-top: 20px;
}

.detail-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
  padding: 12px;
  border: 1px solid var(--border);
  border-radius: 7px;
  background: var(--surface-soft);
}

.detail-item-wide {
  grid-column: span 2;
}

.detail-label {
  font-size: 11px;
  font-weight: 750;
  letter-spacing: 0;
  color: var(--text-subtle);
}

.detail-value {
  font-size: 14px;
  line-height: 1.5;
  color: var(--text);
  word-break: break-word;
}

.doc-body {
  margin-top: 18px;
}

.doc-reader {
  min-width: 0;
}

.status-msg {
  text-align: center;
  padding: 80px 20px;
  font-size: 16px;
  color: var(--text-subtle);
}

.status-msg.error {
  color: var(--danger);
}

.status-msg a {
  color: var(--accent);
  text-decoration: none;
  font-weight: 700;
}

@media (max-width: 1024px) {
  .doc-details {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 768px) {
  .doc-view {
    padding: 16px 12px 60px;
  }

  .doc-header {
    padding: 16px;
  }

  .doc-topbar {
    align-items: flex-start;
    flex-direction: column;
  }

  .doc-meta {
    justify-content: flex-start;
  }

  .doc-title {
    font-size: 20px;
  }

  .doc-details {
    grid-template-columns: 1fr;
  }

  .detail-item-wide {
    grid-column: auto;
  }
}
</style>

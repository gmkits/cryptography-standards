<template>
  <div class="home">
    <section class="masthead">
      <div class="masthead-inner">
        <div class="masthead-top">
          <div class="title-block">
            <h1>中国商用密码标准文献库</h1>
            <p class="subtitle">
              收录 GB/T 国家标准、GM/T 行业标准、指导性文件与研究报告，支持全文检索、原版流式阅读与本地持久化批注。
            </p>
          </div>
          <div v-if="manifest.length" class="stats-inline">
            <span><strong class="mono">{{ manifest.length }}</strong> 份标准</span>
            <span class="dot" aria-hidden="true">·</span>
            <span><strong class="mono">{{ totalPages.toLocaleString() }}</strong> 页原件</span>
            <template v-if="latestUpdatedAt">
              <span class="dot" aria-hidden="true">·</span>
              <span>同步至 <strong class="mono">{{ latestUpdatedAt }}</strong></span>
            </template>
          </div>
        </div>

        <div class="search-block">
          <SearchBar
            v-model="query"
            placeholder="搜索标准编号（如 GM/T 0044、GB/T 39786）、算法名或起草单位…"
            @update:model-value="onQueryChange"
          />
          <div class="quick-row" aria-label="常用检索词">
            <span class="quick-label">常用：</span>
            <button
              v-for="preset in QUICK_PRESETS"
              :key="preset.query"
              type="button"
              :class="['quick-tag', { active: query === preset.query }]"
              @click="applyPreset(preset.query)"
            >
              {{ preset.label }}
            </button>
            <button
              v-if="query"
              type="button"
              class="quick-clear"
              @click="applyPreset('')"
            >
              重置
            </button>
          </div>
        </div>
      </div>
    </section>

    <main class="main-container">
      <div class="filter-toolbar">
        <CategoryFilter
          v-model="activeCategory"
          :docs="matchedDocs"
        />

        <div class="controls-bar">
          <div class="result-summary">
            <span class="mono count-num">{{ filteredDocs.length }}</span>
            <span>份文献</span>
            <span v-if="query.trim()" class="match-query">· “{{ query.trim() }}”</span>
          </div>

          <div class="right-controls">
            <div class="select-wrap">
              <select v-model="sortBy" class="sort-select" aria-label="排序方式">
                <option v-if="query.trim()" value="default">按相关度</option>
                <option :value="query.trim() ? 'code' : 'default'">按标准编号</option>
                <option value="year-desc">年份 新 → 旧</option>
                <option value="year-asc">年份 旧 → 新</option>
                <option value="pages">页数 多 → 少</option>
              </select>
              <svg class="select-chevron" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M3 4.5l3 3 3-3" />
              </svg>
            </div>

            <div class="view-switch" role="tablist" aria-label="视图切换">
              <button
                type="button"
                :class="['switch-btn', { active: viewMode === 'card' }]"
                :aria-pressed="viewMode === 'card'"
                title="封面网格"
                @click="viewMode = 'card'"
              >
                <svg viewBox="0 0 15 15" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true">
                  <rect x="1.8" y="1.8" width="4.6" height="4.6" rx="1" />
                  <rect x="8.6" y="1.8" width="4.6" height="4.6" rx="1" />
                  <rect x="1.8" y="8.6" width="4.6" height="4.6" rx="1" />
                  <rect x="8.6" y="8.6" width="4.6" height="4.6" rx="1" />
                </svg>
                <span>封面</span>
              </button>
              <button
                type="button"
                :class="['switch-btn', { active: viewMode === 'list' }]"
                :aria-pressed="viewMode === 'list'"
                title="紧凑列表"
                @click="viewMode = 'list'"
              >
                <svg viewBox="0 0 15 15" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" aria-hidden="true">
                  <path d="M2.2 3.8h10.6M2.2 7.5h10.6M2.2 11.2h10.6" />
                </svg>
                <span>列表</span>
              </button>
            </div>
          </div>
        </div>
      </div>

      <div v-if="loading" class="empty-state">正在加载标准索引…</div>
      <div v-else-if="error" class="empty-state is-error">{{ error }}</div>
      <div v-else-if="filteredDocs.length === 0" class="empty-state">
        未找到匹配的标准文献
      </div>

      <div v-else-if="viewMode === 'card'" class="card-grid">
        <DocCard
          v-for="doc in filteredDocs"
          :key="doc.id"
          :doc="doc"
        />
      </div>

      <div v-else class="ledger-table">
        <div class="ledger-head" aria-hidden="true">
          <span>标准编号</span>
          <span>标准名称</span>
          <span>分类</span>
          <span class="align-right">年份</span>
          <span class="align-right">页数</span>
        </div>
        <DocListItem
          v-for="doc in filteredDocs"
          :key="doc.id"
          :doc="doc"
        />
      </div>

      <!-- 极简关联生态栏 -->
      <section class="eco-strip" aria-label="配套工程实现与技术站点">
        <a
          v-for="site in ECOSYSTEM_SITES"
          :key="site.domain"
          :href="site.href"
          target="_blank"
          rel="noopener noreferrer"
          class="eco-item"
        >
          <div class="eco-item-head">
            <span class="eco-item-name">{{ site.name }}</span>
            <span class="eco-item-host">{{ site.domain }} ↗</span>
          </div>
          <p class="eco-item-desc">{{ site.desc }}</p>
        </a>
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import SearchBar from '../components/SearchBar.vue'
import CategoryFilter from '../components/CategoryFilter.vue'
import DocCard from '../components/DocCard.vue'
import DocListItem from '../components/DocListItem.vue'
import { useManifest } from '../composables/useManifest'
import { useSearch } from '../composables/useSearch'
import type { DocEntry } from '../types'

const QUICK_PRESETS = [
  { label: 'SM2', query: 'SM2' },
  { label: 'SM3', query: 'SM3' },
  { label: 'SM4', query: 'SM4' },
  { label: 'SM9', query: 'SM9' },
  { label: '祖冲之 ZUC', query: '祖冲之' },
  { label: 'GM/T 0009', query: '0009' },
  { label: 'GM/T 0018', query: '0018' },
  { label: 'GB/T 39786 密评', query: '39786' },
  { label: '2025 新版', query: '2025' },
]

const ECOSYSTEM_SITES = [
  {
    name: 'GMKit 国密双栈工具库',
    domain: 'gmkit.cn',
    href: 'https://gmkit.cn',
    desc: '本库标准对应的 Java 与 TypeScript 多语言实现、共享测试向量与参数手册。',
  },
  {
    name: '尺素工作台 & API',
    domain: 'api.oldletter.cn',
    href: 'https://api.oldletter.cn',
    desc: '国标数据与算法服务平台，集成保结构脱敏、空间大地测量与 Streamable HTTP MCP。',
  },
  {
    name: '沐木技术博客',
    domain: 'oldletter.cn',
    href: 'https://oldletter.cn',
    desc: '涵盖可证明安全、国密双证书与数字信封、商密密评改造的工程架构专栏。',
  },
]

const route = useRoute()
const router = useRouter()
const { manifest, loading, error } = useManifest()
const { search, loadIndex } = useSearch()

const query = ref('')
const activeCategory = ref('all')
const sortBy = ref<'default' | 'code' | 'year-desc' | 'year-asc' | 'pages'>('default')
const viewMode = ref<'card' | 'list'>('card')

onMounted(() => {
  document.title = '密码标准文献库 — 中国商用密码国标与行标检索阅读 | bz.gmkit.cn'
  const q = typeof route.query.q === 'string' ? route.query.q.trim() : ''
  if (q) {
    query.value = q
    loadIndex()
  }
})

function syncRouteQuery(nextQuery: string) {
  const trimmed = nextQuery.trim()
  const currentQ = typeof route.query.q === 'string' ? route.query.q : ''
  if (trimmed) {
    if (currentQ !== trimmed) {
      router.replace({ query: { ...route.query, q: trimmed } })
    }
  } else if ('q' in route.query) {
    const next = { ...route.query }
    delete next.q
    router.replace({ query: next })
  }
}

function applyPreset(nextQuery: string) {
  activeCategory.value = 'all'
  sortBy.value = 'default'
  query.value = nextQuery
  if (nextQuery.trim()) {
    loadIndex()
  }
  syncRouteQuery(nextQuery)
}

function compareByCode(a: DocEntry, b: DocEntry): number {
  const aHasCode = a.standardCode ? 0 : 1
  const bHasCode = b.standardCode ? 0 : 1
  if (aHasCode !== bHasCode) return aHasCode - bHasCode
  if (a.standardCode && b.standardCode) {
    const cmp = a.standardCode.localeCompare(b.standardCode, 'zh-CN', {
      numeric: true,
      sensitivity: 'base',
    })
    if (cmp !== 0) return cmp
  }
  return a.title.localeCompare(b.title, 'zh-CN', { numeric: true, sensitivity: 'base' })
}

const totalPages = computed(() =>
  manifest.value.reduce((sum, doc) => sum + (doc.pageCount || 0), 0)
)

const latestUpdatedAt = computed(() => {
  const dates = manifest.value
    .map((doc) => doc.updatedAt)
    .filter(Boolean)
    .sort()
  return dates.at(-1) ?? ''
})

const matchedDocs = computed<DocEntry[]>(() => {
  const trimmed = query.value.trim()
  return trimmed ? search(trimmed, manifest.value) : manifest.value
})

const filteredDocs = computed(() => {
  const hasQuery = Boolean(query.value.trim())
  const base =
    activeCategory.value === 'all'
      ? [...matchedDocs.value]
      : matchedDocs.value.filter((d) => d.category === activeCategory.value)

  if (hasQuery && sortBy.value === 'default') {
    return base
  }

  base.sort((a, b) => {
    switch (sortBy.value) {
      case 'year-desc': {
        if (!a.year && b.year) return 1
        if (a.year && !b.year) return -1
        if (a.year !== b.year) return b.year.localeCompare(a.year)
        return compareByCode(a, b)
      }
      case 'year-asc': {
        if (!a.year && b.year) return 1
        if (a.year && !b.year) return -1
        if (a.year !== b.year) return a.year.localeCompare(b.year)
        return compareByCode(a, b)
      }
      case 'pages':
        return b.pageCount - a.pageCount || compareByCode(a, b)
      case 'code':
      default:
        return compareByCode(a, b)
    }
  })

  return base
})

function onQueryChange(val: string) {
  if (val.trim()) {
    loadIndex()
  }
  syncRouteQuery(val)
}

watch(query, (val) => {
  if (!val.trim() && sortBy.value === 'code') {
    sortBy.value = 'default'
  }
  if (
    activeCategory.value !== 'all' &&
    matchedDocs.value.length > 0 &&
    !matchedDocs.value.some((d) => d.category === activeCategory.value)
  ) {
    activeCategory.value = 'all'
  }
})
</script>

<style scoped>
.masthead {
  background: var(--surface);
  border-bottom: 1px solid var(--border-subtle);
}

.masthead-inner {
  max-width: 1380px;
  margin: 0 auto;
  padding: 28px 24px 22px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.masthead-top {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  flex-wrap: wrap;
}

.title-block h1 {
  font-size: var(--text-xl);
  font-weight: var(--fw-semibold);
  letter-spacing: -0.015em;
  line-height: 1.3;
  color: var(--ink);
}

.subtitle {
  margin-top: 4px;
  font-size: var(--text-sm);
  color: var(--ink-muted);
}

.stats-inline {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: var(--text-xs);
  color: var(--ink-muted);
  white-space: nowrap;
}

.stats-inline strong {
  font-weight: var(--fw-semibold);
  color: var(--ink);
}

.dot {
  color: var(--border-strong);
}

.search-block {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.quick-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
}

.quick-label {
  font-size: var(--text-xs);
  color: var(--ink-faint);
}

.quick-tag {
  height: 24px;
  padding: 0 9px;
  border: 1px solid var(--border-subtle);
  border-radius: 4px;
  background: var(--surface-soft);
  font-family: var(--font-sans);
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  cursor: pointer;
  transition: border-color 0.14s ease, background-color 0.14s ease, color 0.14s ease;
}

.quick-tag:hover {
  border-color: var(--border-strong);
  background: var(--surface);
  color: var(--ink);
}

.quick-tag.active {
  border-color: var(--brand);
  background: var(--brand);
  color: #ffffff;
}

.quick-clear {
  height: 24px;
  padding: 0 8px;
  border: none;
  background: transparent;
  font-size: var(--text-xs);
  color: var(--ink-muted);
  cursor: pointer;
}

.quick-clear:hover {
  color: var(--ink);
  text-decoration: underline;
}

.main-container {
  max-width: 1380px;
  margin: 0 auto;
  padding: 12px 24px 56px;
}

.filter-toolbar {
  margin-bottom: 18px;
}

.controls-bar {
  margin-top: 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

.result-summary {
  display: flex;
  align-items: baseline;
  gap: 5px;
  font-size: var(--text-sm);
  color: var(--ink-muted);
}

.count-num {
  font-weight: var(--fw-semibold);
  color: var(--ink);
}

.match-query {
  color: var(--ink-faint);
}

.right-controls {
  display: flex;
  align-items: center;
  gap: 8px;
}

.select-wrap {
  position: relative;
  display: inline-flex;
  align-items: center;
}

.sort-select {
  appearance: none;
  -webkit-appearance: none;
  height: 32px;
  padding: 0 28px 0 10px;
  border: 1px solid var(--border);
  border-radius: var(--radius-xs);
  background: var(--surface);
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  cursor: pointer;
  transition: border-color 0.14s ease;
}

.sort-select:hover {
  border-color: var(--border-strong);
}

.select-chevron {
  position: absolute;
  right: 8px;
  width: 12px;
  height: 12px;
  color: var(--ink-muted);
  pointer-events: none;
}

.view-switch {
  display: inline-flex;
  padding: 2px;
  border: 1px solid var(--border);
  border-radius: var(--radius-xs);
  background: var(--surface);
}

.switch-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  height: 26px;
  padding: 0 9px;
  border: none;
  border-radius: 3px;
  background: transparent;
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  color: var(--ink-muted);
  cursor: pointer;
  transition: background-color 0.14s ease, color 0.14s ease;
}

.switch-btn svg {
  width: 13px;
  height: 13px;
}

.switch-btn:hover {
  color: var(--ink);
}

.switch-btn.active {
  background: var(--bg-subtle);
  color: var(--ink);
  font-weight: var(--fw-semibold);
}

.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(224px, 1fr));
  gap: 18px;
}

.ledger-table {
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--surface);
  overflow: hidden;
}

.ledger-head {
  display: grid;
  grid-template-columns: 184px minmax(0, 1fr) 112px 68px 72px;
  gap: 16px;
  padding: 9px 16px;
  background: var(--surface-soft);
  border-bottom: 1px solid var(--border-subtle);
  font-size: var(--text-2xs);
  font-weight: var(--fw-semibold);
  color: var(--ink-faint);
}

.align-right {
  text-align: right;
}

.empty-state {
  padding: 64px 20px;
  text-align: center;
  font-size: var(--text-base);
  color: var(--ink-muted);
}

.empty-state.is-error {
  color: var(--danger);
}

.eco-strip {
  margin-top: 48px;
  padding-top: 24px;
  border-top: 1px solid var(--border-subtle);
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

.eco-item {
  padding: 14px 16px;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--surface);
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

.eco-item:hover {
  border-color: var(--border-strong);
  box-shadow: var(--shadow-sm);
}

.eco-item-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 5px;
}

.eco-item-name {
  font-size: var(--text-sm);
  font-weight: var(--fw-semibold);
  color: var(--ink);
}

.eco-item:hover .eco-item-name {
  color: var(--brand);
}

.eco-item-host {
  font-family: var(--font-mono);
  font-size: var(--text-2xs);
  color: var(--ink-faint);
}

.eco-item-desc {
  font-size: var(--text-xs);
  line-height: 1.55;
  color: var(--ink-muted);
}

@media (max-width: 860px) {
  .eco-strip {
    grid-template-columns: 1fr;
  }

  .ledger-head {
    display: none;
  }
}

@media (max-width: 640px) {
  .masthead-inner {
    padding: 20px 16px 16px;
  }

  .stats-inline {
    white-space: normal;
    flex-wrap: wrap;
  }

  .main-container {
    padding: 10px 16px 40px;
  }

  .card-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
  }
}
</style>

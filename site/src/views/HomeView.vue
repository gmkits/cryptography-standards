<template>
  <div class="home">
    <header class="hero">
      <div class="hero-inner">
        <div class="hero-copy">
          <div class="eyebrow-row">
            <span class="eyebrow">COMMERCIAL CRYPTOGRAPHY STANDARDS</span>
            <span class="eyebrow-pill">GB/T · GM/T · GM/Z · GM/Y</span>
          </div>
          <h1>密码标准文档库</h1>
          <p class="subtitle">
            收录中国商用密码国家标准、现行与历史行业标准、指导性文件及研究报告，支持全文检索、S3 原版流式阅读与站内持久化批注导出。
          </p>
          <div class="quick-tags" aria-label="常用算法与标准速查">
            <span class="quick-tags-label">速查：</span>
            <button
              v-for="preset in QUICK_PRESETS"
              :key="preset.query"
              type="button"
              :class="['quick-chip', { active: query === preset.query }]"
              @click="applyPreset(preset.query)"
            >
              {{ preset.label }}
            </button>
            <button
              v-if="query"
              type="button"
              class="quick-chip quick-chip-reset"
              @click="applyPreset('')"
            >
              清空筛选
            </button>
          </div>
        </div>

        <div class="hero-panel">
          <SearchBar
            v-model="query"
            placeholder="搜索标准编号（如 GM/T 0003、GB/T 39786）、算法名或关键词…"
            @update:model-value="onQueryChange"
          />
          <div class="hero-stats">
            <span><strong>{{ manifest.length }}</strong> 份标准全文</span>
            <span><strong>{{ totalPages }}</strong> 页原版 PDF（支持批注）</span>
            <span v-if="latestUpdatedAt">更新于 {{ latestUpdatedAt }}</span>
          </div>
        </div>
      </div>
    </header>

    <main class="main-content">
      <CategoryFilter
        v-model="activeCategory"
        :docs="matchedDocs"
      />

      <div class="sort-bar">
        <div>
          <span class="result-count">{{ filteredDocs.length }} 份文档</span>
          <span v-if="query.trim()" class="query-hint">匹配 “{{ query.trim() }}”</span>
        </div>
        <div class="toolbar-controls">
          <div class="view-toggle" role="tablist" aria-label="文档视图模式">
            <button
              type="button"
              :class="['view-toggle-btn', { active: viewMode === 'card' }]"
              :aria-pressed="viewMode === 'card'"
              @click="viewMode = 'card'"
            >
              卡片
            </button>
            <button
              type="button"
              :class="['view-toggle-btn', { active: viewMode === 'list' }]"
              :aria-pressed="viewMode === 'list'"
              @click="viewMode = 'list'"
            >
              列表
            </button>
          </div>

          <select v-model="sortBy" class="sort-select" aria-label="排序方式">
            <option v-if="query.trim()" value="default">按相关度排序</option>
            <option :value="query.trim() ? 'code' : 'default'">按编号排序</option>
            <option value="year-desc">按年份（新→旧）</option>
            <option value="year-asc">按年份（旧→新）</option>
            <option value="pages">按页数排序</option>
          </select>
        </div>
      </div>

      <div v-if="loading" class="status-msg">加载中…</div>
      <div v-else-if="error" class="status-msg error">{{ error }}</div>
      <div v-else-if="filteredDocs.length === 0" class="status-msg">
        没有找到匹配的文档
      </div>

      <div v-if="filteredDocs.length > 0 && viewMode === 'card'" class="card-grid">
        <DocCard
          v-for="doc in filteredDocs"
          :key="doc.id"
          :doc="doc"
        />
      </div>

      <div v-else-if="filteredDocs.length > 0" class="list-view">
        <DocListItem
          v-for="doc in filteredDocs"
          :key="doc.id"
          :doc="doc"
        />
      </div>

      <!-- 关联站点与密码工程矩阵 -->
      <section class="ecosystem-section" aria-labelledby="eco-title">
        <div class="ecosystem-head">
          <div>
            <h2 id="eco-title">关联站点与工程实现生态</h2>
            <p>查阅标准条文后，可直接前往配套多语言国密库、在线数据网关或架构专栏核对工程实现</p>
          </div>
          <a
            href="https://github.com/gmkits"
            target="_blank"
            rel="noopener noreferrer"
            class="ecosystem-more"
          >
            GitHub @gmkits ↗
          </a>
        </div>

        <div class="ecosystem-grid">
          <article
            v-for="site in ECOSYSTEM_SITES"
            :key="site.domain"
            class="eco-card"
          >
            <div class="eco-card-body">
              <div class="eco-card-top">
                <div class="eco-title-group">
                  <a :href="site.href" target="_blank" rel="noopener noreferrer" class="eco-name">
                    {{ site.name }} <span aria-hidden="true">↗</span>
                  </a>
                  <span class="eco-domain">{{ site.domain }}</span>
                </div>
                <span class="eco-badge">{{ site.badge }}</span>
              </div>
              <p class="eco-desc">{{ site.desc }}</p>
            </div>
            <div class="eco-links">
              <a
                v-for="item in site.links"
                :key="item.label"
                :href="item.href"
                target="_blank"
                rel="noopener noreferrer"
                class="eco-pill"
              >
                {{ item.label }} ↗
              </a>
            </div>
          </article>
        </div>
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
  { label: 'GM/T 0018 SDF', query: '0018' },
  { label: 'GB/T 39786 密评', query: '39786' },
]

const ECOSYSTEM_SITES = [
  {
    name: 'GMKit 国密双栈工具库',
    domain: 'gmkit.cn',
    href: 'https://gmkit.cn',
    badge: 'Java & TypeScript',
    desc: '对应本库标准的 Java (cn.gmkit / gmkit-sm9) 与 TypeScript (gmkitx) 多语言实现，内置跨语言共享测试向量与参数手册。',
    links: [
      { label: '5 分钟入门', href: 'https://gmkit.cn/guide/' },
      { label: 'Java 手册', href: 'https://gmkit.cn/manual/java/' },
      { label: 'TS 手册', href: 'https://gmkit.cn/manual/typescript/' },
      { label: '跨语言协议', href: 'https://gmkit.cn/manual/interoperability.html' },
    ],
  },
  {
    name: '尺素工作台 · 尺素 API',
    domain: 'api.oldletter.cn',
    href: 'https://api.oldletter.cn',
    badge: 'REST & MCP 平台',
    desc: '离线可控的国标数据与算法服务平台，集成保结构可逆脱敏、空间大地测量、法定调休日历、证照质检与 Streamable HTTP MCP。',
    links: [
      { label: '打开尺素工作台', href: 'https://api.oldletter.cn' },
      { label: 'API 调试与 MCP', href: 'https://api.oldletter.cn/explorer' },
      { label: '离线引擎源码', href: 'https://github.com/gmkits/api-assets' },
    ],
  },
  {
    name: '沐木技术博客',
    domain: 'oldletter.cn',
    href: 'https://oldletter.cn',
    badge: '15 专栏 · 66 篇',
    desc: '涵盖密码学可证明安全、国密双证书与数字信封、商密密评改造、分布式数据同步及 JVM 运行时的深度架构手记。',
    links: [
      { label: '国密工程实战专栏', href: 'https://oldletter.cn/series/%E5%9B%BD%E5%AF%86%E5%B7%A5%E7%A8%8B%E5%AE%9E%E6%88%98/' },
      { label: '密码学体系专栏', href: 'https://oldletter.cn/series/%E5%AF%86%E7%A0%81%E5%AD%A6%E4%BD%93%E7%B3%BB/' },
      { label: '全部技术专栏', href: 'https://oldletter.cn/series/' },
    ],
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
  document.title = '密码标准文档库 — GB/T 国标与 GM/T 商密行标在线检索 | bz.gmkit.cn'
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

// 搜索匹配结果（供分类计数与列表筛选共享）
const matchedDocs = computed<DocEntry[]>(() => {
  const trimmed = query.value.trim()
  return trimmed ? search(trimmed, manifest.value) : manifest.value
})

// 搜索结果 → 分类筛选 → 排序
const filteredDocs = computed(() => {
  const hasQuery = Boolean(query.value.trim())
  const base =
    activeCategory.value === 'all'
      ? [...matchedDocs.value]
      : matchedDocs.value.filter((d) => d.category === activeCategory.value)

  // 有搜索词且使用默认排序时，保留 MiniSearch 相关度排序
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
.home {
  min-height: calc(100vh - 120px);
}

.hero {
  border-bottom: 1px solid var(--border);
  background:
    radial-gradient(720px 240px at 8% 0%, rgba(15, 118, 110, 0.065), transparent 70%),
    var(--surface);
}

.hero-inner {
  max-width: 1240px;
  margin: 0 auto;
  padding: 32px 20px 26px;
  display: grid;
  grid-template-columns: minmax(0, 1.05fr) minmax(360px, 0.95fr);
  gap: 32px;
  align-items: end;
}

.hero-copy {
  min-width: 0;
}

.eyebrow-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
  flex-wrap: wrap;
}

.eyebrow {
  font-size: 11.5px;
  font-weight: 700;
  letter-spacing: 0.05em;
  color: var(--accent);
}

.eyebrow-pill {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 11px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--accent-soft);
  color: var(--accent-strong);
}

.hero h1 {
  font-size: clamp(28px, 3.6vw, 42px);
  font-weight: 760;
  line-height: 1.14;
  color: var(--text);
  margin: 0 0 10px;
}

.subtitle {
  max-width: 580px;
  font-size: 15px;
  line-height: 1.65;
  color: var(--text-muted);
  margin: 0;
}

.quick-tags {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 14px;
}

.quick-tags-label {
  font-size: 12.5px;
  font-weight: 600;
  color: var(--text-subtle);
}

.quick-chip {
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--surface-soft);
  color: var(--text-muted);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.15s ease;
}

.quick-chip:hover {
  border-color: var(--accent);
  color: var(--accent);
  background: var(--accent-soft);
}

.quick-chip.active {
  background: var(--accent);
  border-color: var(--accent);
  color: #ffffff;
}

.quick-chip-reset {
  border-style: dashed;
  color: var(--text-subtle);
}

.hero-panel {
  min-width: 0;
}

.hero-stats {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 14px;
  flex-wrap: wrap;
  margin-top: 12px;
  font-size: 13px;
  color: var(--text-muted);
}

.hero-stats strong {
  font-weight: 700;
  color: var(--text);
}

.hero-stats span {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}

.hero-stats span::before {
  content: "";
  width: 6px;
  height: 6px;
  border-radius: 999px;
  background: var(--accent);
  opacity: 0.5;
}

.main-content {
  max-width: 1240px;
  margin: 0 auto;
  padding: 22px 20px 56px;
}

.sort-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin: 20px 0 16px;
  font-size: 14px;
  color: var(--text-muted);
}

.toolbar-controls {
  display: flex;
  align-items: center;
  gap: 10px;
}

.view-toggle {
  display: inline-flex;
  padding: 2px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--surface);
  box-shadow: var(--shadow-sm);
}

.view-toggle-btn {
  border: none;
  background: transparent;
  color: var(--text-muted);
  padding: 7px 12px;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 650;
  cursor: pointer;
  transition: background-color 0.2s, color 0.2s;
}

.view-toggle-btn.active {
  background: var(--accent);
  color: white;
}

.sort-select {
  height: 36px;
  padding: 0 34px 0 12px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  font-size: 13px;
  color: var(--text);
  background: var(--surface);
  cursor: pointer;
  box-shadow: var(--shadow-sm);
}

.result-count {
  font-weight: 700;
  color: var(--text);
}

.query-hint {
  margin-left: 10px;
  color: var(--text-subtle);
}

.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(218px, 1fr));
  gap: 16px;
}

.list-view {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.status-msg {
  text-align: center;
  padding: 60px 20px;
  font-size: 16px;
  color: var(--text-subtle);
}

.status-msg.error {
  color: var(--danger);
}

/* 关联站点矩阵 */
.ecosystem-section {
  margin-top: 48px;
  padding-top: 28px;
  border-top: 1px solid var(--border);
}

.ecosystem-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.ecosystem-head h2 {
  font-size: 17px;
  font-weight: 700;
  color: var(--text);
  margin: 0;
}

.ecosystem-head p {
  margin: 4px 0 0;
  font-size: 13px;
  color: var(--text-muted);
}

.ecosystem-more {
  font-size: 13px;
  font-weight: 650;
  color: var(--accent);
}

.ecosystem-more:hover {
  text-decoration: underline;
}

.ecosystem-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

.eco-card {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 18px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-top: 3px solid var(--accent);
  border-radius: 12px;
  box-shadow: var(--shadow-sm);
  transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
}

.eco-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
  border-color: var(--border-strong);
  border-top-color: var(--accent);
}

.eco-card-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
}

.eco-title-group {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.eco-name {
  font-size: 15px;
  font-weight: 700;
  color: var(--text);
}

.eco-name:hover {
  color: var(--accent);
}

.eco-domain {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 12px;
  color: var(--accent);
}

.eco-badge {
  font-size: 11px;
  font-weight: 650;
  padding: 2px 8px;
  border-radius: 6px;
  background: var(--surface-soft);
  border: 1px solid var(--border);
  color: var(--text-muted);
  white-space: nowrap;
}

.eco-desc {
  margin: 10px 0 14px;
  font-size: 13px;
  line-height: 1.65;
  color: var(--text-muted);
}

.eco-links {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  padding-top: 12px;
  border-top: 1px dashed var(--border);
}

.eco-pill {
  font-size: 12px;
  font-weight: 600;
  padding: 4px 9px;
  border-radius: 6px;
  background: var(--surface-soft);
  border: 1px solid var(--border);
  color: var(--text-muted);
  transition: all 0.15s ease;
}

.eco-pill:hover {
  background: var(--accent-soft);
  border-color: var(--accent);
  color: var(--accent-strong);
}

@media (max-width: 920px) {
  .ecosystem-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .hero-inner {
    grid-template-columns: 1fr;
    gap: 18px;
    padding: 24px 16px 20px;
  }

  .hero h1 {
    font-size: 28px;
  }

  .hero-stats {
    justify-content: flex-start;
  }

  .main-content {
    padding: 16px 14px 40px;
  }

  .sort-bar {
    flex-direction: column;
    align-items: stretch;
  }

  .toolbar-controls {
    justify-content: space-between;
    flex-wrap: wrap;
  }

  .card-grid {
    grid-template-columns: repeat(auto-fill, minmax(164px, 1fr));
    gap: 12px;
  }

  .view-toggle,
  .view-toggle-btn,
  .sort-select {
    flex: 1;
  }
}
</style>

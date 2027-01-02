<template>
  <div class="portal content-width" :class="{ home: activeTab === 'overview' }">
    <div v-if="loading" class="notice" role="status">正在加载标准目录…</div>
    <div v-else-if="error" class="notice" role="alert">{{ error }}</div>

    <template v-else-if="activeTab === 'overview'">
      <section class="intro">
        <div class="intro-text">
          <h1>商用密码标准文献库</h1>
          <p>收录 <span>{{ manifest.length }}</span> 份标准与技术资料，共 <span>{{ totalPages.toLocaleString() }}</span> 页</p>
          <SearchBar :suggestions="manifest" />
          <nav class="popular" aria-label="常用检索">
            <span>常用检索</span>
            <router-link
              v-for="item in QUICK_PRESETS.slice(0, 6)" :key="item.query"
              aria-current-value="false" :to="{ path: '/', query: { q: item.query } }"
            >{{ item.label }}</router-link>
          </nav>
        </div>
        <HomePromotion />
      </section>

      <section v-if="workspacePreviewList.length" class="continue">
        <div class="section-heading">
          <h2>继续阅读</h2>
          <router-link aria-current-value="false" to="/?tab=workspace" class="more">阅读与批注 →</router-link>
        </div>
        <DocResults :docs="workspacePreviewList" compact />
      </section>

      <div class="catalog">
        <section v-if="latestDocs.length" class="releases">
          <div class="section-heading">
            <h2>最新发布</h2>
            <router-link aria-current-value="false" class="more" to="/?tab=latest">查看全部 <span aria-hidden="true">→</span></router-link>
          </div>
          <router-link v-for="doc in latestDocs.slice(0, 6)" :key="doc.id"
            :to="{ name: 'doc', params: { id: doc.id } }" class="release">
            <div>
              <h3>{{ doc.title }}</h3>
              <p><span class="mono">{{ doc.standardCode }}</span><span>{{ doc.pageCount }} 页</span></p>
            </div>
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7" /></svg>
          </router-link>
        </section>

        <section class="topics">
          <div class="section-heading">
            <h2>专题导读</h2>
          </div>
          <router-link
            aria-current-value="false" v-for="(topic, index) in CRYPTO_TOPICS" :key="topic.id" class="topic"
            :to="{ path: '/', query: { tab: 'topics', topic: topic.id } }"
          >
            <span class="number" aria-hidden="true">{{ String(index + 1).padStart(2, '0') }}</span>
            <div>
              <h3>{{ topic.shortLabel }}</h3>
              <p>{{ topic.subtitle }}</p>
            </div>
          </router-link>
        </section>
      </div>

      <section class="instructions">
        <h2>使用与选型指南</h2>
        <details open>
          <summary>国产 SM 系列算法与国际主流算法如何选型？</summary>
          <p>SM 系列（SM2、SM3、SM4、SM9 等）虽为国产自主商用密码标准，但相较国际主流算法（如 AES、SHA-256、Curve25519 / P-256）在算法本身上并无明显优势，主要服务于国内信创、安可（安全可靠）及商密合规（密评）领域；在无强制国密合规要求的通用场景下，国际主流算法依托主流 CPU 原生指令集（如 AES-NI、SHA-NI、ARM Crypto 扩展）通常具备更好的硬件加速效果与通用生态支持。</p>
        </details>
        <details>
          <summary>如何区分 GB/T、GM/T、GM/Z 和 GM/Y 及本库收录边界？</summary>
          <p>GB/T 是推荐性国家标准，GM/T 是密码行业标准，GM/Z 为指导性技术文件，GM/Y 为研究报告（含右上角 <router-link aria-current-value="false" to="/?q=5001">GM/Y 5001《密码标准使用指南》</router-link>）。本库聚焦密标委与网安标委（SAC/TC260）密码核心标准，暂不跨标委会扩展垂直行业规范；左侧历史归档单独列出了废止国标与行标，便于对照旧版条文。</p>
        </details>
        <details>
          <summary>查找算法标准和密评要求，从哪份文件开始？</summary>
          <p>以 SM2 为例，可从 <router-link aria-current-value="false" to="/?q=0009">GM/T 0009</router-link> 使用规范与 <router-link aria-current-value="false" to="/?q=35275">GB/T 35275-2026</router-link> 消息格式入手，对照 <router-link aria-current-value="false" to="/?q=32918">GB/T 32918</router-link> 系列。查阅密码应用要求和测评要求，可分别检索 <router-link aria-current-value="false" to="/?q=39786">GB/T 39786</router-link> 和 <router-link aria-current-value="false" to="/?q=0115">GM/T 0115</router-link>。</p>
        </details>
        <details>
          <summary>多级章节目录、阅读记录和批注保存在哪里？</summary>
          <p>全库 {{ manifest.length }} 份 PDF 均已无损内嵌多级章节书签（在线阅读与下载后本地阅读器通用）。阅读进度、高亮、框选、画笔和便签都保存在当前浏览器，更换设备或清理浏览器数据前，请在阅读页导出批注文件或带批注的 PDF。</p>
        </details>
      </section>
    </template>

    <template v-else-if="activeTab === 'workspace'">
      <header>
        <h1>阅读与批注</h1>
        <p>记录仅保存在当前浏览器。可在阅读页导出批注或带批注的 PDF。</p>
      </header>
      <section v-if="annotatedDocs.length">
        <div class="section-heading">
          <h2>我的批注</h2>
          <span>{{ annotatedDocs.length }} 份文献 · {{ totalAnnotationCount }} 条批注</span>
        </div>
        <DocResults :docs="annotatedDocs" compact />
      </section>
      <section v-if="recentDocs.length">
        <div class="section-heading">
          <h2>最近阅读</h2>
          <button type="button" class="link" @click="clearRecentReadings">清空阅读记录</button>
        </div>
        <DocResults :docs="recentDocs" compact />
      </section>
      <div v-if="!recentDocs.length && !annotatedDocs.length" class="notice">
        <p>还没有阅读记录或批注。</p>
        <router-link aria-current-value="false" class="primary" to="/?tab=library">浏览全部标准 →</router-link>
      </div>
    </template>

    <section v-else class="browser">
      <header v-if="activeTab === 'topics'">
        <nav class="topic-switch" aria-label="选择专题">
          <router-link
            v-for="topic in CRYPTO_TOPICS" :key="topic.id"
            :to="{ path: '/', query: { tab: 'topics', topic: topic.id } }"
            :aria-current="selectedTopic.id === topic.id ? 'page' : 'false'"
          >{{ topic.shortLabel }}</router-link>
        </nav>
        <h1>{{ selectedTopic.title }}</h1>
        <p>{{ selectedTopic.guide }}</p>
        <nav class="quick" aria-label="专题相关标准">
          <router-link aria-current-value="false" v-for="item in selectedTopic.quickLinks" :key="item.query"
            :to="{ path: '/', query: { q: item.query, cat: item.category } }">{{ item.label }}</router-link>
        </nav>
      </header>
      <header v-else-if="activeTab === 'latest'">
        <h1>最新发布</h1>
        <p>2025 年以来发布或修订的标准与研究报告，按发布年份从新到旧排列。</p>
      </header>
      <header v-else>
        <h1>{{ query ? '搜索结果' : category?.label || '全部标准' }}</h1>
        <p v-if="category && !query">{{ category.desc }}</p>
        <nav class="quick" aria-label="常用检索">
          <span>常用检索</span>
          <router-link
            aria-current-value="false"
            v-for="item in QUICK_PRESETS" :key="item.query"
            :to="{ path: '/', query: { tab: 'library', q: item.query } }"
          >{{ item.label }}</router-link>
        </nav>
      </header>

      <div class="toolbar">
        <div class="result-count" role="status">
          <span v-if="query">“{{ query }}” · </span>共 {{ results.length }} 份
          <router-link aria-current-value="false" v-if="category || query" class="link" to="/?tab=library">清空筛选</router-link>
        </div>
        <div class="controls">
          <template v-if="activeTab === 'library'">
            <CategoryFilter :model-value="activeCategory" :docs="matchedDocs" @update:model-value="onCategoryChange" />
            <select v-model="sortBy" aria-label="排序方式">
              <option v-if="query" value="default">相关度</option>
              <option :value="query ? 'code' : 'default'">标准编号</option>
              <option value="year-desc">年份降序</option>
              <option value="year-asc">年份升序</option>
              <option value="pages">页数降序</option>
            </select>
          </template>
          <div class="view-options" role="group" aria-label="显示方式">
            <button type="button" aria-label="列表" title="列表" :aria-pressed="!covers" @click="covers = false">
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5h1m4 0h13M3 12h1m4 0h13M3 19h1m4 0h13" /></svg>
            </button>
            <button type="button" aria-label="封面" title="封面" :aria-pressed="covers" @click="covers = true">
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z" /></svg>
            </button>
          </div>
        </div>
      </div>

      <DocResults v-if="results.length" :docs="visibleDocs" :covers="covers" />
      <div v-else-if="query && indexLoading" class="notice" role="status">正在检索…</div>
      <div v-else class="notice">
        <p>没有匹配的文献，请换个关键词或调整分类。</p>
        <router-link aria-current-value="false" class="link" to="/?tab=library">清空筛选</router-link>
      </div>

      <nav v-if="totalLibPages > 1" class="pagination" aria-label="分页">
        <button type="button" :disabled="libPage <= 1" @click="goLibPage(libPage - 1)">上一页</button>
        <span>{{ libPage }} / {{ totalLibPages }}</span>
        <button v-for="p in visiblePageNumbers" :key="p" type="button" class="page-number"
          :aria-current="p === libPage ? 'page' : undefined" @click="goLibPage(p)">{{ p }}</button>
        <button type="button" :disabled="libPage >= totalLibPages" @click="goLibPage(libPage + 1)">下一页</button>
      </nav>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import HomePromotion from '../components/HomePromotion.vue'
import SearchBar from '../components/SearchBar.vue'
import CategoryFilter from '../components/CategoryFilter.vue'
import DocResults from '../components/DocResults.vue'
import { useManifest } from '../composables/useManifest'
import { useSearch } from '../composables/useSearch'
import { useReadingWorkspace } from '../composables/useReadingWorkspace'
import { portalTab } from '../navigation'
import { CRYPTO_TOPICS, getCategoryMeta, isDeprecatedDoc, isRecentDoc, orderSeries } from '../utils/docMeta'
import type { DocEntry } from '../types'

const PAGE_SIZE = 36
const QUICK_PRESETS = [
  { label: 'SM2', query: 'SM2' },
  { label: 'SM3', query: 'SM3' },
  { label: 'SM4', query: 'SM4' },
  { label: 'SM9', query: 'SM9' },
  { label: 'ZUC', query: '祖冲之' },
  { label: '密评', query: '39786' },
  { label: '使用指南', query: '5001' },
  { label: 'GM/T 0009', query: '0009' },
  { label: 'SDF', query: '0018' },
]
const route = useRoute()
const router = useRouter()
const { manifest, loading, error } = useManifest()
const { search, indexLoading, loadIndex } = useSearch()
const { recentReadings, annotationCounts, totalAnnotationCount, clearRecentReadings } = useReadingWorkspace()

const activeTab = computed(() => portalTab(route.query))
const query = computed(() => typeof route.query.q === 'string' ? route.query.q.trim() : '')
const category = computed(() => getCategoryMeta(route.query.cat))
const activeCategory = computed(() => category.value?.slug || 'all')
const selectedTopic = computed(() => CRYPTO_TOPICS.find(t => t.id === route.query.topic) || CRYPTO_TOPICS[0])
const sortBy = ref<'default' | 'code' | 'year-desc' | 'year-asc' | 'pages'>('default')
const covers = ref(false)
const libPage = ref(1)

watch(query, value => {
  sortBy.value = 'default'
  if (value) void loadIndex()
}, { immediate: true })
watch([activeTab, query, activeCategory, sortBy], () => { libPage.value = 1 })

onMounted(() => {
  document.title = '商用密码标准文献库 · GMKit'
})

const docById = computed(() => new Map(manifest.value.map(d => [d.id, d])))
const totalPages = computed(() => manifest.value.reduce((sum, doc) => sum + doc.pageCount, 0))

function lookup(ids: string[]) {
  return ids.map(id => docById.value.get(id)).filter((doc): doc is DocEntry => !!doc)
}

const recentDocs = computed(() => lookup(recentReadings.value.map(item => item.docId)))
const annotatedDocs = computed(() => lookup(Object.keys(annotationCounts.value).filter(id => annotationCounts.value[id])))
const workspacePreviewList = computed(() => [...new Set([...recentDocs.value, ...annotatedDocs.value])].slice(0, 3))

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

const latestDocs = computed(() =>
  manifest.value.filter(isRecentDoc).sort((a, b) =>
    (b.publishDate || b.year).localeCompare(a.publishDate || a.year) || compareByCode(a, b)
  )
)

const topicMatchedDocs = computed(() =>
  manifest.value
    .filter((d) => selectedTopic.value.match(d))
    .sort((a, b) => {
      const depDiff = Number(isDeprecatedDoc(a)) - Number(isDeprecatedDoc(b))
      if (depDiff !== 0) return depDiff
      return compareByCode(a, b)
    })
)

const matchedDocs = computed<DocEntry[]>(() => {
  return query.value ? search(query.value, manifest.value) : manifest.value
})

const filteredDocs = computed(() => {
  const base =
    activeCategory.value === 'all'
      ? [...matchedDocs.value]
      : matchedDocs.value.filter((d) => d.category === activeCategory.value)

  if (query.value && sortBy.value === 'default') {
    return orderSeries(base, query.value)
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

const results = computed(() => {
  if (activeTab.value === 'latest') return latestDocs.value
  if (activeTab.value === 'topics') return topicMatchedDocs.value
  return filteredDocs.value
})
const totalLibPages = computed(() => activeTab.value === 'library'
  ? Math.max(1, Math.ceil(results.value.length / PAGE_SIZE)) : 1
)

const visibleDocs = computed(() => {
  if (totalLibPages.value <= 1) return results.value
  const safePage = Math.min(libPage.value, totalLibPages.value)
  const start = (safePage - 1) * PAGE_SIZE
  return results.value.slice(start, start + PAGE_SIZE)
})

const visiblePageNumbers = computed(() => {
  const total = totalLibPages.value
  const cur = libPage.value
  const pages: number[] = []
  const start = Math.max(1, cur - 3)
  const end = Math.min(total, start + 6)
  for (let p = Math.max(1, end - 6); p <= end; p += 1) {
    pages.push(p)
  }
  return pages
})

function onCategoryChange(cat: string) {
  router.replace({ path: '/', query: { tab: 'library', cat: cat === 'all' ? undefined : cat, q: query.value || undefined } })
}

function goLibPage(p: number) {
  libPage.value = Math.max(1, Math.min(totalLibPages.value, p))
  window.scrollTo({ top: 0, behavior: 'smooth' })
}
</script>

<style scoped>
.portal {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 48px;
  padding-block: 48px 72px;
}
h1, h2, h3 { line-height: 1.45; }
h1, h2 { font-family: var(--font-serif); font-weight: 800; letter-spacing: .035em; }
h1 { font-size: 32px; }
h2 { font-size: 24px; }
h3 { font-size: 16px; font-weight: 500; }
p { color: var(--ink-muted); line-height: 1.8; }
header p { margin-top: 12px; max-width: 56em; }
button {
  border: none;
  background: none;
  cursor: pointer;
}
.link, .instructions a { color: var(--brand); }
.link:hover, .more:hover, .quick a:hover, .instructions a:hover { text-decoration: underline; text-underline-offset: 4px; }
svg {
  width: 18px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.65;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.popular, .primary, .section-heading, .topic, .release, .toolbar, .controls, .quick, .pagination {
  display: flex;
  align-items: center;
}
.home { padding-top: 56px; gap: 54px; }
.intro {
  display: grid;
  grid-template-columns: minmax(0, 1.6fr) minmax(248px, 1fr);
  align-items: end;
  gap: 8%;
  border-bottom: 1px solid var(--border);
  padding-bottom: 60px;
}
.intro h1 { font-size: clamp(32px, 3.25vw, 48px); letter-spacing: .05em; }
.intro p { margin: 10px 0 30px; font-size: 15px; letter-spacing: .02em; }
.intro p span { font-variant-numeric: tabular-nums; color: var(--ink-secondary); }
.popular { gap: clamp(15px, 1.5vw, 26px); margin-top: 18px; font-size: 13px; color: var(--ink-secondary); }
.popular span { color: var(--ink-muted); }
.popular a:hover, .more:hover { color: var(--brand); }
.primary {
  width: fit-content;
  padding: 0 18px;
  height: 42px;
  color: var(--bg-canvas);
  background: var(--ink);
  border-radius: 6px;
}
.primary:hover { background: var(--ink-secondary); }
.section-heading {
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 18px;
  color: var(--ink-muted);
  font-size: 14px;
}
.section-heading h2 { color: var(--ink); }
.more { font-size: 13px; }
.more span { font-size: 15px; margin-left: 5px; }
.catalog {
  display: grid;
  grid-template-columns: minmax(0, 1.82fr) minmax(264px, 1fr);
  gap: 8%;
}
.catalog .section-heading { margin-bottom: 12px; }
.release, .topic {
  min-height: 88px;
  padding: 17px 0;
  gap: 20px;
  border-bottom: 1px solid var(--border-subtle);
}
.release { justify-content: space-between; }
.release:last-child, .topic:last-child { border-bottom: 0; }
.release svg { width: 16px; flex: none; color: var(--ink-faint); }
.release:hover h3, .topic:hover h3, .release:hover svg { color: var(--brand); }
.release p, .topic p { margin-top: 7px; font-size: 13px; line-height: 1.5; }
.release .mono { font-size: 12.5px; }
.release p span + span::before { content: '·'; margin: 0 10px; }
.number {
  color: var(--brand);
  font: italic 21px/1.2 Georgia, serif;
  align-self: flex-start;
  padding-top: 1px;
  width: 24px;
  flex: none;
}
.instructions h2 { margin-bottom: 12px; }
details { border-bottom: 1px solid var(--border-subtle); }
summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  list-style: none;
  cursor: pointer;
  padding-block: 15px;
}
summary::-webkit-details-marker { display: none; }
summary::after { content: '+'; color: var(--ink-muted); font-size: 18px; }
summary:hover { color: var(--brand); }
details[open] summary::after { content: '−'; }
details p { max-width: 56em; margin: 0 0 20px; }

.topic-switch, .quick {
  display: flex;
  flex-wrap: wrap;
  font-size: 14px;
  gap: 12px 24px;
}
.topic-switch {
  margin-bottom: 36px;
  color: var(--ink-muted);
  padding-bottom: 16px;
  border-bottom: 1px solid var(--border-subtle);
}
.topic-switch a:hover, .topic-switch a[aria-current=page] { color: var(--brand); }
.topic-switch a[aria-current=page] { font-weight: 600; }
.quick { margin-top: 18px; color: var(--ink-secondary); }
.quick a:hover { color: var(--brand); }
.quick span { color: var(--ink-muted); }
.toolbar {
  justify-content: space-between;
  margin: 36px 0 18px;
  gap: 16px;
  flex-wrap: wrap;
}
.result-count { font-size: 14px; overflow-wrap: anywhere; }
.result-count .link { margin-left: 12px; }
.controls { gap: 12px; }
.controls select {
  border-radius: 6px;
  border: 1px solid var(--border);
  padding: 0 8px;
  height: 36px;
  font-size: 13px;
  background: var(--surface);
}
.view-options { display: flex; gap: 2px; }
.view-options button, .pagination button {
  padding: 0 10px;
  height: 36px;
  border-radius: 6px;
  font-size: 14px;
  color: var(--ink-muted);
}
.view-options button:hover, .pagination button:enabled:hover { background: var(--surface-hover); }
.view-options [aria-pressed=true], .pagination [aria-current=page] {
  background: var(--brand-soft);
  color: var(--brand);
}
.pagination { justify-content: center; gap: 6px; margin-top: 36px; }
.pagination button:disabled { opacity: .55; cursor: default; }
.pagination span { display: none; }
.notice { text-align: center; padding: 70px 0; color: var(--ink-muted); }
.notice p { margin-bottom: 18px; }
.notice .primary { margin: 0 auto; }

@media (max-width: 1160px) {
  .catalog { gap: 6%; }
  .intro { gap: 5%; }
  .topic { gap: 12px; }
}
@media (max-width: 800px) {
  .catalog { grid-template-columns: 1fr; gap: 38px; }
  .topics { display: grid; grid-template-columns: 1fr 1fr; column-gap: 24px; }
  .topics .section-heading { grid-column: 1 / -1; }
  .topic:nth-last-child(2) { border: 0; }
}
@media (max-width: 680px) {
  .portal { padding-block: 30px 48px; gap: 32px; }
  .intro { grid-template-columns: minmax(0, 1fr); gap: 22px; padding-bottom: 24px; }
  .intro h1 { font-size: clamp(26px, 7.6vw, 33px); }
  .intro p { margin: 8px 0 21px; font-size: 13px; letter-spacing: 0; }
  .popular { gap: 0; justify-content: space-between; font-size: 12px; margin-top: 14px; }
  h1 { font-size: 26px; }
  h2 { font-size: 21px; }
  h3 { font-size: 15px; }
  .section-heading { margin-bottom: 12px; font-size: 13px; }
  .topic { gap: 8px; padding-block: 12px; min-height: 56px; }
  .number { font-size: 16px; width: 19px; align-self: center; }
  .topics { column-gap: 12px; }
  .topic h3 { font-size: 14px; }
  .topic p, .pagination .page-number { display: none; }
  .release { padding-block: 15px; min-height: 78px; }
  .release p, .release .mono { font-size: 12px; }
  .quick, .topic-switch { gap: 10px 18px; font-size: 13px; }
  .toolbar { margin-top: 24px; }
  .controls { gap: 6px; }
  .controls select { padding-inline: 3px; font-size: 12px; min-width: 0; }
  .view-options button { padding-inline: 7px; }
  .pagination { justify-content: space-between; }
  .pagination span { display: inline; color: var(--ink-muted); }
}
@media (max-width: 365px) {
  .portal { width: calc(100% - 28px); }
  .topic { gap: 5px; }
  .topic h3 { font-size: 13px; }
}
</style>

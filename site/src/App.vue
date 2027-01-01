<template>
  <div class="workbench-root">
    <!-- 顶部全局工作台导航栏 -->
    <header class="wb-topbar">
      <div class="wb-topbar-left">
        <button
          type="button"
          class="mobile-menu-btn"
          aria-label="打开导航菜单"
          @click="mobileDrawerOpen = !mobileDrawerOpen"
        >
          <svg viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round">
            <path d="M2.5 4.75h13M2.5 9h13M2.5 13.25h13" />
          </svg>
        </button>

        <router-link to="/" class="wb-brand" @click="mobileDrawerOpen = false">
          <span class="wb-brand-logo" aria-hidden="true">
            <svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
              <rect x="3.5" y="2.5" width="13" height="15" rx="2.4" />
              <path d="M7 6.75h6M7 10h6M7 13.25h3.8" />
            </svg>
          </span>
          <span class="wb-brand-title">
            <strong>密码标准工作台</strong>
            <span class="wb-brand-domain mono">bz.gmkit.cn</span>
          </span>
        </router-link>
      </div>

      <!-- 顶部全局快速检索框（任意页面按 Ctrl/⌘+K 或 / 即刻检索全库） -->
      <form class="wb-global-search" @submit.prevent="submitTopSearch">
        <svg class="wb-search-icon" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round">
          <circle cx="7.2" cy="7.2" r="4.7" />
          <path d="M10.8 10.8l3 3" />
        </svg>
        <input
          ref="globalSearchInput"
          v-model="topSearchText"
          name="global-search"
          aria-label="全局检索标准文献"
          type="search"
          placeholder="全局检索标准号（如 GB/T 39786、GM/T 0044）、算法或关键词…"
          autocomplete="off"
          spellcheck="false"
          @input="onTopSearchInput"
          @keydown.escape="clearTopSearch"
        />
        <button
          v-if="topSearchText"
          type="button"
          class="wb-search-clear"
          aria-label="清空搜索"
          @click="clearTopSearch"
        >
          ✕
        </button>
        <kbd v-else class="wb-kbd mono" aria-hidden="true">⌘K</kbd>
      </form>

      <!-- 右侧：三主题切换 + 同系生态入口 -->
      <div class="wb-topbar-right">
        <div class="theme-segmented" role="radiogroup" aria-label="阅读界面主题">
          <button
            v-for="opt in THEME_OPTIONS"
            :key="opt.id"
            type="button"
            :class="['theme-btn', { active: theme === opt.id }]"
            :title="opt.tip"
            @click="setTheme(opt.id)"
          >
            <span>{{ opt.label }}</span>
          </button>
        </div>

        <nav class="wb-ext-nav" aria-label="关联站点">
          <a href="https://gmkit.cn" target="_blank" rel="noopener noreferrer" class="ext-link">
            <span>GMKit 国密库</span>
            <i aria-hidden="true">↗</i>
          </a>
          <a href="https://api.oldletter.cn" target="_blank" rel="noopener noreferrer" class="ext-link hide-md">
            <span>尺素工作台</span>
            <i aria-hidden="true">↗</i>
          </a>
          <a
            href="https://github.com/gmkits/cryptography-standards"
            target="_blank"
            rel="noopener noreferrer"
            class="gh-btn"
            title="GitHub 标准仓库"
            aria-label="GitHub 标准仓库"
          >
            <svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">
              <path d="M8 0C3.58 0 0 3.58 0 8a8 8 0 0 0 5.47 7.59c.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82a7.5 7.5 0 0 1 4 0c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8Z" />
            </svg>
          </a>
        </nav>
      </div>
    </header>

    <!-- 移动端抽屉遮罩 -->
    <div
      v-if="mobileDrawerOpen"
      class="drawer-backdrop"
      @click="mobileDrawerOpen = false"
    />

    <!-- 主体：左侧工作台分区导航 + 右侧内容舞台 -->
    <div class="wb-body" :class="{ 'is-doc-reading': isDocRoute && !mobileDrawerOpen }">
      <aside
        class="wb-sidebar"
        :class="{ 'drawer-open': mobileDrawerOpen, 'collapsed-desktop': isDocRoute }"
        aria-label="标准库主导航"
      >
        <div class="sidebar-scroll">
          <div class="nav-group">
            <div class="nav-group-title">导览与工作台</div>
            <button
              v-for="item in PRIMARY_TABS"
              :key="item.tab"
              type="button"
              :class="['side-nav-item', { active: !isDocRoute && currentTab === item.tab && (item.tab !== 'library' || currentCat === 'all') }]"
              @click="goTab(item.tab)"
            >
              <span class="side-nav-left">
                <!-- 主页导览图标 -->
                <svg v-if="item.icon === 'compass'" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
                  <circle cx="8" cy="8" r="6.2" />
                  <polygon points="10.6,5.4 9.1,9.1 5.4,10.6 6.9,6.9" />
                </svg>
                <!-- 专题图标 -->
                <svg v-else-if="item.icon === 'grid'" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="2.2" y="2.2" width="4.8" height="4.8" rx="1.2" />
                  <rect x="9" y="2.2" width="4.8" height="4.8" rx="1.2" />
                  <rect x="2.2" y="9" width="4.8" height="4.8" rx="1.2" />
                  <rect x="9" y="9" width="4.8" height="4.8" rx="1.2" />
                </svg>
                <!-- 2025 新标图标 -->
                <svg v-else-if="item.icon === 'spark'" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M8 1.8l1.6 4.1 4.1 1.6-4.1 1.6L8 13.2 6.4 9.1 2.3 7.5l4.1-1.6L8 1.8z" />
                </svg>
                <!-- 全库检索图标 -->
                <svg v-else-if="item.icon === 'archive'" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M2.5 4.2h11v9.3a1 1 0 0 1-1 1h-9a1 1 0 0 1-1-1V4.2z" />
                  <path d="M1.8 2h12.4v2.2H1.8zM6.2 7.5h3.6" />
                </svg>
                <!-- 阅读足迹与批注 -->
                <svg v-else viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M4 2.2h8a1 1 0 0 1 1 1v10.6l-5-2.8-5 2.8V3.2a1 1 0 0 1 1-1z" />
                </svg>
                <span>{{ item.label }}</span>
              </span>
              <span v-if="item.badge" :class="['side-badge', 'mono', item.badgeTone ? `tone-${item.badgeTone}` : '']">
                {{ item.badge }}
              </span>
            </button>
          </div>

          <div class="nav-group">
            <div class="nav-group-title">{{ visibleCategoryCards.length === 8 ? '八大' : '七大' }}标准馆藏分类</div>
            <button
              v-for="cat in visibleCategoryCards"
              :key="cat.slug"
              type="button"
              :class="['side-nav-item', { active: !isDocRoute && currentTab === 'library' && currentCat === cat.slug }]"
              @click="goCategory(cat.slug)"
            >
              <span class="side-nav-left">
                <span class="cat-indicator" :class="`dot-${cat.tone}`"></span>
                <span class="cat-nav-label">{{ cat.shortBadge }}</span>
              </span>
              <span class="side-count mono">{{ categoryCounts[cat.slug] || 0 }}</span>
            </button>
          </div>

          <div class="nav-group nav-group-eco">
            <div class="nav-group-title">关联工程生态</div>
            <a href="https://gmkit.cn" target="_blank" rel="noopener noreferrer" class="eco-side-link">
              <span>GMKit 双栈国密库</span>
              <span class="mono">gmkit.cn ↗</span>
            </a>
            <a href="https://api.oldletter.cn" target="_blank" rel="noopener noreferrer" class="eco-side-link">
              <span>尺素工作台 &amp; API</span>
              <span class="mono">api ↗</span>
            </a>
            <a href="https://oldletter.cn" target="_blank" rel="noopener noreferrer" class="eco-side-link">
              <span>沐木技术博客</span>
              <span class="mono">blog ↗</span>
            </a>
          </div>
        </div>
      </aside>

      <div class="wb-content-col">
        <main class="wb-main">
          <router-view />
        </main>

        <footer class="wb-footer">
          <div class="wb-footer-inner">
            <div class="footer-left">
              <strong>密码标准工作台</strong>
              <span class="sep">·</span>
              <span>收录 {{ manifest.length || 334 }} 份中国商用密码国家标准与行业标准文献，仅供密码技术学习与工程参考</span>
            </div>
            <div class="footer-right">
              <a href="https://github.com/gmkits/cryptography-standards" target="_blank" rel="noopener noreferrer">开源仓库</a>
              <span class="sep">·</span>
              <a href="https://beian.miit.gov.cn/" target="_blank" rel="noopener noreferrer" class="mono">京ICP备2023009505号-2</a>
            </div>
          </div>
        </footer>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useManifest } from './composables/useManifest'
import { useReadingWorkspace, type WorkbenchTheme } from './composables/useReadingWorkspace'
import { CRYPTO_TOPICS, isLatest2025Doc, ORDERED_CATEGORY_CARDS } from './utils/docMeta'

const route = useRoute()
const router = useRouter()
const { manifest } = useManifest()
const { theme, setTheme, workspaceCount } = useReadingWorkspace()

const mobileDrawerOpen = ref(false)
const globalSearchInput = ref<HTMLInputElement>()
const topSearchText = ref('')

const THEME_OPTIONS: Array<{ id: WorkbenchTheme; label: string; tip: string }> = [
  { id: 'daylight', label: '日光', tip: '清爽日光浅色主题' },
  { id: 'celadon', label: '青瓷', tip: '低眩光青瓷护眼阅读主题' },
  { id: 'ink', label: '暗夜', tip: '深墨暗夜主题' },
]

const isDocRoute = computed(() => route.name === 'doc')

const currentTab = computed(() => {
  const q = typeof route.query.q === 'string' ? route.query.q.trim() : ''
  const cat = typeof route.query.cat === 'string' ? route.query.cat.trim() : ''
  const rawTab = typeof route.query.tab === 'string' ? route.query.tab : ''
  if (rawTab === 'topics' || rawTab === 'latest' || rawTab === 'library' || rawTab === 'workspace' || rawTab === 'overview') {
    return rawTab
  }
  if (q || cat) return 'library'
  return 'overview'
})

const currentCat = computed(() => {
  const cat = typeof route.query.cat === 'string' ? route.query.cat.trim() : ''
  return cat || 'all'
})

const latest2025Count = computed(() => manifest.value.filter(isLatest2025Doc).length)

const categoryCounts = computed(() => {
  const m: Record<string, number> = {}
  for (const doc of manifest.value) {
    m[doc.category] = (m[doc.category] || 0) + 1
  }
  return m
})

const visibleCategoryCards = computed(() =>
  ORDERED_CATEGORY_CARDS.filter(
    (cat) => cat.slug !== 'gbt-deprecated' || (categoryCounts.value['gbt-deprecated'] || 0) > 0
  )
)

const PRIMARY_TABS = computed(() => [
  { tab: 'overview', label: '主页导览', icon: 'compass', badge: '', badgeTone: '' },
  { tab: 'topics', label: '核心国密专题', icon: 'grid', badge: `${CRYPTO_TOPICS.length} 专题`, badgeTone: 'green' },
  { tab: 'latest', label: '2025–2026 新标', icon: 'spark', badge: latest2025Count.value ? `${latest2025Count.value} 新版` : 'NEW', badgeTone: 'amber' },
  { tab: 'library', label: '全部标准检索', icon: 'archive', badge: manifest.value.length ? String(manifest.value.length) : '334', badgeTone: '' },
  { tab: 'workspace', label: '阅读足迹与批注', icon: 'bookmark', badge: workspaceCount.value ? String(workspaceCount.value) : '', badgeTone: 'blue' },
])

watch(
  () => route.query.q,
  (val) => {
    topSearchText.value = typeof val === 'string' ? val : ''
  },
  { immediate: true }
)

function goTab(tab: string) {
  mobileDrawerOpen.value = false
  if (tab === 'overview') {
    router.push({ path: '/', query: {} })
  } else {
    router.push({ path: '/', query: { tab } })
  }
}

function goCategory(slug: string) {
  mobileDrawerOpen.value = false
  router.push({
    path: '/',
    query: {
      tab: 'library',
      cat: slug,
      ...(topSearchText.value.trim() ? { q: topSearchText.value.trim() } : {}),
    },
  })
}

function onTopSearchInput() {
  const q = topSearchText.value.trim()
  if (route.name !== 'home') {
    if (q) {
      router.push({ path: '/', query: { tab: 'library', q } })
    }
    return
  }
  const nextQuery: Record<string, string> = {}
  if (q) {
    nextQuery.tab = 'library'
    nextQuery.q = q
    if (currentCat.value !== 'all') nextQuery.cat = currentCat.value
  } else if (route.query.tab && route.query.tab !== 'library') {
    nextQuery.tab = String(route.query.tab)
  } else if (currentCat.value !== 'all') {
    nextQuery.tab = 'library'
    nextQuery.cat = currentCat.value
  }
  router.replace({ path: '/', query: nextQuery })
}

function submitTopSearch() {
  const q = topSearchText.value.trim()
  mobileDrawerOpen.value = false
  if (q) {
    router.push({ path: '/', query: { tab: 'library', q } })
  } else {
    router.push({ path: '/', query: { tab: 'library' } })
  }
}

function clearTopSearch() {
  topSearchText.value = ''
  if (route.name === 'home') {
    const next = { ...route.query }
    delete next.q
    router.replace({ path: '/', query: next })
  }
  globalSearchInput.value?.blur()
}

function onGlobalShortcut(e: KeyboardEvent) {
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault()
    globalSearchInput.value?.focus()
    globalSearchInput.value?.select()
    return
  }
  if (e.key === '/' && !e.metaKey && !e.ctrlKey && !e.altKey) {
    const tag = (e.target as HTMLElement | null)?.tagName
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || (e.target as HTMLElement | null)?.isContentEditable) {
      return
    }
    e.preventDefault()
    globalSearchInput.value?.focus()
  }
}

onMounted(() => window.addEventListener('keydown', onGlobalShortcut))
onBeforeUnmount(() => window.removeEventListener('keydown', onGlobalShortcut))
</script>

<style scoped>
.workbench-root {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

/* 顶部全局导航栏 */
.wb-topbar {
  position: sticky;
  top: 0;
  z-index: 50;
  height: 56px;
  padding: 0 20px;
  display: grid;
  grid-template-columns: 228px minmax(260px, 540px) 1fr;
  align-items: center;
  gap: 16px;
  background: var(--topbar-bg);
  backdrop-filter: saturate(180%) blur(16px);
  -webkit-backdrop-filter: saturate(180%) blur(16px);
  border-bottom: 1px solid var(--border-subtle);
}

.wb-topbar-left {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.mobile-menu-btn {
  display: none;
  width: 34px;
  height: 34px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--surface);
  color: var(--ink-secondary);
  align-items: center;
  justify-content: center;
  cursor: pointer;
  flex-shrink: 0;
}

.mobile-menu-btn svg {
  width: 17px;
  height: 17px;
}

.wb-brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.wb-brand-logo {
  width: 32px;
  height: 32px;
  border-radius: 9px;
  background: linear-gradient(140deg, var(--brand), #15877b);
  color: #ffffff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: 0 4px 12px rgba(15, 107, 97, 0.22);
}

.wb-brand-logo svg {
  width: 17px;
  height: 17px;
}

.wb-brand-title {
  display: flex;
  flex-direction: column;
  line-height: 1.18;
  min-width: 0;
}

.wb-brand-title strong {
  font-size: 15px;
  font-weight: var(--fw-semibold);
  color: var(--ink);
  white-space: nowrap;
}

.wb-brand-domain {
  font-size: 11px;
  color: var(--ink-muted);
}

/* 顶部全局命令搜索框 */
.wb-global-search {
  display: flex;
  align-items: center;
  gap: 9px;
  height: 38px;
  padding: 0 12px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  box-shadow: var(--shadow-xs);
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

.wb-global-search:focus-within {
  border-color: var(--brand);
  box-shadow: 0 0 0 3px var(--brand-soft);
}

.wb-search-icon {
  width: 15px;
  height: 15px;
  color: var(--ink-faint);
  flex-shrink: 0;
}

.wb-global-search:focus-within .wb-search-icon {
  color: var(--brand);
}

.wb-global-search input {
  flex: 1;
  min-width: 0;
  border: none;
  outline: none;
  background: transparent;
  font-size: var(--text-sm);
  color: var(--ink);
}

.wb-global-search input::placeholder {
  color: var(--ink-faint);
}

.wb-kbd {
  padding: 2px 6px;
  border: 1px solid var(--border-subtle);
  border-radius: 5px;
  background: var(--surface-soft);
  font-size: 11px;
  color: var(--ink-faint);
  user-select: none;
}

.wb-search-clear {
  border: none;
  background: transparent;
  color: var(--ink-faint);
  font-size: 12px;
  cursor: pointer;
  padding: 2px 4px;
}

.wb-topbar-right {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 12px;
}

.theme-segmented {
  display: inline-flex;
  flex-shrink: 0;
  padding: 2px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--bg-subtle);
}

.theme-btn {
  height: 26px;
  padding: 0 9px;
  border: none;
  border-radius: 6px;
  background: transparent;
  font-size: 12px;
  font-weight: var(--fw-medium);
  color: var(--ink-muted);
  white-space: nowrap;
  flex-shrink: 0;
  cursor: pointer;
  transition: all 0.14s ease;
}

.theme-btn:hover {
  color: var(--ink);
}

.theme-btn.active {
  background: var(--surface);
  color: var(--brand);
  font-weight: var(--fw-semibold);
  box-shadow: var(--shadow-xs);
}

.wb-ext-nav {
  display: flex;
  align-items: center;
  gap: 4px;
}

.ext-link {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  height: 32px;
  padding: 0 10px;
  border-radius: 8px;
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  transition: background-color 0.14s ease, color 0.14s ease;
  white-space: nowrap;
}

.ext-link i {
  font-style: normal;
  font-size: 11px;
  color: var(--ink-faint);
}

.ext-link:hover {
  background: var(--surface-hover);
  color: var(--brand);
}

.gh-btn {
  width: 32px;
  height: 32px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--surface);
  color: var(--ink-secondary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  transition: border-color 0.14s ease, color 0.14s ease;
}

.gh-btn svg {
  width: 15px;
  height: 15px;
}

.gh-btn:hover {
  border-color: var(--border-strong);
  color: var(--ink);
}

/* 工作台双栏主体 */
.wb-body {
  flex: 1;
  display: grid;
  grid-template-columns: 236px minmax(0, 1fr);
  min-height: calc(100vh - 56px);
}

.wb-body.is-doc-reading {
  grid-template-columns: minmax(0, 1fr);
}

.wb-sidebar {
  position: sticky;
  top: 56px;
  height: calc(100vh - 56px);
  background: var(--bg-sidebar);
  border-right: 1px solid var(--border-subtle);
  overflow-y: auto;
  z-index: 35;
}

.wb-sidebar.collapsed-desktop {
  display: none;
}

.sidebar-scroll {
  padding: 16px 12px 24px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.nav-group {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.nav-group-title {
  padding: 0 10px 6px;
  font-size: 11.5px;
  font-weight: var(--fw-semibold);
  letter-spacing: 0.02em;
  color: var(--ink-faint);
}

.side-nav-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  width: 100%;
  height: 36px;
  padding: 0 10px;
  border: 1px solid transparent;
  border-radius: 10px;
  background: transparent;
  font-size: var(--text-sm);
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  cursor: pointer;
  text-align: left;
  transition: background-color 0.14s ease, color 0.14s ease, border-color 0.14s ease;
}

.side-nav-item:hover {
  background: var(--surface-hover);
  color: var(--ink);
}

.side-nav-item.active {
  background: var(--surface);
  border-color: var(--border);
  color: var(--brand);
  font-weight: var(--fw-semibold);
  box-shadow: var(--shadow-xs);
}

.side-nav-left {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  min-width: 0;
}

.side-nav-left svg {
  width: 15.5px;
  height: 15.5px;
  flex-shrink: 0;
  color: var(--ink-muted);
}

.side-nav-item.active .side-nav-left svg {
  color: var(--brand);
}

.cat-nav-label {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.cat-indicator {
  width: 7px;
  height: 7px;
  border-radius: 999px;
  flex-shrink: 0;
}

.dot-blue { background: var(--tone-blue); }
.dot-green { background: var(--tone-green); }
.dot-indigo { background: var(--tone-indigo); }
.dot-cyan { background: var(--tone-cyan); }
.dot-amber { background: var(--tone-amber); }
.dot-purple { background: var(--tone-purple); }
.dot-slate { background: var(--tone-slate); }

.side-badge {
  padding: 2px 6px;
  border-radius: 6px;
  font-size: 11px;
  font-weight: var(--fw-semibold);
  background: var(--bg-subtle);
  color: var(--ink-muted);
}

.side-nav-item.active .side-badge:not([class*="tone-"]) {
  background: var(--brand-soft);
  color: var(--brand);
}

.side-count {
  font-size: 12px;
  color: var(--ink-faint);
}

.side-nav-item.active .side-count {
  color: var(--brand);
  font-weight: var(--fw-semibold);
}

.nav-group-eco {
  margin-top: 4px;
  padding-top: 14px;
  border-top: 1px solid var(--border-subtle);
}

.eco-side-link {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 6px 10px;
  border-radius: 8px;
  font-size: var(--text-xs);
  color: var(--ink-muted);
  transition: background-color 0.14s ease, color 0.14s ease;
}

.eco-side-link .mono {
  font-size: 11px;
  color: var(--ink-faint);
}

.eco-side-link:hover {
  background: var(--surface-hover);
  color: var(--brand);
}

.wb-content-col {
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.wb-main {
  flex: 1;
}

.wb-footer {
  margin-top: auto;
  border-top: 1px solid var(--border-subtle);
  background: var(--surface);
}

.wb-footer-inner {
  max-width: 1260px;
  margin: 0 auto;
  padding: 14px 28px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
  font-size: var(--text-xs);
  color: var(--ink-muted);
}

.footer-left,
.footer-right {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.footer-left strong {
  color: var(--ink-secondary);
  font-weight: var(--fw-semibold);
}

.wb-footer a:hover {
  color: var(--brand);
  text-decoration: underline;
}

.sep {
  color: var(--border-strong);
}

.drawer-backdrop {
  display: none;
}

@media (max-width: 1024px) {
  .wb-topbar {
    grid-template-columns: auto 1fr auto;
    padding: 0 14px;
    gap: 10px;
  }

  .mobile-menu-btn {
    display: inline-flex;
  }

  .hide-md {
    display: none;
  }

  .wb-body {
    grid-template-columns: minmax(0, 1fr);
  }

  .wb-sidebar,
  .wb-sidebar.collapsed-desktop {
    position: fixed;
    top: 56px;
    left: 0;
    bottom: 0;
    width: 264px;
    height: auto;
    display: block;
    transform: translateX(-104%);
    transition: transform 0.22s ease;
    box-shadow: var(--shadow-md);
  }

  .wb-sidebar.drawer-open {
    transform: translateX(0);
  }

  .drawer-backdrop {
    display: block;
    position: fixed;
    inset: 56px 0 0;
    z-index: 30;
    background: rgba(15, 23, 42, 0.36);
    backdrop-filter: blur(2px);
  }
}

@media (max-width: 680px) {
  .wb-topbar {
    height: 52px;
    grid-template-columns: auto 1fr auto;
    padding: 0 10px;
    gap: 8px;
  }

  .wb-brand-domain,
  .wb-ext-nav .ext-link,
  .wb-kbd {
    display: none;
  }

  .wb-brand-title strong {
    font-size: 13.5px;
    white-space: nowrap;
  }

  .wb-global-search {
    height: 34px;
    padding: 0 9px;
  }

  .wb-global-search input {
    font-size: 13px;
  }

  .theme-btn {
    padding: 0 6px;
    font-size: 11px;
  }

  .wb-sidebar,
  .wb-sidebar.collapsed-desktop {
    top: 52px;
  }

  .drawer-backdrop {
    inset: 52px 0 0;
  }

  .wb-footer-inner {
    padding: 12px 16px;
  }
}
</style>

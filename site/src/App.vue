<template>
  <header class="topbar" :class="{ overview: isOverview, reading: isDoc }">
    <button
      class="mobile-menu-btn" type="button" aria-controls="navigation"
      :aria-expanded="drawerOpen" :aria-label="drawerOpen ? '关闭导航' : '打开导航'"
      @click="drawerOpen = !drawerOpen"
    >
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path :d="drawerOpen ? 'm5 5 14 14M19 5 5 19' : 'M3 5h18M3 12h18M3 19h18'" />
      </svg>
    </button>
    <router-link to="/" aria-current-value="false" class="brand" aria-label="密码标准库首页" @click="drawerOpen = false">
      <img src="/book.svg" width="34" height="34" alt="" />
      <span>密码标准库</span>
    </router-link>
    <div class="topbar-main content-width" :inert="drawerOpen">
      <SearchBar v-if="!isOverview" />
      <nav class="top-links" aria-label="关联站点">
        <router-link v-if="!isDoc && guide" :to="{ name: 'doc', params: { id: guide.id } }" class="guide-link">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 6Q8 3 2 4v15q6-1 10 2 4-3 10-2V4q-6-1-10 2v15" /></svg>
          使用指南
        </router-link>
        <a :href="links.gmkit" target="_blank" rel="noopener noreferrer" class="external">GMKit 官网</a>
        <a :href="links.github" target="_blank" rel="noopener noreferrer" class="github" aria-label="GitHub 标准仓库">
          <svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">
            <path d="M8 0C3.58 0 0 3.58 0 8a8 8 0 0 0 5.47 7.59c.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82a7.5 7.5 0 0 1 4 0c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8Z" />
          </svg>
          <span>GitHub</span>
        </a>
        <ThemePicker />
      </nav>
    </div>
  </header>

  <div v-if="drawerOpen" class="backdrop" :class="{ reading: isDoc }" @click="drawerOpen = false" />
  <div class="layout" :class="{ reading: isDoc }">
    <aside id="navigation" class="sidebar" :class="{ open: drawerOpen }" aria-label="标准库导航">
      <nav aria-label="主要页面">
        <router-link
          v-for="item in sections" :key="item.tab"
          class="nav-item"
          :class="{ active: !isDoc && activeTab === item.tab && !currentCategory }"
          :to="item.tab === 'overview' ? '/' : { path: '/', query: { tab: item.tab } }"
          aria-current-value=""
          :aria-current="!isDoc && activeTab === item.tab && !currentCategory ? 'page' : undefined"
          @click="drawerOpen = false"
        >
          <svg viewBox="0 0 24 24" aria-hidden="true"><path :d="item.icon" /></svg>
          {{ item.label }}
          <span v-if="item.tab === 'library' && manifest.length" class="count">{{ manifest.length }}</span>
          <span v-if="item.tab === 'workspace' && workspaceCount" class="count">{{ workspaceCount }}</span>
        </router-link>
      </nav>

      <nav class="categories" aria-label="现行标准分类">
        <h2>现行分类</h2>
        <router-link
          v-for="cat in activeCategories" :key="cat.slug"
          class="nav-item category"
          :class="{ active: currentCategory === cat.slug }"
          :to="{ path: '/', query: { tab: 'library', cat: cat.slug, q: route.query.q } }"
          aria-current-value=""
          :aria-current="currentCategory === cat.slug ? 'page' : undefined"
          @click="drawerOpen = false"
        >
          <span class="cat-name">{{ cat.label }}</span>
          <span class="prefix mono">{{ cat.prefix }}</span>
          <span class="count mono">{{ categoryCounts[cat.slug] }}</span>
        </router-link>
      </nav>

      <nav v-if="archivedCategories.length" class="categories archived" aria-label="历史废止归档">
        <h2>历史归档</h2>
        <router-link
          v-for="cat in archivedCategories" :key="cat.slug"
          class="nav-item category is-archived"
          :class="{ active: currentCategory === cat.slug }"
          :to="{ path: '/', query: { tab: 'library', cat: cat.slug, q: route.query.q } }"
          aria-current-value=""
          :aria-current="currentCategory === cat.slug ? 'page' : undefined"
          @click="drawerOpen = false"
        >
          <span class="cat-name">{{ cat.label }}</span>
          <span class="prefix mono">{{ cat.prefix }}</span>
          <span class="count mono">{{ categoryCounts[cat.slug] }}</span>
        </router-link>
      </nav>

      <div class="rail-bottom">
        <ThemePicker />
        <section v-if="sponsors.length" class="sponsors" aria-label="赞助支持">
          <h2>赞助支持</h2>
          <a v-for="sponsor in sponsors" :key="sponsor.href" :href="sponsor.href"
             class="nav-item external" target="_blank" rel="sponsored noopener noreferrer">
            <img v-if="sponsor.logo" :src="sponsor.logo" alt="" width="22" height="22" />
            {{ sponsor.name }}
          </a>
        </section>
        <nav class="site-links" aria-label="更多网站">
          <a :href="links.gmkit" target="_blank" rel="noopener noreferrer" class="external">GMKit 官网</a>
          <a :href="links.github" target="_blank" rel="noopener noreferrer" class="external">GitHub</a>
          <a :href="links.blog" target="_blank" rel="noopener noreferrer" class="external">沐木博客</a>
          <a :href="links.api" target="_blank" rel="noopener noreferrer" class="external">尺素 API</a>
        </nav>
      </div>
    </aside>

    <div class="content" :inert="drawerOpen">
      <main><router-view /></main>
      <footer class="content-width">
        <span>密码标准库 · 仅供学习与工程参考</span>
        <a :href="links.github + '/issues'" target="_blank" rel="noopener noreferrer">反馈与纠错</a>
        <a href="https://beian.miit.gov.cn/" target="_blank" rel="noopener noreferrer">京ICP备2023009505号-2</a>
      </footer>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import SearchBar from './components/SearchBar.vue'
import ThemePicker from './components/ThemePicker.vue'
import { useManifest } from './composables/useManifest'
import { useReadingWorkspace } from './composables/useReadingWorkspace'
import { links, portalTab, sections, sponsors } from './navigation'
import { CATEGORY_OPTIONS, getCategoryMeta } from './utils/docMeta'

const route = useRoute()
const { manifest } = useManifest()
const { workspaceCount } = useReadingWorkspace()
const isDoc = computed(() => route.name === 'doc')
const activeTab = computed(() => portalTab(route.query))
const isOverview = computed(() => !isDoc.value && activeTab.value === 'overview')
const guide = computed(() => manifest.value.find(doc => doc.standardCode === 'GM/Y 5001-2025'))
const currentCategory = computed(() => !isDoc.value && activeTab.value === 'library' ? getCategoryMeta(route.query.cat)?.slug : undefined)
const categoryCounts = computed(() => {
  const counts: Record<string, number> = {}
  for (const doc of manifest.value) counts[doc.category] = (counts[doc.category] || 0) + 1
  return counts
})
const categories = computed(() => CATEGORY_OPTIONS.filter(cat => categoryCounts.value[cat.slug]))
const activeCategories = computed(() => categories.value.filter(cat => !cat.slug.endsWith('-deprecated')))
const archivedCategories = computed(() => categories.value.filter(cat => cat.slug.endsWith('-deprecated')))

const drawerOpen = ref(false)
const mobile = window.matchMedia('(max-width: 1000px)')
function closeDrawer() {
  drawerOpen.value = false
}
function onKeydown(event: KeyboardEvent) {
  if (event.key === 'Escape') closeDrawer()
}
onMounted(() => {
  mobile.addEventListener('change', closeDrawer)
  window.addEventListener('keydown', onKeydown)
})
onBeforeUnmount(() => {
  mobile.removeEventListener('change', closeDrawer)
  window.removeEventListener('keydown', onKeydown)
})
</script>

<style scoped>
.topbar, .layout {
  display: grid;
  grid-template-columns: var(--rail-width) minmax(0, 1fr);
}
.topbar {
  height: var(--topbar-height);
  position: sticky;
  top: 0;
  z-index: 50;
  align-items: center;
  background: var(--bg-canvas);
}
.topbar.reading { border-bottom: 1px solid var(--border-subtle); }
.overview .topbar-main { justify-content: flex-end; }
.guide-link { display: inline-flex; align-items: center; gap: 7px; }
.guide-link svg {
  width: 17px;
  fill: none;
  stroke: currentColor;
  stroke-linejoin: round;
  stroke-width: 1.6;
}
@media (min-width: 1001px) {
  .topbar:not(.reading) .brand {
    height: 100%;
    background: var(--bg-sidebar);
    border-right: 1px solid var(--border-subtle);
  }
  .topbar.reading {
    grid-template-columns: auto minmax(0, 1fr);
    padding-inline: max(28px, calc((100% - 1424px) / 2));
    gap: 32px;
  }
  .topbar.reading .brand { padding-left: 0; }
  .topbar.reading .topbar-main { width: 100%; margin: 0; }
}
.brand, .topbar-main, .top-links, .github, .external, .nav-item, footer {
  display: flex;
  align-items: center;
}
.brand {
  gap: 12px;
  padding-left: 28px;
  font-family: var(--font-serif);
  font-size: 22px;
  font-weight: 800;
  letter-spacing: .055em;
}
.topbar-main {
  gap: 26px;
  justify-content: space-between;
}
.top-links {
  gap: 28px;
  flex: none;
  font-size: 13.5px;
  font-weight: 500;
  color: var(--ink-secondary);
}
.github { gap: 7px; }
.github svg { width: 18px; }
.top-links .themes {
  border-left: 1px solid var(--border-subtle);
  padding-left: 18px;
}
.external { gap: 6px; }
.external::after {
  content: '';
  background: currentColor;
  width: 12px;
  height: 12px;
  mask: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16' fill='none' stroke='black' stroke-width='1.55' stroke-linejoin='round' stroke-linecap='round'%3E%3Cpath d='M3 13 13 3M4.5 3H13v8.5'/%3E%3C/svg%3E") center / contain;
  opacity: .75;
}
.top-links a:hover, footer a:hover, .site-links a:hover { color: var(--brand); }
.mobile-menu-btn, .rail-bottom .themes, .site-links a:nth-child(-n+2) { display: none; }

.layout { min-height: calc(100dvh - var(--topbar-height)); }
.reading { grid-template-columns: minmax(0, 1fr); }
.reading .sidebar { display: none; }
.sidebar {
  position: sticky;
  top: var(--topbar-height);
  height: calc(100dvh - var(--topbar-height));
  overflow-y: auto;
  overscroll-behavior: contain;
  padding: 20px 16px 22px;
  display: flex;
  flex-direction: column;
  gap: 26px;
  background: var(--bg-sidebar);
  border-right: 1px solid var(--border-subtle);
}
.sidebar nav { display: grid; gap: 2px; }
.nav-item {
  position: relative;
  border-radius: 5px;
  padding: 0 12px;
  min-height: 40px;
  font-size: 14.5px;
  gap: 11px;
  color: var(--ink-secondary);
  transition: background-color 0.14s ease, color 0.14s ease;
}
.nav-item svg, .mobile-menu-btn svg {
  width: 17px;
  flex-shrink: 0;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.65;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.nav-item svg, .count, .prefix { color: var(--ink-muted); }
.nav-item:hover {
  background: var(--surface-hover);
  color: var(--ink);
}
.nav-item.active,
.nav-item[aria-current=page] {
  background: var(--brand-soft);
  color: var(--brand);
  font-weight: 600;
}
.nav-item.active::before,
.nav-item[aria-current=page]::before {
  content: '';
  position: absolute;
  left: 0;
  top: 7px;
  bottom: 7px;
  width: 3px;
  border-radius: 2px;
  background: var(--brand);
}
.nav-item.active > *,
.nav-item[aria-current=page] > * { color: inherit; }
.count {
  margin-left: auto;
  min-width: 24px;
  text-align: right;
  font-size: 12px;
  font-variant-numeric: tabular-nums;
  color: var(--ink-faint);
}
.sidebar h2 {
  font-size: 11.5px;
  font-weight: 600;
  margin: 0 12px 6px;
  color: var(--ink-faint);
  letter-spacing: .09em;
}
.category {
  min-height: 36px;
  gap: 8px;
  font-size: 14px;
}
.cat-name {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.prefix {
  font-size: 11px;
  letter-spacing: .02em;
  color: var(--ink-faint);
  opacity: 0.85;
}
.is-archived {
  color: var(--ink-muted);
}
.categories {
  position: relative;
  padding-top: 16px;
  border-top: 1px solid var(--border-subtle);
}
.categories.archived {
  padding-top: 14px;
}
.rail-bottom {
  margin-top: auto;
  display: grid;
  gap: 18px;
}
.sponsors img { object-fit: contain; }
.sponsors .external::after { margin-left: auto; }
.sidebar .site-links {
  grid-template-columns: auto auto;
  justify-content: space-between;
  gap: 16px 8px;
  font-size: 13px;
  padding: 20px 9px 2px;
  color: var(--ink-muted);
  border-top: 1px solid var(--border-subtle);
}

.content {
  min-width: 0;
  display: flex;
  flex-direction: column;
}
main { flex: 1; }
footer {
  padding: 22px 0 28px;
  flex-wrap: wrap;
  gap: 10px 22px;
  border-top: 1px solid var(--border-subtle);
  color: var(--ink-muted);
  font-size: 12.5px;
}
footer span { margin-right: auto; }
@media (max-width: 1000px) {
  .topbar {
    grid-template-columns: auto auto minmax(0, 1fr);
    padding: 0 20px;
    gap: 10px;
  }
  .mobile-menu-btn {
    display: grid;
    place-items: center;
    background: none;
    border: none;
    width: 36px;
    height: 40px;
    cursor: pointer;
  }
  .mobile-menu-btn svg { width: 22px; }
  .brand { padding: 0 10px 0 0; }
  .topbar-main { width: 100%; gap: 16px; }
  .top-links { gap: 16px; }
  .layout { grid-template-columns: minmax(0, 1fr); }
  .sidebar, .reading .sidebar {
    display: none;
    position: fixed;
    left: 0;
    width: min(290px, 87vw);
    z-index: 40;
  }
  .sidebar.open { display: flex; }
  .backdrop {
    position: fixed;
    inset: var(--topbar-height) 0 0;
    z-index: 35;
    background: rgb(8 25 21 / 32%);
  }
  :global(body:has(.sidebar.open)) { overflow: hidden; }
}
@media (max-width: 940px) {
  .topbar:not(.overview) .external,
  .topbar:not(.overview) .guide-link { display: none; }
  .site-links a:first-child { display: flex; }
}
@media (max-width: 820px) {
  .top-links .external, .github span { display: none; }
  .site-links a:nth-child(-n+2) { display: flex; }
}
@media (max-width: 680px) {
  .topbar { padding: 0 14px 0 8px; gap: 6px; }
  .top-links .themes, .topbar:not(.overview) .brand span { display: none; }
  .overview .brand { font-size: 18px; gap: 8px; }
  .overview .top-links { gap: 12px; font-size: 13px; }
  .brand { padding-right: 4px; }
  .brand img { width: 28px; }
  .github { height: 42px; width: 30px; justify-content: center; }
  .github svg { width: 21px; }
  .topbar-main { gap: 8px; }
  .rail-bottom .themes { display: flex; }
  footer { font-size: 12px; gap: 8px 16px; }
  footer span { width: 100%; }
}
@media (max-width: 355px) {
  .guide-link svg { display: none; }
  .overview .brand { letter-spacing: .01em; }
}
@media (max-height: 810px), (max-width: 680px) {
  .sidebar { gap: 18px; padding-block: 14px; }
  .categories { padding-top: 12px; }
  .nav-item { min-height: 37px; }
  .category { min-height: 33px; }
}
</style>

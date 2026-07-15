<template>
  <div class="home">
    <header class="hero">
      <div class="hero-inner">
        <div class="hero-copy">
          <span class="eyebrow">Standards Library</span>
          <h1>密码标准文档库</h1>
          <p class="subtitle">中国商用密码国家标准、行业标准与公开文档检索。</p>
        </div>

        <div class="hero-panel">
          <SearchBar
            v-model="query"
            placeholder="搜索标准编号、名称或关键词…"
            @update:model-value="onQueryChange"
          />
          <div class="hero-stats">
            <span>{{ manifest.length }} 份文档</span>
            <span>{{ totalPages }} 页</span>
            <span v-if="latestUpdatedAt">更新于 {{ latestUpdatedAt }}</span>
          </div>
        </div>
      </div>
    </header>

    <main class="main-content">
      <CategoryFilter
        v-model="activeCategory"
        :docs="allDocs"
      />

      <div class="sort-bar">
        <div>
          <span class="result-count">{{ filteredDocs.length }} 份文档</span>
          <span v-if="query" class="query-hint">匹配 “{{ query }}”</span>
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

          <select v-model="sortBy" class="sort-select">
            <option value="code">按编号排序</option>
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
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import SearchBar from '../components/SearchBar.vue'
import CategoryFilter from '../components/CategoryFilter.vue'
import DocCard from '../components/DocCard.vue'
import DocListItem from '../components/DocListItem.vue'
import { useManifest } from '../composables/useManifest'
import { useSearch } from '../composables/useSearch'
import type { DocEntry } from '../types'

const { manifest, loading, error } = useManifest()
const { search, loadIndex } = useSearch()

const query = ref('')
const activeCategory = ref('all')
const sortBy = ref('code')
const viewMode = ref<'card' | 'list'>('card')

// 全部文档（当前分类筛选后的）
const allDocs = computed(() => manifest.value)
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

// 搜索结果 → 分类筛选 → 排序
const filteredDocs = computed(() => {
  let docs: DocEntry[] = query.value
    ? search(query.value, manifest.value)
    : [...manifest.value]

  // 分类筛选
  if (activeCategory.value !== 'all') {
    docs = docs.filter((d) => d.category === activeCategory.value)
  }

  // 排序
  docs.sort((a, b) => {
    switch (sortBy.value) {
      case 'year-desc':
        return (b.year || '0').localeCompare(a.year || '0')
      case 'year-asc':
        return (a.year || '0').localeCompare(b.year || '0')
      case 'pages':
        return b.pageCount - a.pageCount
      default: // code
        return a.standardCode.localeCompare(b.standardCode)
    }
  })

  return docs
})

function onQueryChange(val: string) {
  if (val.trim()) loadIndex()
}

// 搜索时重置分类到「全部」以展示所有结果
watch(query, (val) => {
  if (val.trim()) activeCategory.value = 'all'
})
</script>

<style scoped>
.home {
  min-height: 100vh;
}

.hero {
  border-bottom: 1px solid var(--border);
  background: var(--surface);
}

.hero-inner {
  max-width: 1240px;
  margin: 0 auto;
  padding: 34px 20px 24px;
  display: grid;
  grid-template-columns: minmax(0, 0.9fr) minmax(360px, 1.1fr);
  gap: 32px;
  align-items: end;
}

.hero-copy {
  min-width: 0;
}

.eyebrow {
  display: block;
  margin-bottom: 8px;
  font-size: 12px;
  font-weight: 700;
  color: var(--accent);
}

.hero h1 {
  font-size: clamp(30px, 4vw, 46px);
  font-weight: 760;
  line-height: 1.1;
  color: var(--text);
  margin: 0 0 12px;
}

.subtitle {
  max-width: 520px;
  font-size: 16px;
  color: var(--text-muted);
  margin: 0;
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

.hero-stats span {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.hero-stats span::before {
  content: "";
  width: 6px;
  height: 6px;
  border-radius: 999px;
  background: var(--accent);
  opacity: 0.45;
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

@media (max-width: 768px) {
  .hero-inner {
    grid-template-columns: 1fr;
    gap: 18px;
    padding: 26px 16px 20px;
  }

  .hero h1 {
    font-size: 30px;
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

  .view-toggle {
    flex: 1;
  }

  .view-toggle-btn {
    flex: 1;
  }

  .sort-select {
    flex: 1;
  }
}
</style>

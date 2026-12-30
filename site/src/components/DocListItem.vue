<template>
  <router-link :to="{ name: 'doc', params: { id: doc.id } }" class="ledger-row">
    <div class="col-code">
      <span class="cat-dot" :class="`dot-${doc.category}`" aria-hidden="true"></span>
      <span class="code-mono">{{ doc.standardCode || '—' }}</span>
    </div>

    <div class="col-title">
      <span class="title-text">{{ doc.title }}</span>
      <span v-if="isDeprecated" class="row-deprecated">废止</span>
    </div>

    <div class="col-cat">{{ shortCategory }}</div>
    <div class="col-year">{{ doc.year || '—' }}</div>
    <div class="col-pages">{{ doc.pageCount ? `${doc.pageCount} 页` : '—' }}</div>
  </router-link>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { DocEntry } from '../types'

const props = defineProps<{ doc: DocEntry }>()

const isDeprecated = computed(
  () => props.doc.category === 'gmt-deprecated' || props.doc.statusLabel === '废止'
)

const shortCategory = computed(() => {
  const map: Record<string, string> = {
    gbt: '国家标准',
    gmt: '行业标准',
    gmz: '指导性标准',
    gmy: '研究报告',
    'gmt-deprecated': '行业标准(废止)',
    public: '公开文档',
    english: '英文标准',
  }
  return map[props.doc.category] || props.doc.categoryLabel || '未分类'
})
</script>

<style scoped>
.ledger-row {
  display: grid;
  grid-template-columns: 184px minmax(0, 1fr) 112px 68px 72px;
  gap: 16px;
  align-items: center;
  padding: 11px 16px;
  background: var(--surface);
  border-bottom: 1px solid var(--border-subtle);
  transition: background-color 0.12s ease;
}

.ledger-row:last-child {
  border-bottom: none;
}

.ledger-row:hover {
  background: var(--surface-hover);
}

.col-code {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}

.cat-dot {
  width: 6px;
  height: 6px;
  border-radius: 999px;
  background: var(--brand);
  flex-shrink: 0;
}

.cat-dot.dot-gbt {
  background: var(--cat-gbt);
}

.cat-dot.dot-gmz {
  background: var(--cat-gmz);
}

.cat-dot.dot-gmy {
  background: var(--cat-gmy);
}

.cat-dot.dot-gmt-deprecated {
  background: var(--cat-deprecated);
}

.cat-dot.dot-public,
.cat-dot.dot-english {
  background: var(--ink-faint);
}

.code-mono {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: var(--text-xs);
  font-weight: var(--fw-semibold);
  color: var(--ink-secondary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.col-title {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}

.title-text {
  font-size: var(--text-base);
  font-weight: var(--fw-medium);
  color: var(--ink);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.ledger-row:hover .title-text {
  color: var(--brand);
}

.row-deprecated {
  flex-shrink: 0;
  padding: 1px 5px;
  border-radius: 4px;
  background: var(--warn-soft);
  color: var(--warn);
  font-size: var(--text-2xs);
  font-weight: var(--fw-medium);
}

.col-cat {
  font-size: var(--text-xs);
  color: var(--ink-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.col-year,
.col-pages {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: var(--text-xs);
  color: var(--ink-muted);
  text-align: right;
  white-space: nowrap;
}

@media (max-width: 820px) {
  .ledger-row {
    grid-template-columns: 1fr auto;
    gap: 4px 12px;
    padding: 12px 14px;
  }

  .col-code {
    grid-column: 1 / 2;
  }

  .col-year {
    grid-column: 2 / 3;
  }

  .col-title {
    grid-column: 1 / -1;
  }

  .title-text {
    white-space: normal;
  }

  .col-cat,
  .col-pages {
    display: none;
  }
}
</style>

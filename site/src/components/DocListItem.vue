<template>
  <router-link :to="{ name: 'doc', params: { id: doc.id } }" class="ledger-row">
    <div class="col-code">
      <span :class="['ui-badge', `tone-${catMeta.tone}`]">{{ catMeta.codePrefix }}</span>
      <span class="code-mono mono">{{ doc.standardCode || '—' }}</span>
    </div>

    <div class="col-main">
      <div class="title-line">
        <span class="title-text">{{ doc.title }}</span>
        <span
          v-for="tag in domainTags"
          :key="tag.label"
          :class="['row-tag', `tone-${tag.tone}`]"
        >
          {{ tag.label }}
        </span>
        <span v-if="isLatest && !isDeprecated" class="row-tag tone-green">{{ doc.year === '2026' ? '2026 新版' : '2025 新版' }}</span>
        <span v-if="annotationCount > 0" class="row-tag tone-blue">✎ {{ annotationCount }} 批注</span>
      </div>
      <div v-if="subMetaText" class="sub-line">{{ subMetaText }}</div>
    </div>

    <div class="col-status">
      <span v-if="isDeprecated" class="ui-badge tone-amber">
        <i class="ui-badge-dot"></i>废止
      </span>
      <span v-else class="ui-badge tone-green">
        <i class="ui-badge-dot"></i>现行
      </span>
    </div>

    <div class="col-date mono">{{ doc.publishDate || doc.year || '—' }}</div>
    <div class="col-pages mono">{{ doc.pageCount ? `${doc.pageCount} 页` : '—' }}</div>
  </router-link>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { DocEntry } from '../types'
import {
  detectDomainTags,
  getCategoryMeta,
  isDeprecatedDoc,
  isLatest2025Doc,
} from '../utils/docMeta'
import { useReadingWorkspace } from '../composables/useReadingWorkspace'

const props = defineProps<{ doc: DocEntry }>()
const { annotationCounts } = useReadingWorkspace()

const catMeta = computed(() => getCategoryMeta(props.doc.category))
const isDeprecated = computed(() => isDeprecatedDoc(props.doc))
const isLatest = computed(() => isLatest2025Doc(props.doc))
const domainTags = computed(() => detectDomainTags(props.doc, 2))
const annotationCount = computed(() => annotationCounts.value[props.doc.id] || 0)

const subMetaText = computed(() => {
  const parts: string[] = []
  if (props.doc.workingGroupLabel) parts.push(props.doc.workingGroupLabel)
  if (props.doc.draftingOrg) parts.push(`起草：${props.doc.draftingOrg}`)
  else if (props.doc.titleEn) parts.push(props.doc.titleEn)
  return parts.join(' · ')
})
</script>

<style scoped>
.ledger-row {
  display: grid;
  grid-template-columns: 214px minmax(0, 1fr) 82px 104px 72px;
  gap: 14px;
  align-items: center;
  padding: 12px 16px;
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

.col-code .ui-badge {
  height: 20px;
  padding: 0 6px;
  font-size: 11px;
  flex-shrink: 0;
}

.code-mono {
  font-size: var(--text-xs);
  font-weight: var(--fw-semibold);
  color: var(--ink-secondary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.col-main {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.title-line {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
  min-width: 0;
}

.title-text {
  font-size: var(--text-base);
  font-weight: var(--fw-semibold);
  color: var(--ink);
}

.ledger-row:hover .title-text {
  color: var(--brand);
}

.row-tag {
  padding: 1px 6px;
  border-radius: 4px;
  border: 1px solid transparent;
  font-size: 11px;
  font-weight: var(--fw-semibold);
  line-height: 1.35;
}

.sub-line {
  font-size: 12px;
  color: var(--ink-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.col-status {
  display: flex;
  justify-content: flex-start;
}

.col-date,
.col-pages {
  font-size: var(--text-xs);
  color: var(--ink-muted);
  text-align: right;
  white-space: nowrap;
}

@media (max-width: 900px) {
  .ledger-row {
    grid-template-columns: 1fr auto;
    gap: 5px 10px;
    padding: 12px 14px;
  }

  .col-code {
    grid-column: 1 / 2;
  }

  .col-status {
    grid-column: 2 / 3;
    justify-content: flex-end;
  }

  .col-main {
    grid-column: 1 / -1;
  }

  .col-date,
  .col-pages {
    display: none;
  }
}
</style>

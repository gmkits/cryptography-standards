<template>
  <router-link :to="{ name: 'doc', params: { id: doc.id } }" class="ledger-row">
    <span class="code mono">{{ doc.standardCode || doc.categoryLabel }}</span>
    <div class="title">
      <span v-if="isDeprecatedDoc(doc)" class="deprecated">已废止</span>
      {{ doc.title }}
      <span v-if="notes" class="notes">{{ notes }} 条批注</span>
      <div v-if="!compact && details" class="details" :title="details">{{ details }}</div>
    </div>
    <time class="date tabular">{{ doc.publishDate || doc.year || '—' }}</time>
    <span class="pages tabular">
      <template v-if="progress">读至 {{ progress }} 页</template>
      <template v-else-if="doc.pageCount">{{ doc.pageCount }} 页</template>
      <template v-else>PDF</template>
    </span>
  </router-link>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { DocEntry } from '../types'
import { isDeprecatedDoc } from '../utils/docMeta'
import { useReadingWorkspace } from '../composables/useReadingWorkspace'

const props = defineProps<{ doc: DocEntry; compact?: boolean }>()
const { annotationCounts, getLastRead } = useReadingWorkspace()
const notes = computed(() => annotationCounts.value[props.doc.id])
const progress = computed(() => getLastRead(props.doc.id)?.page)
const details = computed(() => {
  const d = props.doc
  return [d.workingGroupLabel, d.draftingOrg || d.titleEn].filter(Boolean).join(' · ')
})
</script>

<style scoped>
.ledger-row {
  align-items: center;
  border-bottom: 1px solid var(--border-subtle);
  padding-block: 17px;
}
.ledger-row:hover, .ledger-row:focus-visible {
  background: var(--surface-soft);
  box-shadow: 10px 0 var(--surface-soft), -10px 0 var(--surface-soft);
}
.ledger-row:hover .title { color: var(--brand); }
.code { font-size: 13px; font-weight: 500; color: var(--ink-secondary); }
.title { min-width: 0; overflow-wrap: anywhere; font-size: 15px; }
.details {
  margin-top: 4px;
  color: var(--ink-muted);
  font-size: 13px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.deprecated, .notes {
  font-size: 12px;
  white-space: nowrap;
  margin-right: 6px;
  color: var(--warn);
}
.notes { margin-left: 6px; color: var(--brand); }
.date, .pages {
  font-size: 13px;
  color: var(--ink-muted);
  text-align: right;
  white-space: nowrap;
}
@media (max-width: 760px) {
  .title { grid-column: 1 / -1; }
  .pages { grid-column: 2; grid-row: 1; }
  .date { display: none; }
  .code, .pages { font-size: 12px; }
  .details { font-size: 12px; }
}
</style>

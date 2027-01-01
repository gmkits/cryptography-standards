<template>
  <div v-if="covers" class="card-grid">
    <DocCard v-for="doc in docs" :key="doc.id" :doc="doc" />
  </div>
  <div v-else class="ledger">
    <div class="ledger-head" aria-hidden="true">
      <span>标准编号</span>
      <span>标准名称</span>
      <span>发布时间</span>
      <span>页数</span>
    </div>
    <DocListItem v-for="doc in docs" :key="doc.id" :doc="doc" :compact="compact" />
  </div>
</template>

<script setup lang="ts">
import type { DocEntry } from '../types'
import DocCard from './DocCard.vue'
import DocListItem from './DocListItem.vue'

defineProps<{ docs: DocEntry[]; covers?: boolean; compact?: boolean }>()
</script>

<style scoped>
.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(174px, 1fr));
  gap: 32px 24px;
}
.ledger-head, .ledger-row {
  display: grid;
  grid-template-columns: clamp(166px, 15vw, 208px) minmax(0, 1fr) 96px 76px;
  column-gap: 16px;
}
.ledger-head {
  padding-block: 9px 12px;
  font-size: 13px;
  color: var(--ink-muted);
  border-bottom: 1px solid var(--border);
}
.ledger-head span:nth-last-child(-n+2) { text-align: right; }
@media (max-width: 760px) {
  .ledger-head { display: none; }
  .ledger { border-top: 1px solid var(--border-subtle); }
  .ledger-row { grid-template-columns: 1fr auto; gap: 6px; }
}
@media (max-width: 640px) {
  .card-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 22px 14px; }
}
</style>

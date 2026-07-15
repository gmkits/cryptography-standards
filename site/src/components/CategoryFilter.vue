<template>
  <div class="category-filter">
    <button
      v-for="opt in options"
      :key="opt.slug"
      :class="['filter-btn', { active: modelValue === opt.slug }]"
      @click="$emit('update:modelValue', opt.slug)"
    >
      {{ opt.label }}
      <span v-if="counts[opt.slug] !== undefined" class="count">{{ counts[opt.slug] }}</span>
    </button>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { DocEntry } from '../types'
import { CATEGORY_OPTIONS } from '../types'

const props = defineProps<{
  modelValue: string
  docs: DocEntry[]
}>()

defineEmits<{
  'update:modelValue': [value: string]
}>()

const options = CATEGORY_OPTIONS

const counts = computed(() => {
  const m: Record<string, number> = { all: props.docs.length }
  for (const doc of props.docs) {
    m[doc.category] = (m[doc.category] || 0) + 1
  }
  return m
})
</script>

<style scoped>
.category-filter {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  justify-content: flex-start;
  padding: 12px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--surface);
  box-shadow: var(--shadow-sm);
}

.filter-btn {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  border: 1px solid transparent;
  background: var(--surface-soft);
  color: var(--text-muted);
  padding: 7px 11px;
  border-radius: 7px;
  font-size: 13px;
  font-weight: 650;
  cursor: pointer;
  transition: border-color 0.2s, background-color 0.2s, color 0.2s;
  white-space: nowrap;
}

.filter-btn:hover {
  border-color: var(--border-strong);
  color: var(--text);
}

.filter-btn.active {
  background: var(--accent-soft);
  border-color: rgba(15, 118, 110, 0.24);
  color: var(--accent-strong);
}

.count {
  min-width: 22px;
  height: 20px;
  padding: 0 6px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 999px;
  background: var(--surface);
  color: var(--text-subtle);
  font-size: 12px;
  font-weight: 700;
}

.filter-btn.active .count {
  color: var(--accent);
}
</style>

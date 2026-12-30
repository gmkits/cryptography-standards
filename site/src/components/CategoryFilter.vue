<template>
  <nav class="category-tabs" aria-label="标准分类筛选">
    <button
      v-for="opt in options"
      :key="opt.slug"
      type="button"
      :class="['tab-btn', { active: modelValue === opt.slug }]"
      @click="$emit('update:modelValue', opt.slug)"
    >
      <span class="tab-label">{{ opt.label }}</span>
      <span v-if="counts[opt.slug] !== undefined" class="tab-count">{{ counts[opt.slug] }}</span>
    </button>
  </nav>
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
.category-tabs {
  display: flex;
  align-items: center;
  gap: 4px;
  overflow-x: auto;
  scrollbar-width: none;
  border-bottom: 1px solid var(--border-subtle);
}

.category-tabs::-webkit-scrollbar {
  display: none;
}

.tab-btn {
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 42px;
  padding: 0 13px;
  border: none;
  background: transparent;
  color: var(--ink-muted);
  font-size: var(--text-base);
  font-weight: var(--fw-medium);
  white-space: nowrap;
  cursor: pointer;
  transition: color 0.15s ease;
}

.tab-btn::after {
  content: "";
  position: absolute;
  left: 10px;
  right: 10px;
  bottom: -1px;
  height: 2px;
  border-radius: 2px 2px 0 0;
  background: transparent;
  transition: background-color 0.15s ease;
}

.tab-btn:hover {
  color: var(--ink);
}

.tab-btn.active {
  color: var(--brand);
  font-weight: var(--fw-semibold);
}

.tab-btn.active::after {
  background: var(--brand);
}

.tab-count {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: var(--text-2xs);
  font-weight: var(--fw-medium);
  color: var(--ink-faint);
}

.tab-btn.active .tab-count {
  color: var(--brand);
}
</style>

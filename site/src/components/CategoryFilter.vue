<template>
  <nav class="cat-pills" aria-label="标准分类筛选">
    <button
      v-for="opt in enrichedOptions"
      :key="opt.slug"
      type="button"
      :class="['cat-pill', { active: modelValue === opt.slug }]"
      @click="$emit('update:modelValue', opt.slug)"
    >
      <span v-if="opt.tone" class="pill-dot" :class="`dot-${opt.tone}`"></span>
      <span>{{ opt.shortLabel }}</span>
      <span v-if="counts[opt.slug] !== undefined" class="pill-count mono">{{ counts[opt.slug] }}</span>
    </button>
  </nav>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { DocEntry } from '../types'
import { CATEGORY_OPTIONS } from '../types'
import { getCategoryMeta } from '../utils/docMeta'

const props = defineProps<{
  modelValue: string
  docs: DocEntry[]
}>()

defineEmits<{
  'update:modelValue': [value: string]
}>()

const counts = computed(() => {
  const m: Record<string, number> = { all: props.docs.length }
  for (const doc of props.docs) {
    m[doc.category] = (m[doc.category] || 0) + 1
  }
  return m
})

const enrichedOptions = computed(() =>
  CATEGORY_OPTIONS.filter(
    (opt) =>
      opt.slug !== 'gbt-deprecated' ||
      (counts.value['gbt-deprecated'] || 0) > 0 ||
      props.modelValue === 'gbt-deprecated'
  ).map((opt) => {
    if (opt.slug === 'all') {
      return { slug: 'all', shortLabel: '全部类别', tone: '' }
    }
    const meta = getCategoryMeta(opt.slug)
    return { slug: opt.slug, shortLabel: meta.shortBadge, tone: meta.tone }
  })
)
</script>

<style scoped>
.cat-pills {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.cat-pill {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  height: 34px;
  padding: 0 12px;
  border: 1px solid var(--border);
  border-radius: 9px;
  background: var(--surface);
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  white-space: nowrap;
  cursor: pointer;
  transition: all 0.14s ease;
}

.cat-pill:hover {
  border-color: var(--border-strong);
  background: var(--surface-hover);
  color: var(--ink);
}

.cat-pill.active {
  border-color: var(--brand);
  background: var(--brand-soft);
  color: var(--brand);
  font-weight: var(--fw-semibold);
}

.pill-dot {
  width: 7px;
  height: 7px;
  border-radius: 999px;
}

.dot-blue { background: var(--tone-blue); }
.dot-green { background: var(--tone-green); }
.dot-indigo { background: var(--tone-indigo); }
.dot-cyan { background: var(--tone-cyan); }
.dot-amber { background: var(--tone-amber); }
.dot-purple { background: var(--tone-purple); }
.dot-slate { background: var(--tone-slate); }

.pill-count {
  padding: 1px 6px;
  border-radius: 999px;
  background: var(--bg-subtle);
  font-size: 11px;
  color: var(--ink-muted);
}

.cat-pill.active .pill-count {
  background: rgba(15, 107, 97, 0.14);
  color: var(--brand);
}
</style>

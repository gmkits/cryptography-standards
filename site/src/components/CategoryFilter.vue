<template>
  <select
    aria-label="筛选标准分类" :value="modelValue"
    @change="$emit('update:modelValue', ($event.target as HTMLSelectElement).value)"
  >
    <option value="all">全部分类 ({{ docs.length }})</option>
    <option v-for="cat in CATEGORY_OPTIONS" :key="cat.slug" :value="cat.slug">
      {{ cat.label }} ({{ counts[cat.slug] || 0 }})
    </option>
  </select>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { DocEntry } from '../types'
import { CATEGORY_OPTIONS } from '../utils/docMeta'

const props = defineProps<{ modelValue: string; docs: DocEntry[] }>()
defineEmits<{ 'update:modelValue': [value: string] }>()

const counts = computed(() => {
  const result: Record<string, number> = {}
  for (const doc of props.docs) result[doc.category] = (result[doc.category] || 0) + 1
  return result
})
</script>

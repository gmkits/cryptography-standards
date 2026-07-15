<template>
  <div class="search-bar">
    <div class="search-icon" aria-hidden="true"></div>
    <input
      ref="inputRef"
      type="text"
      :value="modelValue"
      :placeholder="placeholder"
      @input="$emit('update:modelValue', ($event.target as HTMLInputElement).value)"
      @keydown.escape="$emit('update:modelValue', '')"
    />
    <button
      v-if="modelValue"
      class="clear-btn"
      @click="$emit('update:modelValue', '')"
    >
      ✕
    </button>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'

defineProps<{
  modelValue: string
  placeholder?: string
}>()

defineEmits<{
  'update:modelValue': [value: string]
}>()

const inputRef = ref<HTMLInputElement>()

onMounted(() => {
  // 桌面端自动聚焦
  if (window.innerWidth > 768) {
    inputRef.value?.focus()
  }
})
</script>

<style scoped>
.search-bar {
  display: flex;
  align-items: center;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 0 14px;
  height: 54px;
  width: 100%;
  box-shadow: var(--shadow-sm);
  transition: border-color 0.2s, box-shadow 0.2s;
}

.search-bar:focus-within {
  border-color: var(--accent);
  box-shadow: 0 0 0 4px rgba(15, 118, 110, 0.12);
}

.search-icon {
  position: relative;
  width: 18px;
  height: 18px;
  margin-right: 12px;
  flex: 0 0 auto;
}

.search-icon::before {
  content: "";
  position: absolute;
  inset: 1px 4px 4px 1px;
  border: 2px solid var(--text-subtle);
  border-radius: 999px;
}

.search-icon::after {
  content: "";
  position: absolute;
  right: 1px;
  bottom: 1px;
  width: 7px;
  height: 2px;
  border-radius: 999px;
  background: var(--text-subtle);
  transform: rotate(45deg);
  transform-origin: center;
}

input {
  flex: 1;
  border: none;
  outline: none;
  font-size: 15px;
  background: transparent;
  color: var(--text);
}

input::placeholder {
  color: var(--text-subtle);
}

.clear-btn {
  border: none;
  background: var(--surface-soft);
  border-radius: 999px;
  font-size: 13px;
  cursor: pointer;
  color: var(--text-subtle);
  width: 28px;
  height: 28px;
  line-height: 1;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.clear-btn:hover {
  color: var(--text);
  background: #eef2f6;
}
</style>

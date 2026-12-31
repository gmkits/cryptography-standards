<template>
  <div class="search-bar">
    <svg class="search-icon" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <circle cx="8" cy="8" r="5.25" />
      <path d="M12 12l3.5 3.5" />
    </svg>
    <input
      ref="inputRef"
      name="library-search"
      aria-label="检索标准文献"
      type="text"
      :value="modelValue"
      :placeholder="placeholder"
      autocomplete="off"
      spellcheck="false"
      @input="$emit('update:modelValue', ($event.target as HTMLInputElement).value)"
      @keydown.escape="handleEscape"
    />
    <button
      v-if="modelValue"
      type="button"
      class="clear-btn"
      aria-label="清空搜索词"
      @click="clearInput"
    >
      <svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true">
        <path d="M3.5 3.5l7 7M10.5 3.5l-7 7" />
      </svg>
    </button>
    <kbd v-else class="shortcut-hint" aria-hidden="true">/</kbd>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount } from 'vue'

defineProps<{
  modelValue: string
  placeholder?: string
}>()

const emit = defineEmits<{
  'update:modelValue': [value: string]
}>()

const inputRef = ref<HTMLInputElement>()

function clearInput() {
  emit('update:modelValue', '')
  inputRef.value?.focus()
}

function handleEscape() {
  emit('update:modelValue', '')
  inputRef.value?.blur()
}

function onGlobalKeydown(e: KeyboardEvent) {
  if (e.key !== '/' || e.metaKey || e.ctrlKey || e.altKey) return
  const tag = (e.target as HTMLElement | null)?.tagName
  if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || (e.target as HTMLElement | null)?.isContentEditable) {
    return
  }
  e.preventDefault()
  inputRef.value?.focus()
}

onMounted(() => {
  window.addEventListener('keydown', onGlobalKeydown)
})

onBeforeUnmount(() => {
  window.removeEventListener('keydown', onGlobalKeydown)
})
</script>

<style scoped>
.search-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  height: 46px;
  padding: 0 15px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  box-shadow: var(--shadow-xs);
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

.search-bar:focus-within {
  border-color: var(--brand);
  box-shadow: 0 0 0 3px rgba(13, 101, 93, 0.1);
}

.search-icon {
  width: 16px;
  height: 16px;
  color: var(--ink-faint);
  flex-shrink: 0;
  transition: color 0.15s ease;
}

.search-bar:focus-within .search-icon {
  color: var(--brand);
}

input {
  flex: 1;
  min-width: 0;
  border: none;
  outline: none;
  background: transparent;
  font-size: var(--text-base);
  color: var(--ink);
}

input::placeholder {
  color: var(--ink-faint);
}

.shortcut-hint {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 20px;
  height: 20px;
  padding: 0 5px;
  border: 1px solid var(--border);
  border-radius: 4px;
  background: var(--surface-soft);
  font-size: var(--text-2xs);
  color: var(--ink-faint);
  user-select: none;
}

.clear-btn {
  width: 24px;
  height: 24px;
  border: none;
  border-radius: 4px;
  background: transparent;
  color: var(--ink-faint);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background-color 0.15s ease, color 0.15s ease;
}

.clear-btn svg {
  width: 13px;
  height: 13px;
}

.clear-btn:hover {
  background: var(--bg-subtle);
  color: var(--ink);
}

@media (max-width: 640px) {
  .shortcut-hint {
    display: none;
  }
}
</style>

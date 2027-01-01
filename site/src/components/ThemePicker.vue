<template>
  <div class="themes" role="group" aria-label="阅读主题">
    <button
      v-for="opt in themes" :key="opt.id"
      type="button" :title="opt.label" :aria-label="opt.label"
      :aria-pressed="theme === opt.id" @click="setTheme(opt.id)"
    >
      <svg viewBox="0 0 24 24" aria-hidden="true"><path :d="opt.path" /></svg>
      <span>{{ opt.label }}</span>
    </button>
  </div>
</template>

<script setup lang="ts">
import { useReadingWorkspace } from '../composables/useReadingWorkspace'

const { theme, setTheme } = useReadingWorkspace()
const themes = [
  { id: 'daylight', label: '日光', path: 'M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.4 1.4m11.2 11.2L19 19M5 19l1.4-1.4M17.6 6.4 19 5' },
  { id: 'celadon', label: '青瓷', path: 'M5.5 18.5C-2 1.5 15 7.5 20 3c2.5 12-3 20-14.5 15.5ZM3 21l11-11' },
  { id: 'ink', label: '暗夜', path: 'M21 13A9 9 0 0 1 11 3a9 9 0 1 0 10 10Z' },
] as const
</script>

<style scoped>
.themes, button {
  display: flex;
  align-items: center;
  gap: 4px;
}
button {
  justify-content: center;
  border: none;
  background: none;
  border-radius: 50%;
  height: 32px;
  width: 32px;
  color: var(--ink-muted);
  cursor: pointer;
}
button:hover { background: var(--surface-hover); }
button[aria-pressed=true] { color: var(--ink); background: var(--bg-subtle); }
svg {
  width: 17px;
  stroke: currentColor;
  stroke-width: 1.7;
  stroke-linejoin: round;
  stroke-linecap: round;
  fill: none;
}
span { display: none; }
@media (max-width: 680px) {
  button { flex: 1; height: 40px; border-radius: 4px; }
  span { display: inline; font-size: 13px; }
}
</style>

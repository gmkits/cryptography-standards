<template>
  <form
    class="search-bar" :class="{ prominent: suggestions }" role="search"
    @submit.prevent="submit" @keydown.esc="clear"
  >
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <circle cx="10.5" cy="10.5" r="7.5" />
      <path d="m16 16 5 5" />
    </svg>
    <input
      ref="input"
      v-model="text"
      type="search"
      name="global-search"
      aria-label="检索标准文献"
      placeholder="搜索标准号、算法或关键词"
      autocomplete="off"
      spellcheck="false"
      @input="onInput"
      @keydown.down="focusFirstResult"
    />
    <button v-if="text" type="button" aria-label="清空搜索" @click="clear">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 6 12 12M6 18 18 6" /></svg>
    </button>
    <kbd v-else aria-hidden="true">{{ shortcut }}</kbd>
    <button v-if="suggestions" class="submit" type="submit">检索</button>
    <nav v-if="suggestions && text.trim()" ref="preview" class="preview" aria-label="匹配的标准" @keydown="moveFocus">
      <router-link
        v-for="doc in matches.slice(0, 4)" :key="doc.id" :to="{ name: 'doc', params: { id: doc.id } }"
        @mousedown.prevent
      >
        <span class="mono">{{ doc.standardCode || doc.categoryLabel }}</span>
        <span>{{ doc.title }}</span>
      </router-link>
      <span v-if="indexLoading" role="status">正在检索…</span>
      <router-link v-else-if="matches.length" class="all-results" aria-current-value="false"
        :to="{ path: '/', query: { tab: 'library', q: text.trim() } }" @mousedown.prevent>
        查看全部 {{ matches.length }} 份结果 →
      </router-link>
      <span v-else role="status">没有匹配的标准，请试试标准号或其他关键词。</span>
    </nav>
  </form>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getCategoryMeta, orderSeries } from '../utils/docMeta'
import { useSearch } from '../composables/useSearch'
import type { DocEntry } from '../types'

const props = defineProps<{ suggestions?: DocEntry[] }>()
const preview = ref<HTMLElement>()
const { search: matchDocs, indexLoading } = useSearch()
const route = useRoute()
const router = useRouter()
const input = ref<HTMLInputElement>()
const text = ref('')
const matches = computed(() => props.suggestions && text.value.trim()
  ? orderSeries(matchDocs(text.value, props.suggestions), text.value) : []
)
const shortcut = /Mac|iPhone|iPad/.test(navigator.platform) ? '⌘ K' : 'Ctrl K'

watch(() => route.query.q, q => {
  const next = typeof q === 'string' ? q : ''
  // 输入多词检索时保留尚未跟上第二个词的空格。
  if (text.value.trim() !== next) text.value = next
}, { immediate: true })

function search(q: string) {
  const cat = getCategoryMeta(route.query.cat)?.slug
  const query = { tab: 'library', ...(q && { q }), ...(cat && { cat }) }
  if (props.suggestions || route.name === 'doc') router.push({ path: '/', query })
  else router.replace({ path: '/', query })
}

function onInput(e: Event) {
  if (props.suggestions || (e as InputEvent).isComposing) return
  const q = (e.target as HTMLInputElement).value.trim()
  if (q || route.query.q) search(q)
}

function focusFirstResult(e: KeyboardEvent) {
  const first = preview.value?.querySelector('a')
  if (!first || e.isComposing) return
  e.preventDefault()
  first.focus()
}

function moveFocus(e: KeyboardEvent) {
  if (!(e.target instanceof HTMLAnchorElement)) return
  if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return
  e.preventDefault()
  const next = e.key === 'ArrowDown' ? e.target.nextElementSibling : e.target.previousElementSibling
  if (next instanceof HTMLAnchorElement) next.focus()
  else input.value?.focus()
}

function clear() {
  text.value = ''
  if (route.query.q) search('')
  input.value?.focus()
}

function submit() {
  search(text.value.trim())
  input.value?.blur()
}

function focusSearch(e: KeyboardEvent) {
  const el = e.target
  if (!(el instanceof HTMLElement) || el.closest('.sidebar.open')) return
  const slash = e.key === '/' && !e.metaKey && !e.ctrlKey && !e.altKey
    && !el.isContentEditable && !el.matches('input, textarea, select')
  if (slash || ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k')) {
    e.preventDefault()
    if (props.suggestions) input.value?.form?.scrollIntoView({ block: 'nearest' })
    input.value?.focus()
    input.value?.select()
  }
}

onMounted(() => window.addEventListener('keydown', focusSearch))
onBeforeUnmount(() => window.removeEventListener('keydown', focusSearch))
</script>

<style scoped>
.search-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  width: min(100%, 480px);
  min-width: 0;
  height: 38px;
  padding: 0 12px;
  color: var(--ink-muted);
  background: var(--surface);
  border: 1px solid var(--border-subtle);
  border-radius: 6px;
}
.search-bar:focus-within {
  border-color: var(--brand);
  box-shadow: 0 0 0 3px var(--brand-soft);
  background: var(--surface);
}
svg {
  width: 17px;
  flex: none;
  stroke: currentColor;
  stroke-width: 1.8;
  stroke-linecap: round;
  fill: none;
}
input {
  flex: 1;
  min-width: 0;
  border: 0;
  background: transparent;
  font-size: 14px;
  color: var(--ink);
}
input:focus-visible { outline: none; }
input::-webkit-search-cancel-button { display: none; }
input::placeholder { color: var(--ink-muted); }
kbd {
  padding: 0 5px;
  font: 12px/20px var(--font-sans);
  border: 1px solid var(--border);
  border-radius: 4px;
  white-space: nowrap;
}
button {
  background: none;
  border: 0;
  padding: 4px;
  cursor: pointer;
}
.prominent {
  position: relative;
  width: 100%;
  height: 54px;
  gap: 12px;
  padding: 5px 5px 5px 18px;
  background: var(--surface);
  border-color: var(--border);
  border-radius: 7px;
  box-shadow: 0 3px 8px #33271b08, 0 1px 2px #463a3010;
  scroll-margin-top: calc(var(--topbar-height) + 20px);
}
.prominent:focus-within { border-color: var(--ink-muted); }
.prominent > svg { width: 20px; }
.prominent input { font-size: 15px; }
.submit {
  height: 100%;
  padding: 0 21px;
  border-radius: 4px;
  flex: none;
  color: var(--bg-canvas);
  background: var(--ink);
  font-size: 15px;
  letter-spacing: .06em;
}
.submit:hover { background: var(--ink-secondary); }
.preview {
  display: none;
  position: absolute;
  z-index: 5;
  inset: calc(100% + 6px) -1px auto;
  max-height: min(400px, 50dvh);
  overflow: auto;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 7px;
  box-shadow: var(--shadow-md);
  font-size: 14px;
}
.prominent:focus-within .preview { display: block; }
.preview > * {
  display: flex;
  align-items: baseline;
  gap: 16px;
  padding: 14px 18px;
}
.preview a { color: var(--ink); }
.preview a:hover, .preview a:focus-visible { background: var(--surface-hover); outline-offset: -2px; }
.preview a > span:last-child { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.preview .mono { color: var(--ink-muted); font-size: 12px; flex: none; }
.preview .all-results { color: var(--brand); border-top: 1px solid var(--border-subtle); }
@media (max-width: 820px) {
  kbd { display: none; }
  .search-bar { gap: 7px; padding-inline: 10px; }
  input { font-size: 16px; }
  input::placeholder { font-size: 13px; }
}
@media (max-width: 360px) {
  input::placeholder { font-size: 12px; }
  .search-bar { padding-inline: 6px; }
}
@media (max-width: 680px) {
  .preview > * { display: grid; grid-template-columns: minmax(0, 1fr); gap: 2px; padding: 10px 12px; }
  .prominent { gap: 8px; height: 48px; padding: 4px 4px 4px 12px; }
  .prominent .submit { padding-inline: 15px; font-size: 14px; }
  .prominent input { font-size: 16px; }
  .prominent input::placeholder { font-size: 14px; }
}
</style>

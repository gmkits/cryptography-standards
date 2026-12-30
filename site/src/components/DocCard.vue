<template>
  <router-link :to="{ name: 'doc', params: { id: doc.id } }" class="doc-card">
    <div class="cover-stage">
      <img
        v-if="!coverFailed"
        :src="resolveCoverUrl(doc)"
        :alt="doc.title"
        loading="lazy"
        class="cover-sheet"
        @error="coverFailed = true"
      />
      <div v-else class="cover-fallback" aria-hidden="true">
        <span class="fallback-code">{{ doc.standardCode || doc.categoryLabel }}</span>
        <span class="fallback-title">{{ doc.title }}</span>
      </div>
      <span v-if="isDeprecated" class="deprecated-tag">废止</span>
    </div>

    <div class="card-body">
      <div class="code-line">
        <span class="code-text" :class="`cat-${doc.category}`">
          {{ doc.standardCode || doc.categoryLabel || '标准文献' }}
        </span>
      </div>
      <h3 class="card-title" :title="doc.title">{{ doc.title }}</h3>
      <div class="card-foot">
        <span class="foot-cat">{{ shortCategory }}</span>
        <span class="foot-num">
          <template v-if="doc.year">{{ doc.year }}</template>
          <template v-if="doc.year && doc.pageCount"> · </template>
          <template v-if="doc.pageCount">{{ doc.pageCount }}P</template>
        </span>
      </div>
    </div>
  </router-link>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import type { DocEntry } from '../types'
import { resolveCoverUrl } from '../utils/s3'

const props = defineProps<{ doc: DocEntry }>()
const coverFailed = ref(false)

const isDeprecated = computed(
  () => props.doc.category === 'gmt-deprecated' || props.doc.statusLabel === '废止'
)

const shortCategory = computed(() => {
  const map: Record<string, string> = {
    gbt: '国家标准',
    gmt: '行业标准',
    gmz: '指导性标准',
    gmy: '研究报告',
    'gmt-deprecated': '历史标准',
    public: '公开文档',
    english: '英文标准',
  }
  return map[props.doc.category] || props.doc.categoryLabel || '标准'
})
</script>

<style scoped>
.doc-card {
  display: flex;
  flex-direction: column;
  background: var(--surface);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  overflow: hidden;
  transition: border-color 0.16s ease, box-shadow 0.16s ease, transform 0.16s ease;
}

.doc-card:hover {
  border-color: var(--border-strong);
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
}

.cover-stage {
  position: relative;
  width: 100%;
  aspect-ratio: 210 / 282;
  padding: 12px 14px;
  background: var(--bg-subtle);
  border-bottom: 1px solid var(--border-subtle);
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.cover-sheet {
  width: 100%;
  height: 100%;
  object-fit: contain;
  background: #ffffff;
  border-radius: 2px;
  box-shadow: 0 2px 8px rgba(15, 23, 42, 0.08), 0 0 0 1px rgba(15, 23, 42, 0.05);
}

.cover-fallback {
  width: 100%;
  height: 100%;
  padding: 16px 12px;
  background: #ffffff;
  border-radius: 2px;
  box-shadow: 0 1px 4px rgba(15, 23, 42, 0.06), 0 0 0 1px rgba(15, 23, 42, 0.05);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.fallback-code {
  font-family: var(--font-mono);
  font-size: var(--text-2xs);
  font-weight: var(--fw-semibold);
  color: var(--ink-muted);
}

.fallback-title {
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 4;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.deprecated-tag {
  position: absolute;
  top: 8px;
  right: 8px;
  padding: 1px 6px;
  border-radius: 4px;
  background: rgba(146, 64, 14, 0.9);
  color: #ffffff;
  font-size: var(--text-2xs);
  font-weight: var(--fw-medium);
  line-height: 1.4;
}

.card-body {
  padding: 12px 13px 13px;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.code-line {
  display: flex;
  align-items: center;
  min-width: 0;
}

.code-text {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: var(--text-xs);
  font-weight: var(--fw-semibold);
  color: var(--brand);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.code-text.cat-gbt {
  color: var(--cat-gbt);
}

.code-text.cat-gmz {
  color: var(--cat-gmz);
}

.code-text.cat-gmy {
  color: var(--cat-gmy);
}

.code-text.cat-gmt-deprecated {
  color: var(--cat-deprecated);
}

.code-text.cat-public,
.code-text.cat-english {
  color: var(--ink-secondary);
}

.card-title {
  font-size: var(--text-sm);
  font-weight: var(--fw-medium);
  line-height: 1.48;
  color: var(--ink);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  min-height: calc(13px * 1.48 * 2);
}

.card-foot {
  margin-top: auto;
  padding-top: 6px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  font-size: var(--text-2xs);
  color: var(--ink-faint);
}

.foot-cat {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.foot-num {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  flex-shrink: 0;
}
</style>

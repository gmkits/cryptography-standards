<template>
  <router-link :to="{ name: 'doc', params: { id: doc.id } }" class="doc-card">
    <div class="cover-stage">
      <!-- 左上分类标识 + 右上状态/批注标识 -->
      <div class="stage-badges">
        <span :class="['ui-badge', `tone-${catMeta.tone}`]">{{ catMeta.shortBadge }}</span>
        <div class="stage-badges-right">
          <span v-if="annotationCount > 0" class="ui-badge tone-blue">✎ {{ annotationCount }}</span>
          <span v-else-if="isDeprecated" class="ui-badge tone-amber">废止</span>
          <span v-else-if="isLatest" class="ui-badge tone-green">{{ doc.year === '2026' ? '2026 新版' : '2025 新版' }}</span>
        </div>
      </div>

      <img
        v-if="!coverFailed"
        :src="resolveCoverUrl(doc)"
        :alt="doc.title"
        loading="lazy"
        class="cover-sheet"
        @error="coverFailed = true"
      />
      <div v-else class="cover-fallback" aria-hidden="true">
        <span class="fallback-code mono">{{ doc.standardCode || catMeta.shortBadge }}</span>
        <span class="fallback-title">{{ doc.title }}</span>
      </div>
    </div>

    <div class="card-body">
      <div class="code-row">
        <span class="code-text mono">{{ doc.standardCode || catMeta.codePrefix }}</span>
        <span
          v-for="tag in domainTags"
          :key="tag.label"
          :class="['mini-tag', `tone-${tag.tone}`]"
        >
          {{ tag.label }}
        </span>
      </div>

      <h3 class="card-title" :title="doc.title">{{ doc.title }}</h3>

      <div class="card-foot">
        <span class="foot-org" :title="doc.draftingOrg || doc.workingGroupLabel">
          {{ footLeftText }}
        </span>
        <span class="foot-num mono">
          <template v-if="lastReadPage">读至 P.{{ lastReadPage }}</template>
          <template v-else>{{ doc.pageCount ? `${doc.pageCount} 页` : 'PDF' }}</template>
        </span>
      </div>
    </div>
  </router-link>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import type { DocEntry } from '../types'
import { resolveCoverUrl } from '../utils/s3'
import {
  detectDomainTags,
  getCategoryMeta,
  isDeprecatedDoc,
  isLatest2025Doc,
} from '../utils/docMeta'
import { useReadingWorkspace } from '../composables/useReadingWorkspace'

const props = defineProps<{ doc: DocEntry }>()
const coverFailed = ref(false)
const { annotationCounts, getLastRead } = useReadingWorkspace()

const catMeta = computed(() => getCategoryMeta(props.doc.category))
const isDeprecated = computed(() => isDeprecatedDoc(props.doc))
const isLatest = computed(() => isLatest2025Doc(props.doc))
const domainTags = computed(() => detectDomainTags(props.doc, 1))
const annotationCount = computed(() => annotationCounts.value[props.doc.id] || 0)
const lastReadPage = computed(() => getLastRead(props.doc.id)?.page ?? 0)

const footLeftText = computed(() => {
  if (props.doc.publishDate) return props.doc.publishDate
  if (props.doc.year) return `${props.doc.year} 年发布`
  return catMeta.value.shortBadge
})
</script>

<style scoped>
.doc-card {
  display: flex;
  flex-direction: column;
  background: var(--surface);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius);
  overflow: hidden;
  box-shadow: var(--shadow-xs);
  transition: border-color 0.16s ease, box-shadow 0.16s ease, transform 0.16s ease;
}

.doc-card:hover {
  border-color: var(--brand-border);
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
}

.cover-stage {
  position: relative;
  width: 100%;
  aspect-ratio: 210 / 276;
  padding: 34px 16px 14px;
  background: var(--bg-subtle);
  border-bottom: 1px solid var(--border-subtle);
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.stage-badges {
  position: absolute;
  top: 8px;
  left: 8px;
  right: 8px;
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  pointer-events: none;
}

.stage-badges .ui-badge {
  height: 20px;
  padding: 0 7px;
  font-size: 11px;
  backdrop-filter: blur(8px);
}

.stage-badges-right {
  display: flex;
  align-items: center;
  gap: 4px;
}

.cover-sheet {
  width: auto;
  height: auto;
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
  border-radius: 3px;
  background: #ffffff;
  box-shadow: 0 4px 12px rgba(15, 23, 42, 0.1), 0 0 0 1px rgba(15, 23, 42, 0.06);
}

.cover-fallback {
  width: 100%;
  aspect-ratio: 210 / 297;
  max-height: 100%;
  padding: 14px 12px;
  background: var(--surface);
  border-radius: 3px;
  border: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.fallback-code {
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

.card-body {
  padding: 12px 14px 13px;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.code-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  min-width: 0;
}

.code-text {
  font-size: var(--text-xs);
  font-weight: var(--fw-semibold);
  color: var(--brand);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.mini-tag {
  flex-shrink: 0;
  padding: 1px 6px;
  border-radius: 4px;
  border: 1px solid transparent;
  font-size: 10.5px;
  font-weight: var(--fw-semibold);
  line-height: 1.35;
}

.card-title {
  font-size: var(--text-base);
  font-weight: var(--fw-semibold);
  line-height: 1.48;
  color: var(--ink);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  min-height: calc(14.5px * 1.48 * 2);
}

.doc-card:hover .card-title {
  color: var(--brand);
}

.card-foot {
  margin-top: auto;
  padding-top: 7px;
  border-top: 1px solid var(--border-subtle);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  font-size: 11.5px;
  color: var(--ink-muted);
}

.foot-org {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.foot-num {
  flex-shrink: 0;
  color: var(--ink-secondary);
  font-weight: var(--fw-medium);
}

@media (max-width: 640px) {
  .cover-stage {
    padding: 30px 10px 10px;
  }

  .card-body {
    padding: 10px 11px 11px;
  }

  .card-title {
    font-size: var(--text-sm);
    min-height: calc(13.5px * 1.48 * 2);
  }
}
</style>

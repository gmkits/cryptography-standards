<template>
  <router-link :to="{ name: 'doc', params: { id: doc.id } }" class="doc-card" :title="doc.title">
    <div class="cover-stage">
      <img
        v-if="coverUrl && !coverFailed"
        :src="coverUrl"
        alt=""
        loading="lazy"
        decoding="async"
        class="cover-sheet"
        @error="coverFailed = true"
      />
      <div v-else class="cover-sheet cover-fallback" aria-hidden="true">
        <span class="mono">{{ code }}</span>
        <strong>{{ doc.title }}</strong>
      </div>
      <span v-if="annotationCount" class="annotations">{{ annotationCount }} 条批注</span>
    </div>

    <span class="code-text mono">{{ code }}</span>
    <h3 class="card-title">
      <span v-if="isDeprecatedDoc(doc)" class="deprecated">已废止</span>{{ doc.title }}
    </h3>
    <div class="card-foot tabular">
      <time v-if="date" :datetime="date">{{ date }}</time>
      <span v-if="lastReadPage" class="progress">读至{{ lastReadPage }}页</span>
      <span v-else>{{ doc.pageCount ? `${doc.pageCount} 页` : 'PDF' }}</span>
    </div>
  </router-link>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import type { DocEntry } from '../types'
import { resolveCoverUrl } from '../utils/s3'
import { isDeprecatedDoc } from '../utils/docMeta'
import { useReadingWorkspace } from '../composables/useReadingWorkspace'

const props = defineProps<{ doc: DocEntry }>()
const { annotationCounts, getLastRead } = useReadingWorkspace()

const coverFailed = ref(false)
const coverUrl = computed(() => resolveCoverUrl(props.doc))
const code = computed(() => props.doc.standardCode || props.doc.categoryLabel)
const date = computed(() => props.doc.publishDate || props.doc.year)
const annotationCount = computed(() => annotationCounts.value[props.doc.id] || 0)
const lastReadPage = computed(() => getLastRead(props.doc.id)?.page)
</script>

<style scoped>
.doc-card {
  container-type: inline-size;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.cover-stage {
  position: relative;
  display: grid;
  place-items: center;
  aspect-ratio: 5 / 6;
  background: var(--bg-subtle);
  border-radius: var(--radius-xs);
  margin-bottom: 14px;
  overflow: hidden;
}

.cover-sheet {
  position: absolute;
  height: 84%;
  max-width: 86%;
  object-fit: contain;
  background: white;
  box-shadow: 0 1px 2px #10282014, 0 4px 10px #10282012;
}

.cover-fallback {
  aspect-ratio: 210 / 297;
  display: flex;
  flex-direction: column;
  gap: 12%;
  padding: 10% 6%;
  font-size: var(--text-2xs);
  color: #34433e;
  overflow: hidden;
  overflow-wrap: anywhere;
}

.annotations {
  position: absolute;
  inset: auto 0 8px auto;
  padding: 3px 9px;
  font-size: var(--text-2xs);
  color: var(--brand);
  background: var(--surface);
  border-left: 2px solid var(--brand);
  box-shadow: var(--shadow-xs);
}

.code-text {
  font-size: var(--text-xs);
  font-weight: var(--fw-medium);
  color: var(--ink-secondary);
  overflow-wrap: anywhere;
}

.card-title {
  margin: 5px 0 9px;
  font-size: var(--text-base);
  font-weight: var(--fw-medium);
  line-height: 1.55;
  overflow-wrap: anywhere;
}

.deprecated {
  font-size: var(--text-xs);
  color: var(--warn);
  margin-right: 6px;
}

.doc-card:hover .card-title,
.doc-card:focus-visible .card-title {
  color: var(--brand);
  text-decoration: underline;
  text-underline-offset: 4px;
}

.card-foot {
  margin-top: auto;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0 8px;
  font-size: var(--text-xs);
  color: var(--ink-muted);
}

.card-foot time + span::before {
  content: '·';
  margin-right: 8px;
  color: var(--ink-faint);
}

.progress {
  color: var(--brand);
}

@container (max-width: 175px) {
  .code-text,
  .card-foot {
    font-size: var(--text-2xs);
  }

  .card-title {
    font-size: var(--text-sm);
  }

  .card-foot {
    justify-content: space-between;
    gap: 0 4px;
  }

  .card-foot time + span::before {
    content: none;
  }
}
</style>

<template>
  <router-link :to="{ name: 'doc', params: { id: doc.id } }" class="doc-card">
    <div class="cover-wrap">
      <img
        :src="resolveCoverUrl(doc)"
        :alt="doc.title"
        loading="lazy"
        @error="onCoverError"
      />
    </div>
    <div class="card-body">
      <span v-if="doc.standardCode" class="code-badge">{{ doc.standardCode }}</span>
      <h3 class="card-title">{{ doc.title }}</h3>
      <div class="card-meta">
        <span
          class="meta-pill meta-pill-category"
          :class="{ 'meta-pill-placeholder': !doc.categoryLabel }"
        >
          {{ doc.categoryLabel || '未分类' }}
        </span>
        <span class="meta-pill" :class="{ 'meta-pill-placeholder': !doc.year }">
          {{ doc.year || '年份 —' }}
        </span>
        <span class="meta-pill" :class="{ 'meta-pill-placeholder': !doc.pageCount }">
          {{ doc.pageCount ? `${doc.pageCount} 页` : '页数 —' }}
        </span>
      </div>
    </div>
  </router-link>
</template>

<script setup lang="ts">
import type { DocEntry } from '../types'
import { resolveCoverUrl } from '../utils/s3'

defineProps<{ doc: DocEntry }>()

function onCoverError(e: Event) {
  const img = e.target as HTMLImageElement
  img.style.display = 'none'
}
</script>

<style scoped>
.doc-card {
  display: flex;
  flex-direction: column;
  min-height: 100%;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
  transition: transform 0.2s, box-shadow 0.2s, border-color 0.2s;
  text-decoration: none;
  color: inherit;
}

.doc-card:hover {
  transform: translateY(-2px);
  border-color: var(--border-strong);
  box-shadow: var(--shadow-md);
}

.cover-wrap {
  width: 100%;
  aspect-ratio: 4 / 5;
  background: #eef2f6;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  border-bottom: 1px solid var(--border);
}

.cover-wrap img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.card-body {
  padding: 13px 14px 14px;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 9px;
}

.code-badge {
  max-width: 100%;
  font-size: 12px;
  line-height: 1.2;
  font-weight: 750;
  color: var(--accent-strong);
  align-self: flex-start;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.card-title {
  font-size: 14px;
  font-weight: 650;
  line-height: 1.45;
  color: var(--text);
  margin: 0;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-meta {
  margin-top: auto;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
}

.meta-pill {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 24px;
  padding: 0 7px;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: var(--surface-soft);
  font-size: 11px;
  font-weight: 700;
  line-height: 1;
  color: var(--text-muted);
  white-space: nowrap;
}

.meta-pill-placeholder {
  color: var(--text-subtle);
  background: var(--surface);
  border-style: dashed;
}

.meta-pill-category {
  border-color: rgba(15, 118, 110, 0.2);
  background: var(--accent-soft);
  color: var(--accent-strong);
}
</style>

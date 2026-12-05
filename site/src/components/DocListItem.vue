<template>
  <router-link :to="{ name: 'doc', params: { id: doc.id } }" class="doc-list-item">
    <div class="primary">
      <span v-if="doc.standardCode" class="standard-code">{{ doc.standardCode }}</span>
      <h3 class="title">{{ doc.title }}</h3>
    </div>

    <dl class="meta-grid">
      <div class="meta-item">
        <dt>分类</dt>
        <dd :class="{ 'meta-value-placeholder': !doc.categoryLabel }">
          {{ doc.categoryLabel || '未分类' }}
        </dd>
      </div>
      <div class="meta-item">
        <dt>年份</dt>
        <dd :class="{ 'meta-value-placeholder': !doc.year }">{{ doc.year || '—' }}</dd>
      </div>
      <div class="meta-item">
        <dt>页数</dt>
        <dd :class="{ 'meta-value-placeholder': !doc.pageCount }">
          {{ doc.pageCount ? `${doc.pageCount} 页` : '—' }}
        </dd>
      </div>
    </dl>
  </router-link>
</template>

<script setup lang="ts">
import type { DocEntry } from '../types'

defineProps<{ doc: DocEntry }>()
</script>

<style scoped>
.doc-list-item {
  display: grid;
  grid-template-columns: minmax(0, 2.2fr) minmax(280px, 1fr);
  gap: 16px;
  align-items: center;
  padding: 15px 16px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--surface);
  text-decoration: none;
  color: inherit;
  transition: border-color 0.2s, box-shadow 0.2s, transform 0.2s;
  box-shadow: var(--shadow-sm);
}

.doc-list-item:hover {
  border-color: var(--border-strong);
  box-shadow: 0 10px 24px rgba(16, 24, 40, 0.07);
  transform: translateY(-1px);
}

.primary {
  min-width: 0;
}

.standard-code {
  display: inline-block;
  margin-bottom: 6px;
  font-size: 12px;
  font-weight: 750;
  color: var(--accent-strong);
}

.title {
  margin: 0;
  font-size: 15px;
  font-weight: 650;
  line-height: 1.45;
  color: var(--text);
}

.meta-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  margin: 0;
}

.meta-item {
  min-width: 0;
  padding: 8px 10px;
  border: 1px solid var(--border);
  border-radius: 7px;
  background: var(--surface-soft);
}

.meta-item dt {
  margin-bottom: 5px;
  font-size: 10px;
  font-weight: 750;
  letter-spacing: 0;
  color: var(--text-subtle);
}

.meta-item dd {
  margin: 0;
  font-size: 13px;
  font-weight: 700;
  line-height: 1.4;
  color: var(--text);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.meta-value-placeholder {
  color: var(--text-subtle);
}

@media (max-width: 768px) {
  .doc-list-item {
    grid-template-columns: 1fr;
    gap: 12px;
    padding: 12px 14px;
  }

  .title {
    font-size: 14px;
  }

  .meta-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 10px;
  }
}

@media (max-width: 520px) {
  .meta-grid {
    grid-template-columns: 1fr;
    gap: 8px;
  }

  .meta-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
  }

  .meta-item dt {
    margin-bottom: 0;
  }

  .meta-item dd {
    text-align: right;
  }
}
</style>

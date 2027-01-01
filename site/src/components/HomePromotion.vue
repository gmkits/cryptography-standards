<template>
  <aside class="outreach" aria-label="推广与合作">
    <a v-if="homePromotion" class="promotion" :href="homePromotion.href" target="_blank"
      :rel="homePromotion.sponsored ? 'sponsored noopener noreferrer' : 'noopener noreferrer'">
      <img v-if="homePromotion.image && !imageFailed" :src="homePromotion.image"
        :alt="homePromotion.title" width="960" height="400" @error="imageFailed = true" />
      <span v-else>{{ homePromotion.title }} <span aria-hidden="true">↗</span></span>
      <small v-if="homePromotion.sponsored">广告</small>
    </a>
    <a class="contact" :href="'mailto:' + contactEmail">
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <rect x="2" y="4.5" width="20" height="15" rx="2" />
        <path d="m3 6 9 7 9-7" />
      </svg>
      商务合作 <span>{{ contactEmail }}</span>
    </a>
  </aside>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { contactEmail, homePromotion } from '../navigation'

const imageFailed = ref(false)
</script>

<style scoped>
.outreach {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  justify-items: end;
  gap: 16px;
}
.contact {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding-block: 5px;
  margin-block: -5px;
  color: var(--ink-muted);
  font-size: 13px;
}
.contact svg {
  width: 16px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.5;
}
.contact span { color: var(--ink-secondary); }
.contact:hover span, .promotion:hover { color: var(--brand); text-decoration: underline; text-underline-offset: 4px; }
.promotion {
  position: relative;
  max-width: 100%;
  overflow-wrap: anywhere;
}
.promotion img {
  width: 100%;
  height: auto;
  aspect-ratio: 12 / 5;
  object-fit: contain;
  border-radius: var(--radius-sm);
}
.promotion small {
  margin-left: 6px;
  color: var(--ink-muted);
  font-size: 11px;
}
.promotion img + small {
  position: absolute;
  right: 6px;
  bottom: 6px;
  padding: 1px 5px;
  border-radius: 3px;
  color: white;
  background: #000a;
}
@media (max-width: 680px) {
  .outreach { justify-items: start; gap: 12px; }
  .contact { font-size: 12.5px; min-height: 36px; }
}
</style>

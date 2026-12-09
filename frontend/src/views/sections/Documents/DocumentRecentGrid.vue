<template>
  <div v-if="recentFiles.length" class="recent-section">
    <h4>{{ t('documents.recent') }}</h4>
    <div class="recent-items">
      <div
        v-for="r in recentFiles"
        :key="r.id"
        class="recent-card"
        role="button"
        tabindex="0"
        @click="$emit('view-file', r)"
        @keydown.enter.prevent="$emit('view-file', r)"
        @keydown.space.prevent="$emit('view-file', r)"
      >
        <div class="recent-card-content">
          <div class="icon-wrapper">
            <VIcon :icon="APP_ICONS.FILE" size="1.4286rem" :color="BASE_COLORS.slate600" />
          </div>
          <div class="recent-text">
            <div class="recent-name" :title="r.fullName">{{ r.name }}</div>
            <div class="recent-meta">
              <span>{{ r.date }}</span>
              <span>・</span>
              <span>{{ r.size }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { APP_ICONS, BASE_COLORS } from '@/constants'
import VIcon from '@/views/components/VIcon/VIcon.vue'

defineProps({
  recentFiles: { type: Array, default: () => [] },
})

defineEmits(['view-file'])

const { t } = useI18n()
</script>

<style scoped>
.recent-section {
  width: 100%;
  min-width: 0;
}

.recent-section h4 {
  margin: 0 0 0.8571rem;
  font-size: var(--fs-md, 1.0714rem);
  font-weight: 700;
  color: var(--color-slate-900);
}

.recent-items {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 15.5rem), 1fr));
  gap: var(--grid-gap, 0.8571rem);
  margin-bottom: var(--section-gap, 1.5rem);
  width: 100%;
  min-width: 0;
}

.recent-card {
  padding: 0.875rem 1rem;
  border-radius: var(--radius-lg);
  border: 1px solid var(--color-border);
  box-shadow: var(--shadow-xs);
  background-color: var(--color-surface);
  cursor: pointer;
  display: flex;
  flex-direction: column;
  justify-content: center;
  min-width: 0;
  transition:
    border-color 0.18s ease,
    box-shadow 0.18s ease,
    transform 0.18s ease;
}

.recent-card:hover {
  border-color: var(--color-primary-200);
  box-shadow: var(--shadow-md);
  transform: translateY(-0.0714rem);
}

.recent-card:focus-visible {
  outline: 2px solid var(--color-primary-500);
  outline-offset: 2px;
}

.recent-card-content {
  display: flex;
  align-items: center;
  gap: 0.7857rem;
  min-width: 0;
}

.icon-wrapper {
  width: 2.5714rem;
  height: 2.5714rem;
  border-radius: var(--radius-sm, 0.6429rem);
  background-color: var(--color-slate-100);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  cursor: pointer;
}

.recent-text {
  flex: 1;
  min-width: 0;
}

.recent-name {
  font-weight: 600;
  color: var(--color-slate-900);
  font-size: 0.9643rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.recent-meta {
  color: var(--color-slate-500);
  font-size: 0.8214rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

@media (max-width: 22.4375rem) {
  .recent-items {
    grid-template-columns: 1fr;
    gap: 0.6429rem;
  }

  .recent-card {
    padding: 0.7143rem 0.8571rem;
  }
}
</style>

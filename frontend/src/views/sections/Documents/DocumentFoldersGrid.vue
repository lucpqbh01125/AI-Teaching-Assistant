<template>
  <div v-if="folders.length" class="folders-section">
    <div
      v-for="folder in folders"
      :key="folder.id"
      class="folder"
      role="button"
      tabindex="0"
      :class="{ 'folder-selected': String(selectedFolderId ?? '') === String(folder.id) }"
      @click="$emit('select-folder', folder.id)"
      @keydown.enter.prevent="$emit('select-folder', folder.id)"
      @keydown.space.prevent="$emit('select-folder', folder.id)"
    >
      <div class="folder-icon">
        <VIcon
          :icon="APP_ICONS.FOLDER"
          size="2.4286rem"
          :color="BASE_COLORS.accent600"
          :filled="true"
        />
      </div>
      <div class="folder-name">{{ folder.name }}</div>
      <div class="folder-meta">
        {{ t('documents.filesCount', { count: folder.document_count ?? 0 }) }} ·
        {{ folder.total_size_formatted || formatSize(folder.total_size ?? null) }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { APP_ICONS, BASE_COLORS } from '@/constants'
import VIcon from '@/views/components/VIcon/VIcon.vue'

defineProps({
  folders: { type: Array, default: () => [] },
  selectedFolderId: { type: [Number, String, null], default: null },
  formatSize: { type: Function, required: true },
})

defineEmits(['select-folder'])

const { t } = useI18n()
</script>

<style scoped>
.folders-section {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 12.5rem), 1fr));
  gap: var(--grid-gap, 0.8571rem);
  margin-bottom: var(--section-gap, 1.5rem);
  width: 100%;
  min-width: 0;
}

.folder {
  background-color: var(--color-surface);
  padding: 1rem;
  border-radius: var(--radius-lg, 1rem);
  border: 0.0714rem solid var(--color-slate-200);
  box-shadow: var(--shadow-xs);
  text-align: left;
  min-width: 0;
  transition:
    transform 0.18s ease,
    box-shadow 0.18s ease,
    border-color 0.18s ease,
    background-color 0.18s ease;
  cursor: pointer;
}

.folder:hover {
  transform: translateY(-0.1429rem);
  border-color: var(--color-primary-200);
  box-shadow: var(--shadow-md);
}

.folder:focus-visible {
  outline: 2px solid var(--color-primary-500);
  outline-offset: 2px;
}

.folder-selected {
  background-color: var(--color-primary-50) !important;
  border-color: var(--color-primary-300) !important;
  box-shadow: 0 0.2857rem 0.8571rem var(--color-primary-alpha-15) !important;
}

.folder-selected .folder-icon {
  background: var(--color-primary-100) !important;
}

.folder-selected .folder-name {
  color: var(--color-primary-700) !important;
}

.folder-icon {
  width: 3.2143rem;
  height: 2.7143rem;
  background: var(--color-accent-50);
  border-radius: var(--radius-sm, 0.5714rem);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 0.7143rem;
}

.folder-name {
  font-weight: 600;
  color: var(--color-slate-900);
  font-size: 1rem;
  margin-bottom: 0.2857rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.folder-meta {
  font-size: 0.8571rem;
  color: var(--color-slate-500);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

@media (max-width: 22.4375rem) {
  .folders-section {
    grid-template-columns: 1fr;
    gap: 0.6429rem;
  }

  .folder {
    padding: 0.8571rem;
  }
}
</style>

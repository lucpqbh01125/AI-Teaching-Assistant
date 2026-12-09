<template>
  <section class="files-container">
    <VLoadingState v-if="loading && items.length === 0" :message="t('common.loading')" />
    <VNoData
      v-else-if="error && items.length === 0"
      variant="documents"
      :title="error"
      :action-label="t('common.retry')"
      :action-icon="APP_ICONS.REFRESH"
      @action="$emit('retry')"
    />
    <VNoData
      v-else-if="!loading && items.length === 0"
      :variant="hasSearch ? 'search' : 'documents'"
      :action-label="hasSearch ? t('documents.clearFilter') : t('dashboard.heroQuickUpload')"
      :action-icon="hasSearch ? APP_ICONS.CLOSE : APP_ICONS.CLOUD_UPLOAD"
      @action="hasSearch ? $emit('clear-filters') : $emit('upload-new')"
    />

    <div v-else-if="showCardLayout" class="files-card-grid" :class="{ 'is-mobile-list': isMobile }">
      <article
        v-for="item in items"
        :key="`${item.type}-${item.id}`"
        role="button"
        tabindex="0"
        class="file-card"
        @click="openItem(item)"
        @keydown.self.enter.prevent="openItem(item)"
        @keydown.self.space.prevent="openItem(item)"
      >
        <div class="file-card__top">
          <div class="file-card__icon" :class="getItemBadgeClass(item)">
            <VIcon
              :icon="item.type === 'folder' ? APP_ICONS.FOLDER : APP_ICONS.FILE"
              size="1.5rem"
            />
          </div>
          <span class="file-type-pill" :class="getItemBadgeClass(item)">
            {{ getItemTypeTag(item) }}
          </span>
        </div>

        <div class="file-card__body">
          <div class="file-card__name" :title="item.name">{{ item.name }}</div>
          <div class="file-card__meta">
            <span>{{ formatItemSize(item) }}</span>
            <span>•</span>
            <span>{{ item.created_at ? formatDate(item.created_at) : '—' }}</span>
          </div>
        </div>

        <div class="file-card__actions" @click.stop @keydown.enter.stop @keydown.space.stop>
          <template v-if="item.type === 'file'">
            <button
              type="button"
              class="card-action-btn card-action-btn--primary"
              :disabled="isItemBusy(item)"
              :title="t('documents.processAi', 'Process with AI')"
              :aria-label="t('documents.processAi', 'Process with AI')"
              @click="$emit('process-file', item)"
            >
              <VIcon :icon="APP_ICONS.PROCESS" size="1rem" />
            </button>
            <button
              type="button"
              class="card-action-btn card-action-btn--primary"
              :disabled="isItemBusy(item)"
              :title="t('common.download', 'Download')"
              :aria-label="t('common.download', 'Download')"
              @click="$emit('download-file', item)"
            >
              <VIcon :icon="APP_ICONS.DOWNLOAD" size="1rem" />
            </button>
            <button
              type="button"
              class="card-action-btn card-action-btn--danger"
              :disabled="isItemBusy(item)"
              :title="t('common.delete')"
              :aria-label="t('common.delete')"
              @click="$emit('delete-file', item)"
            >
              <VIcon :icon="APP_ICONS.DELETE" size="1rem" />
            </button>
          </template>
          <template v-else>
            <button
              type="button"
              class="card-action-btn card-action-btn--primary"
              :disabled="isItemBusy(item)"
              :title="t('documents.newFile')"
              :aria-label="t('documents.newFile')"
              @click="$emit('upload-folder', item)"
            >
              <VIcon :icon="APP_ICONS.UPLOAD" size="1.1429rem" />
            </button>
            <button
              type="button"
              class="card-action-btn card-action-btn--danger"
              :disabled="isItemBusy(item)"
              :title="t('common.delete')"
              :aria-label="t('common.delete')"
              @click="$emit('delete-folder', item)"
            >
              <VIcon :icon="APP_ICONS.DELETE" size="1.1429rem" />
            </button>
          </template>
        </div>
      </article>
    </div>

    <div v-else class="files-table">
      <table>
        <thead>
          <tr>
            <th>{{ t('documents.table.name') }}</th>
            <th>{{ t('documents.table.size') }}</th>
            <th>{{ t('documents.table.uploadAt') }}</th>
            <th>{{ t('documents.table.options') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in items" :key="`${item.type}-${item.id}`">
            <td class="file-cell">
              <div
                role="button"
                tabindex="0"
                class="file-content"
                @click="openItem(item)"
                @keydown.enter.prevent="openItem(item)"
                @keydown.space.prevent="openItem(item)"
              >
                <div class="icon-wrapper" :class="getItemBadgeClass(item)">
                  <VIcon
                    :icon="item.type === 'folder' ? APP_ICONS.FOLDER : APP_ICONS.FILE"
                    size="1.3571rem"
                  />
                </div>
                <div class="file-name-group">
                  <span class="file-name">{{ item.name }}</span>
                  <span
                    class="file-type-pill file-type-pill--inline"
                    :class="getItemBadgeClass(item)"
                  >
                    {{ getItemTypeTag(item) }}
                  </span>
                </div>
              </div>
            </td>
            <td class="meta-cell">{{ formatItemSize(item) }}</td>
            <td class="meta-cell">{{ item.created_at ? formatDate(item.created_at) : '—' }}</td>
            <td class="action-icons">
              <template v-if="item.type === 'file'">
                <button
                  type="button"
                  class="table-action-btn"
                  :disabled="isItemBusy(item)"
                  :title="t('documents.processAi', 'Process with AI')"
                  :aria-label="t('documents.processAi', 'Process with AI')"
                  @click="$emit('process-file', item)"
                >
                  <VIcon :icon="APP_ICONS.PROCESS" size="1.1rem" :color="BASE_COLORS.accent600" />
                </button>
                <button
                  type="button"
                  class="table-action-btn"
                  :disabled="isItemBusy(item)"
                  :title="t('common.download', 'Download')"
                  :aria-label="t('common.download', 'Download')"
                  @click="$emit('download-file', item)"
                >
                  <VIcon :icon="APP_ICONS.DOWNLOAD" size="1.1rem" :color="BASE_COLORS.primary" />
                </button>
                <button
                  type="button"
                  class="table-action-btn"
                  :disabled="isItemBusy(item)"
                  :title="t('common.delete')"
                  :aria-label="t('common.delete')"
                  @click="$emit('delete-file', item)"
                >
                  <VIcon :icon="APP_ICONS.DELETE" size="1.1rem" :color="BASE_COLORS.danger" />
                </button>
              </template>
              <template v-else>
                <button
                  type="button"
                  class="table-action-btn"
                  :disabled="isItemBusy(item)"
                  :title="t('documents.newFile')"
                  :aria-label="t('documents.newFile')"
                  @click="$emit('upload-folder', item)"
                >
                  <VIcon :icon="APP_ICONS.UPLOAD" size="1.2857rem" :color="BASE_COLORS.primary" />
                </button>
                <button
                  type="button"
                  class="table-action-btn"
                  :disabled="isItemBusy(item)"
                  :title="t('common.delete')"
                  :aria-label="t('common.delete')"
                  @click="$emit('delete-folder', item)"
                >
                  <VIcon :icon="APP_ICONS.DELETE" size="1.2857rem" :color="BASE_COLORS.danger" />
                </button>
              </template>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useResponsive } from '@/composables'
import { APP_ICONS, BASE_COLORS } from '@/constants'
import { resolveItemBadgeClass } from '@/modules/Documents/documentMapper'
import { getFileType } from '@/utils/file'
import VIcon from '@/views/components/VIcon/VIcon.vue'
import VLoadingState from '@/views/components/VLoadingState/VLoadingState.vue'
import VNoData from '@/views/components/VNoData/VNoData.vue'

const props = defineProps({
  items: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  error: { type: String, default: '' },
  busyKeys: { type: Object, default: () => new Set() },
  viewMode: { type: String, default: 'list' },
  hasSearch: { type: Boolean, default: false },
  formatSize: { type: Function, required: true },
  formatDate: { type: Function, required: true },
})

const emit = defineEmits([
  'open-folder',
  'view-file',
  'download-file',
  'process-file',
  'delete-file',
  'upload-folder',
  'delete-folder',
  'upload-new',
  'clear-filters',
  'retry',
])

const { t } = useI18n()
const { isMobile } = useResponsive()

const showCardLayout = computed(() => props.viewMode === 'grid' || isMobile.value)

const isItemBusy = (item) => {
  const key = `${item.type === 'folder' ? 'folder' : 'file'}:${item.id}`
  return Boolean(props.busyKeys?.has?.(key))
}

const openItem = (item) => {
  if (item.type === 'folder') {
    emit('open-folder', item.id)
  } else {
    emit('view-file', item)
  }
}

const formatItemSize = (item) =>
  item.type === 'folder'
    ? item.total_size_formatted || props.formatSize(item.total_size ?? null)
    : item.size_formatted || props.formatSize(item.file_size ?? item.size ?? null)

const getItemTypeTag = (item) => {
  if (item.type === 'folder') return t('documents.filterFolder')
  return getFileType(item.name || item.file_type) || 'FILE'
}

const getItemBadgeClass = (item) => resolveItemBadgeClass(item)
</script>

<style scoped>
.files-container {
  background-color: var(--color-surface);
  border-radius: var(--radius-lg);
  border: 1px solid var(--color-border);
  box-shadow: var(--shadow-xs);
  padding: var(--card-pad, 1.25rem);
}

.files-table {
  width: 100%;
  overflow-x: auto;
}

.files-table table {
  width: 100%;
  border-collapse: collapse;
}

.files-table th {
  text-align: left;
  font-size: 0.7857rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--color-slate-500);
  padding: 0.7143rem 0.8571rem;
  background: var(--color-slate-50);
  border-bottom: 0.0714rem solid var(--color-slate-200);
}

.files-table td {
  padding: 0.7857rem 0.8571rem;
  font-size: 0.9643rem;
  color: var(--color-slate-800);
  border-bottom: 0.0714rem solid var(--color-slate-100);
}

.files-table tbody tr:last-child td {
  border-bottom: none;
}

.files-table tbody tr:hover {
  background: var(--color-slate-50);
}

.file-content {
  display: flex;
  align-items: center;
  gap: 0.7857rem;
  cursor: pointer;
  min-width: 0;
}

.icon-wrapper {
  width: 2.5714rem;
  height: 2.5714rem;
  border-radius: var(--radius-md, 0.7143rem);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.file-name-group {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  min-width: 0;
}

.file-name {
  font-weight: 600;
  color: var(--color-slate-900);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.meta-cell {
  color: var(--color-slate-600);
  white-space: nowrap;
}

.action-icons {
  white-space: nowrap;
}

.table-action-btn {
  background: transparent;
  border: 0.0714rem solid transparent;
  padding: 0.3571rem;
  margin-right: 0.2857rem;
  cursor: pointer;
  border-radius: var(--radius-sm, 0.5rem);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  transition: all 0.15s ease;
}

.table-action-btn:hover:not(:disabled) {
  background-color: var(--color-slate-100);
  border-color: var(--color-slate-200);
}

.table-action-btn:disabled,
.card-action-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.file-card:focus-visible,
.file-content:focus-visible {
  outline: 2px solid var(--color-primary-500);
  outline-offset: 2px;
  border-radius: var(--radius-sm, 0.5rem);
}

/* Visual Card Grid & Mobile Card List */
.files-card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(15.7143rem, 1fr));
  gap: var(--grid-gap, 1rem);
}

.files-card-grid.is-mobile-list {
  grid-template-columns: 1fr;
  gap: 0.7143rem;
}

.file-card {
  display: flex;
  flex-direction: column;
  gap: 0.7143rem;
  padding: 1rem;
  border-radius: var(--radius-md, 0.8571rem);
  border: 0.0714rem solid var(--color-slate-200);
  background: var(--color-slate-50);
  cursor: pointer;
  transition:
    transform 0.18s ease,
    border-color 0.18s ease,
    box-shadow 0.18s ease;
  min-width: 0;
}

.file-card:hover {
  transform: translateY(-2px);
  border-color: var(--color-primary-300);
  background: var(--color-surface);
  box-shadow: var(--shadow-sm);
}

.file-card__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5714rem;
}

.file-card__icon {
  width: 2.7143rem;
  height: 2.7143rem;
  border-radius: var(--radius-md, 0.7143rem);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.file-type-pill {
  padding: 0.1429rem 0.5rem;
  border-radius: var(--radius-pill, 71.3571rem);
  font-size: 0.7143rem;
  font-weight: 700;
  letter-spacing: 0.03em;
  flex-shrink: 0;
}

.file-type-pill--inline {
  font-size: 0.6786rem;
}

.badge--folder {
  background: var(--color-accent-50);
  color: var(--color-accent-600);
}

.badge--pdf {
  background: var(--color-danger-50);
  color: var(--color-danger-600);
}

.badge--docx {
  background: var(--color-primary-50);
  color: var(--color-primary-600);
}

.badge--pptx {
  background: var(--color-warning-50);
  color: var(--color-warning-700);
}

.badge--default {
  background: var(--color-slate-100);
  color: var(--color-slate-700);
}

.file-card__body {
  display: flex;
  flex-direction: column;
  gap: 0.2857rem;
  min-width: 0;
}

.file-card__name {
  font-size: 0.9643rem;
  font-weight: 600;
  color: var(--color-slate-900);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.file-card__meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.3571rem;
  font-size: 0.8214rem;
  color: var(--color-slate-500);
}

.file-card__actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 0.4286rem;
  padding-top: 0.5714rem;
  border-top: 0.0714rem solid var(--color-slate-200);
}

.card-action-btn {
  width: 2.125rem;
  height: 2.125rem;
  border-radius: var(--radius-sm);
  border: 1px solid var(--color-border);
  background: var(--color-surface);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.16s ease;
}

.card-action-btn--primary {
  color: var(--color-primary-600);
}

.card-action-btn--primary:hover {
  background: var(--color-primary-50);
  border-color: var(--color-primary-200);
}

.card-action-btn--danger {
  color: var(--color-danger-600);
}

.card-action-btn--danger:hover {
  background: var(--color-danger-50);
  border-color: var(--color-danger-200);
}

@media (max-width: 22.4375rem) {
  .file-card {
    padding: 0.8571rem;
  }
}
</style>

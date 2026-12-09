<template>
  <section class="trash-container">
    <VLoadingState v-if="loading && documents.length === 0" :message="t('common.loading')" />

    <VNoData
      v-else-if="errorMessage"
      variant="trash"
      :title="t('errors.unexpected')"
      :description="errorMessage"
      :action-label="t('common.retry')"
      :action-icon="APP_ICONS.REFRESH"
      @action="$emit('retry')"
    />

    <VNoData
      v-else-if="documents.length === 0"
      :variant="hasSearch ? 'search' : 'trash'"
      :action-label="hasSearch ? t('common.clear') : ''"
      :action-icon="APP_ICONS.CLOSE"
      @action="$emit('clear-search')"
    />

    <div v-else-if="!isMobile" class="files-table">
      <table>
        <thead>
          <tr>
            <th>
              <v-checkbox
                :model-value="selectAll"
                density="compact"
                hide-details
                color="primary"
                :disabled="documents.length === 0"
                @update:model-value="$emit('update:selectAll', $event)"
              />
            </th>
            <th>{{ t('trash.table.name') }}</th>
            <th>{{ t('trash.table.size') }}</th>
            <th>{{ t('trash.table.autoDeleteIn') }}</th>
            <th>{{ t('trash.table.expectedDate') }}</th>
            <th>{{ t('trash.table.options') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="doc in documents" :key="getTrashItemKey(doc)">
            <td>
              <v-checkbox
                :model-value="selectedKeys"
                :value="getTrashItemKey(doc)"
                density="compact"
                hide-details
                color="primary"
                @update:model-value="$emit('update:selectedKeys', $event)"
              />
            </td>
            <td class="file-cell">
              <div class="file-content">
                <div class="icon-badge" :class="doc.type === 'folder' ? 'is-folder' : 'is-file'">
                  <VIcon
                    :icon="doc.type === 'folder' ? APP_ICONS.FOLDER : APP_ICONS.FILE"
                    size="1.2857rem"
                  />
                </div>
                <span class="file-name">
                  {{ doc.type === 'folder' ? doc.name : doc.original_name }}
                </span>
              </div>
            </td>
            <td class="meta-cell">{{ doc.type === 'folder' ? '—' : formatSize(doc.file_size) }}</td>
            <td>
              <div class="retention-cell">
                <span class="retention-text" :class="getRetentionClass(doc.deleted_at)">
                  {{ getAutoDeleteInfo(doc.deleted_at, 'remaining') }}
                </span>
                <div class="retention-bar">
                  <div
                    class="retention-bar__fill"
                    :class="getRetentionClass(doc.deleted_at)"
                    :style="{ width: `${getRetentionPercent(doc.deleted_at)}%` }"
                  />
                </div>
              </div>
            </td>
            <td class="meta-cell">{{ getAutoDeleteInfo(doc.deleted_at, 'date') }}</td>
            <td class="action-icons">
              <button
                type="button"
                class="table-action-btn"
                :disabled="processing || mutatingKeys.has(getTrashItemKey(doc))"
                :title="t('trash.restore')"
                :aria-label="t('trash.restore')"
                @click="$emit('restore', doc)"
              >
                <VIcon :icon="APP_ICONS.RESTORE" size="1.2857rem" :color="BASE_COLORS.primary" />
              </button>
              <button
                type="button"
                class="table-action-btn"
                :disabled="processing || mutatingKeys.has(getTrashItemKey(doc))"
                :title="t('common.delete')"
                :aria-label="t('common.delete')"
                @click="$emit('delete', doc)"
              >
                <VIcon :icon="APP_ICONS.DELETE" size="1.2857rem" :color="BASE_COLORS.danger" />
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-else class="mobile-trash-list">
      <div class="mobile-select-bar">
        <v-checkbox
          :model-value="selectAll"
          :label="t('common.all')"
          density="compact"
          hide-details
          color="primary"
          @update:model-value="$emit('update:selectAll', $event)"
        />
        <span class="mobile-count-label">{{ documents.length }}</span>
      </div>

      <article v-for="doc in documents" :key="getTrashItemKey(doc)" class="mobile-trash-card">
        <div class="mobile-trash-card__top">
          <v-checkbox
            :model-value="selectedKeys"
            :value="getTrashItemKey(doc)"
            density="compact"
            hide-details
            color="primary"
            @update:model-value="$emit('update:selectedKeys', $event)"
          />
          <div class="icon-badge" :class="doc.type === 'folder' ? 'is-folder' : 'is-file'">
            <VIcon
              :icon="doc.type === 'folder' ? APP_ICONS.FOLDER : APP_ICONS.FILE"
              size="1.2143rem"
            />
          </div>
          <div class="mobile-trash-card__title-wrap">
            <div class="file-name">
              {{ doc.type === 'folder' ? doc.name : doc.original_name }}
            </div>
            <div class="mobile-trash-card__meta">
              <span>{{
                doc.type === 'folder' ? t('documents.filterFolder') : formatSize(doc.file_size)
              }}</span>
              <span>•</span>
              <span>{{ getAutoDeleteInfo(doc.deleted_at, 'date') }}</span>
            </div>
          </div>
        </div>

        <div class="retention-cell retention-cell--mobile">
          <div class="retention-row">
            <span class="retention-text" :class="getRetentionClass(doc.deleted_at)">
              {{ getAutoDeleteInfo(doc.deleted_at, 'remaining') }}
            </span>
          </div>
          <div class="retention-bar">
            <div
              class="retention-bar__fill"
              :class="getRetentionClass(doc.deleted_at)"
              :style="{ width: `${getRetentionPercent(doc.deleted_at)}%` }"
            />
          </div>
        </div>

        <div class="mobile-trash-card__actions">
          <button
            type="button"
            class="mobile-action-btn mobile-action-btn--restore"
            :disabled="processing || mutatingKeys.has(getTrashItemKey(doc))"
            @click="$emit('restore', doc)"
          >
            <VIcon :icon="APP_ICONS.RESTORE" size="1.1429rem" />
            <span>{{ t('trash.restore') }}</span>
          </button>
          <button
            type="button"
            class="mobile-action-btn mobile-action-btn--delete"
            :disabled="processing || mutatingKeys.has(getTrashItemKey(doc))"
            @click="$emit('delete', doc)"
          >
            <VIcon :icon="APP_ICONS.DELETE" size="1.1429rem" />
            <span>{{ t('common.delete') }}</span>
          </button>
        </div>
      </article>
    </div>
  </section>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { useResponsive } from '@/composables'
import { APP_ICONS, BASE_COLORS, TRASH_RETENTION_DAYS } from '@/constants'
import { parseToDate } from '@/utils/timezone'
import VIcon from '@/views/components/VIcon/VIcon.vue'
import VLoadingState from '@/views/components/VLoadingState/VLoadingState.vue'
import VNoData from '@/views/components/VNoData/VNoData.vue'

defineProps({
  documents: { type: Array, default: () => [] },
  selectedKeys: { type: Array, default: () => [] },
  selectAll: { type: Boolean, default: false },
  loading: { type: Boolean, default: false },
  processing: { type: Boolean, default: false },
  mutatingKeys: { type: Set, default: () => new Set() },
  errorMessage: { type: String, default: '' },
  hasSearch: { type: Boolean, default: false },
  getTrashItemKey: { type: Function, required: true },
  formatSize: { type: Function, required: true },
  getAutoDeleteInfo: { type: Function, required: true },
})

defineEmits([
  'update:selectedKeys',
  'update:selectAll',
  'restore',
  'delete',
  'clear-search',
  'retry',
])

const { t } = useI18n()
const { isMobile } = useResponsive()

const getDaysRemaining = (deletedAt) => {
  if (!deletedAt) return TRASH_RETENTION_DAYS
  const deletedDate = parseToDate(deletedAt)
  if (!deletedDate) return TRASH_RETENTION_DAYS
  const autoDeleteMs = deletedDate.getTime() + TRASH_RETENTION_DAYS * 24 * 60 * 60 * 1000
  return Math.max(0, Math.ceil((autoDeleteMs - Date.now()) / (1000 * 60 * 60 * 24)))
}

const getRetentionPercent = (deletedAt) => {
  const daysLeft = getDaysRemaining(deletedAt)
  return Math.max(4, Math.min(100, Math.round((daysLeft / TRASH_RETENTION_DAYS) * 100)))
}

const getRetentionClass = (deletedAt) => {
  const daysLeft = getDaysRemaining(deletedAt)
  if (daysLeft <= 5) return 'is-urgent'
  if (daysLeft <= 12) return 'is-warning'
  return 'is-safe'
}
</script>

<style scoped>
.trash-container {
  background-color: var(--color-surface);
  border-radius: var(--radius-lg, 1.1429rem);
  border: 0.0714rem solid var(--color-slate-200);
  box-shadow: var(--shadow-xs);
  padding: var(--card-pad, 1.2857rem);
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

.files-table th:first-child,
.files-table td:first-child {
  width: 3.2143rem;
  text-align: center;
}

.file-content {
  display: flex;
  align-items: center;
  gap: 0.7143rem;
  min-width: 0;
}

.icon-badge {
  width: 2.4286rem;
  height: 2.4286rem;
  border-radius: var(--radius-sm, 0.5714rem);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.icon-badge.is-folder {
  background: var(--color-accent-50);
  color: var(--color-accent-600);
}

.icon-badge.is-file {
  background: var(--color-primary-50);
  color: var(--color-primary-600);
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

.retention-cell {
  display: flex;
  flex-direction: column;
  gap: 0.3571rem;
  min-width: 8.5rem;
}

.retention-text {
  font-size: 0.8214rem;
  font-weight: 600;
}

.retention-text.is-safe {
  color: var(--color-success-700);
}

.retention-text.is-warning {
  color: var(--color-warning-700);
}

.retention-text.is-urgent {
  color: var(--color-danger-600);
}

.retention-bar {
  width: 100%;
  height: 0.3571rem;
  border-radius: var(--radius-pill, 71.3571rem);
  background: var(--color-slate-100);
  overflow: hidden;
}

.retention-bar__fill {
  height: 100%;
  border-radius: var(--radius-pill, 71.3571rem);
  transition: width 0.3s ease;
}

.retention-bar__fill.is-safe {
  background: var(--color-success);
}

.retention-bar__fill.is-warning {
  background: var(--color-warning);
}

.retention-bar__fill.is-urgent {
  background: var(--color-danger);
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
.mobile-action-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

/* Mobile Card Layout (iPhone 5 320px -> 18 Pro Max 440px -> Tablet) */
.mobile-trash-list {
  display: flex;
  flex-direction: column;
  gap: 0.7857rem;
}

.mobile-select-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.3571rem 0.7143rem;
  background: var(--color-slate-50);
  border: 0.0714rem solid var(--color-slate-200);
  border-radius: var(--radius-md, 0.7143rem);
}

.mobile-count-label {
  font-size: 0.8571rem;
  font-weight: 700;
  color: var(--color-slate-600);
  padding: 0.1429rem 0.5714rem;
  border-radius: var(--radius-pill, 71.3571rem);
  background: var(--color-surface);
  border: 0.0714rem solid var(--color-slate-200);
}

.mobile-trash-card {
  padding: 0.9286rem;
  border-radius: var(--radius-md, 0.8571rem);
  border: 0.0714rem solid var(--color-slate-200);
  background: var(--color-slate-50);
  display: flex;
  flex-direction: column;
  gap: 0.7143rem;
}

.mobile-trash-card__top {
  display: flex;
  align-items: center;
  gap: 0.5714rem;
  min-width: 0;
}

.mobile-trash-card__title-wrap {
  flex: 1;
  min-width: 0;
}

.mobile-trash-card__meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.3571rem;
  font-size: 0.8214rem;
  color: var(--color-slate-500);
  margin-top: 0.1429rem;
}

.retention-cell--mobile {
  min-width: 0;
}

.mobile-trash-card__actions {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.5rem;
  padding-top: 0.5714rem;
  border-top: 0.0714rem solid var(--color-slate-200);
}

.mobile-action-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.3571rem;
  padding: 0.5rem 0.6429rem;
  border-radius: var(--radius-sm, 0.5714rem);
  font-size: 0.8571rem;
  font-weight: 600;
  cursor: pointer;
  border: 0.0714rem solid transparent;
}

.mobile-action-btn--restore {
  background: var(--color-primary-50);
  color: var(--color-primary-600);
  border-color: var(--color-primary-200);
}

.mobile-action-btn--delete {
  background: var(--color-danger-50);
  color: var(--color-danger-600);
  border-color: var(--color-danger-200);
}

@media (max-width: 22.4375rem) {
  .mobile-trash-card {
    padding: 0.7857rem;
  }

  .mobile-action-btn {
    font-size: 0.7857rem;
    padding: 0.4286rem 0.5rem;
  }
}
</style>

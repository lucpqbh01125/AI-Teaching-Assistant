<template>
  <main class="main-content">
    <div class="documents-page">
      <TrashHeader v-model:search="search" :retention-days="TRASH_RETENTION_DAYS" />

      <div class="trash-kpi-strip r-grid-4">
        <VStatCard
          :label="t('trash.totalInBin')"
          :value="documents.length"
          :icon="APP_ICONS.TRASH_BIN"
          tone="rose"
        />
        <VStatCard
          :label="t('trash.filesInBin')"
          :value="deletedFilesCount"
          :icon="APP_ICONS.FILE"
          tone="blue"
        />
        <VStatCard
          :label="t('trash.foldersInBin')"
          :value="deletedFoldersCount"
          :icon="APP_ICONS.FOLDER"
          tone="purple"
        />
        <VStatCard
          :label="t('trash.retentionLabel')"
          :value="t('trash.retentionDaysValue', { days: TRASH_RETENTION_DAYS })"
          :icon="APP_ICONS.CALENDAR"
          tone="amber"
        />
      </div>

      <div v-if="selectedKeys.length > 0" class="bulk-actions-bar">
        <div class="selected-count">
          {{
            selectedKeys.length === 1
              ? t('trash.selectedSingle', { count: selectedKeys.length })
              : t('trash.selectedPlural', { count: selectedKeys.length })
          }}
        </div>
        <div class="bulk-actions">
          <VButton
            variant="outline"
            size="sm"
            :icon="APP_ICONS.RESTORE"
            :label="t('trash.restoreSelected')"
            :disabled="processing"
            @click="handleBulkRestore"
          />
          <VButton
            variant="danger-tonal"
            size="sm"
            :icon="APP_ICONS.DELETE"
            :label="t('trash.deleteSelected')"
            :disabled="processing"
            @click="handleBulkDelete"
          />
        </div>
      </div>

      <TrashTable
        v-model:selected-keys="selectedKeys"
        v-model:select-all="selectAll"
        :documents="filteredDocuments"
        :has-search="Boolean(search.trim())"
        :get-trash-item-key="getTrashItemKey"
        :format-size="formatSize"
        :get-auto-delete-info="getAutoDeleteInfo"
        @restore="handleRestore"
        @delete="confirmHardDelete"
        @clear-search="search = ''"
      />
    </div>
  </main>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { APP_ICONS, TRASH_ITEM_TYPE, TRASH_RETENTION_DAYS } from '@/constants'
import { useTrash } from '@/modules/Trash'
import ConfirmService from '@/services/confirm.service'
import ToastService from '@/services/toast.service'
import { extractApiErrorMessage } from '@/utils/error'
import VButton from '@/views/components/VButton/VButton.vue'
import VStatCard from '@/views/components/VStatCard/VStatCard.vue'
import TrashHeader from '@/views/sections/Trash/TrashHeader.vue'
import TrashTable from '@/views/sections/Trash/TrashTable.vue'

const { t } = useI18n()
const selectedKeys = ref([])

const {
  documents,
  search,
  processing,
  formatSize,
  filteredDocuments,
  getAutoDeleteInfo,
  getTrashItemKey,
  handleRestore,
  handleRestoreBulk,
  handleHardDelete,
  handleHardDeleteBulk,
} = useTrash()

const deletedFilesCount = computed(
  () => documents.value.filter((item) => item.type !== TRASH_ITEM_TYPE.FOLDER).length
)

const deletedFoldersCount = computed(
  () => documents.value.filter((item) => item.type === TRASH_ITEM_TYPE.FOLDER).length
)

const selectAll = computed({
  get() {
    if (filteredDocuments.value.length === 0) return false
    const selectedSet = new Set(selectedKeys.value)
    return filteredDocuments.value.every((item) => selectedSet.has(getTrashItemKey(item)))
  },
  set(checked) {
    selectedKeys.value = checked ? filteredDocuments.value.map(getTrashItemKey) : []
  },
})

watch(search, () => {
  selectedKeys.value = []
})

const getSelectedItems = () => {
  const selectedSet = new Set(selectedKeys.value)
  return filteredDocuments.value.filter((item) => selectedSet.has(getTrashItemKey(item)))
}

const confirmHardDelete = async (item) => {
  const name = item.displayName || (item.isFolder ? item.name : item.original_name)
  const confirmed = await ConfirmService.danger({
    title: t('trash.confirm.title'),
    message: t('trash.confirm.singleMessage', { name }),
    confirmText: t('common.delete'),
    cancelText: t('common.cancel'),
  })
  if (!confirmed) return
  await handleHardDelete(item)
  selectedKeys.value = selectedKeys.value.filter((k) => k !== getTrashItemKey(item))
}

const handleBulkRestore = async () => {
  const itemsToRestore = getSelectedItems()
  if (itemsToRestore.length === 0) return

  try {
    const result = await handleRestoreBulk(itemsToRestore)
    if (result.successCount > 0) {
      if (result.failCount > 0) {
        ToastService.success(
          t('trash.messages.bulkRestorePartial', {
            count: result.successCount,
            failed: result.failCount,
          })
        )
      } else {
        ToastService.success(t('trash.messages.bulkRestoreSuccess', { count: result.successCount }))
      }
    } else {
      ToastService.error(t('trash.messages.bulkRestoreFailed'))
    }
    selectedKeys.value = []
  } catch (error) {
    ToastService.error(extractApiErrorMessage(error, t('trash.messages.bulkRestoreFailed')))
  }
}

const handleBulkDelete = async () => {
  const itemsToDelete = getSelectedItems()
  if (itemsToDelete.length === 0) return

  const confirmed = await ConfirmService.danger({
    title: t('trash.confirm.title'),
    message: t('trash.confirm.bulkMessage', { count: itemsToDelete.length }),
    confirmText: t('common.delete'),
    cancelText: t('common.cancel'),
  })
  if (!confirmed) return

  try {
    const result = await handleHardDeleteBulk(itemsToDelete)
    if (result.success) {
      ToastService.success(t('trash.messages.bulkDeleteSuccess', { count: result.count }))
    }
    selectedKeys.value = []
  } catch (error) {
    ToastService.error(extractApiErrorMessage(error, t('trash.messages.bulkDeleteFailed')))
  }
}
</script>

<style scoped>
.main-content {
  flex: 1;
  padding: var(--page-pad-y, 1.5rem) var(--page-pad-x, 2rem);
  overflow-y: auto;
  overflow-x: hidden;
  background-color: var(--color-bg);
  width: 100%;
  box-sizing: border-box;
}

.trash-kpi-strip {
  margin-bottom: var(--section-gap, 1.5rem);
}

.bulk-actions-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.8571rem;
  background-color: var(--color-primary-50);
  border: 0.0714rem solid var(--color-primary-200);
  border-radius: var(--radius-md, 0.8571rem);
  padding: 0.8571rem 1.1429rem;
  margin-bottom: 1.1429rem;
  animation: slideDown 0.25s ease-out;
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-0.5714rem);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.selected-count {
  font-weight: 600;
  color: var(--color-primary-700);
  font-size: 0.9643rem;
}

.bulk-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5714rem;
}

@media (max-width: 48rem) {
  .bulk-actions-bar {
    flex-direction: column;
    align-items: stretch;
    padding: 0.9286rem;
  }

  .bulk-actions {
    width: 100%;
    justify-content: stretch;
  }

  .bulk-actions :deep(.ui-button) {
    flex: 1;
  }
}
</style>

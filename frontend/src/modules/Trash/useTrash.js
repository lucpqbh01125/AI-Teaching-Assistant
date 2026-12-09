import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { TrashApi } from '@/api'
import { useListQuery } from '@/composables'
import { APP_DOM_EVENTS, PAGINATION, TRASH_ITEM_TYPE, TRASH_RETENTION_DAYS } from '@/constants'
import { translate } from '@/plugins/i18n'
import ToastService from '@/services/toast.service'
import { formatDate } from '@/utils/date'
import { extractApiErrorMessage, isCanceledError } from '@/utils/error'
import { formatFileSize, getFileType } from '@/utils/file'
import { createInvalidResponseError, normalizeListResponse } from '@/utils/list'
import { logger } from '@/utils/logger'
import { parseToDate } from '@/utils/timezone'
import { normalizeTrashItem } from './trashMapper'

const MAX_BULK_DELETE_BATCH = 100
const RESTORE_CONCURRENCY = 5

export function getTrashItemKey(item) {
  return `${item.type}-${item.id}`
}

export function useTrash() {
  const search = ref('')
  const isBulkMutating = ref(false)
  const mutatingKeys = ref(new Set())
  let isUnmounted = false

  const setItemMutating = (key, active) => {
    const next = new Set(mutatingKeys.value)
    if (active) {
      next.add(key)
    } else {
      next.delete(key)
    }
    mutatingKeys.value = next
  }

  const trashList = useListQuery({
    limit: PAGINATION.MAX_LIMIT,
    getKey: getTrashItemKey,
    fetcher: async (params, options) => {
      const [docResult, folderResult] = await Promise.allSettled([
        TrashApi.getDocuments(params, options),
        TrashApi.getFolders(params, options),
      ])

      const docFailed = docResult.status !== 'fulfilled'
      const folderFailed = folderResult.status !== 'fulfilled'
      if (docFailed && folderFailed) {
        throw docResult.reason || folderResult.reason
      }

      let docItems = []
      let folderItems = []
      let partialError = null

      if (!docFailed) {
        try {
          docItems = normalizeListResponse(docResult.value).items.map((doc) =>
            normalizeTrashItem(doc, TRASH_ITEM_TYPE.DOCUMENT),
          )
        } catch (err) {
          partialError = err
        }
      } else if (!isCanceledError(docResult.reason)) {
        partialError = docResult.reason
      }

      if (!folderFailed) {
        try {
          folderItems = normalizeListResponse(folderResult.value).items.map((folder) =>
            normalizeTrashItem(folder, TRASH_ITEM_TYPE.FOLDER),
          )
        } catch (err) {
          partialError = partialError || err
        }
      } else if (!isCanceledError(folderResult.reason)) {
        partialError = partialError || folderResult.reason
      }

      if (partialError && docItems.length === 0 && folderItems.length === 0) {
        throw partialError
      }
      if (partialError && !isUnmounted) {
        logger.warn('useTrash', 'Partial failure loading trash list', partialError)
      }

      const combined = [...docItems, ...folderItems]
      return { items: combined, total: combined.length }
    },
    onError: (error) => {
      logger.error('useTrash', 'Failed to load trash items', error)
    },
  })

  const documents = trashList.items
  const loading = trashList.loading
  const error = trashList.error
  const processing = computed(() => trashList.loading.value || isBulkMutating.value)

  const getAutoDeleteInfo = (deletedAt, mode = 'date') => {
    const deletedDate = parseToDate(deletedAt)
    if (!deletedDate) return '—'

    const autoDeleteDate = new Date(deletedDate)
    autoDeleteDate.setDate(autoDeleteDate.getDate() + TRASH_RETENTION_DAYS)

    if (mode === 'remaining') {
      const diff = Math.ceil((autoDeleteDate.getTime() - Date.now()) / (1000 * 60 * 60 * 24))
      if (diff <= 0) return translate('trash.remaining.expired')
      if (diff === 1) return translate('trash.remaining.oneDayLeft')
      return translate('trash.remaining.daysLeft', { days: diff })
    }

    return formatDate(autoDeleteDate)
  }

  const fetchDocuments = () => trashList.fetch()

  const handleRestore = async (item) => {
    if (!item?.id || isBulkMutating.value) return false
    const key = getTrashItemKey(item)
    if (mutatingKeys.value.has(key)) return false
    setItemMutating(key, true)
    try {
      if (item.type === TRASH_ITEM_TYPE.FOLDER) {
        await TrashApi.restoreFolder(item.id, { silentError: true })
      } else {
        await TrashApi.restoreDocument(item.id, { folder_id: null }, { silentError: true })
      }
      if (isUnmounted) return false
      await fetchDocuments()
      if (isUnmounted) return false
      ToastService.success(translate('trash.messages.restoreSuccess'))
      window.dispatchEvent(
        new CustomEvent(APP_DOM_EVENTS.DOCUMENT_RESTORED, {
          detail: {
            id: item.id,
            type: item.type,
            name: item.type === TRASH_ITEM_TYPE.FOLDER ? item.name : item.original_name,
          },
        }),
      )
      return true
    } catch (err) {
      if (!isCanceledError(err) && !isUnmounted) {
        logger.error('useTrash', 'Failed to restore item', err)
        ToastService.error(extractApiErrorMessage(err, translate('trash.messages.restoreFailed')))
      }
      return false
    } finally {
      if (!isUnmounted) {
        setItemMutating(key, false)
      }
    }
  }

  const handleRestoreBulk = async (items) => {
    if (!Array.isArray(items) || items.length === 0 || isBulkMutating.value) {
      return { success: false, successCount: 0, failCount: 0, total: 0 }
    }
    isBulkMutating.value = true
    try {
      let successCount = 0
      let failCount = 0

      for (let i = 0; i < items.length; i += RESTORE_CONCURRENCY) {
        if (isUnmounted) break
        const batch = items.slice(i, i + RESTORE_CONCURRENCY)
        const results = await Promise.allSettled(
          batch.map((item) =>
            item.type === TRASH_ITEM_TYPE.FOLDER
              ? TrashApi.restoreFolder(item.id, { silentError: true })
              : TrashApi.restoreDocument(item.id, { folder_id: null }, { silentError: true }),
          ),
        )
        const batchSuccess = results.filter((r) => r.status === 'fulfilled').length
        successCount += batchSuccess
        failCount += results.length - batchSuccess
      }

      if (isUnmounted) {
        return { success: false, successCount, failCount, total: items.length }
      }

      if (successCount > 0) {
        window.dispatchEvent(
          new CustomEvent(APP_DOM_EVENTS.DOCUMENT_RESTORED, { detail: { count: successCount } }),
        )
      }

      await fetchDocuments()
      return {
        success: successCount > 0,
        successCount,
        failCount,
        total: items.length,
      }
    } finally {
      if (!isUnmounted) {
        isBulkMutating.value = false
      }
    }
  }

  const handleHardDelete = async (item) => {
    if (!item?.id || isBulkMutating.value) return false
    const targetKey = getTrashItemKey(item)
    if (mutatingKeys.value.has(targetKey)) return false
    setItemMutating(targetKey, true)
    try {
      await TrashApi.hardDeleteBulk(
        { items: [{ id: item.id, type: item.type }] },
        { silentError: true },
      )
      if (isUnmounted) return false
      documents.value = documents.value.filter((d) => getTrashItemKey(d) !== targetKey)
      trashList.total.value = documents.value.length
      ToastService.success(translate('trash.messages.deleteSuccess'))
      return true
    } catch (err) {
      if (!isCanceledError(err) && !isUnmounted) {
        logger.error('useTrash', 'Hard delete failed', err)
        ToastService.error(extractApiErrorMessage(err, translate('trash.messages.deleteFailed')))
      }
      return false
    } finally {
      if (!isUnmounted) {
        setItemMutating(targetKey, false)
      }
    }
  }

  const handleHardDeleteBulk = async (items) => {
    if (!Array.isArray(items) || items.length === 0 || isBulkMutating.value) {
      return { success: false, count: 0, failedCount: 0 }
    }
    isBulkMutating.value = true
    try {
      const deletedKeys = new Set()
      let totalFailed = 0
      let lastWarnMessage = ''

      for (let i = 0; i < items.length; i += MAX_BULK_DELETE_BATCH) {
        if (isUnmounted) break
        const chunk = items.slice(i, i + MAX_BULK_DELETE_BATCH)
        const payload = chunk.map((item) => ({ id: item.id, type: item.type }))
        const res = await TrashApi.hardDeleteBulk({ items: payload }, { silentError: true })
        if (
          !res ||
          typeof res !== 'object' ||
          Array.isArray(res) ||
          !Array.isArray(res.deleted_items)
        ) {
          throw createInvalidResponseError('Invalid bulk hard-delete response payload')
        }
        res.deleted_items.forEach((d) => deletedKeys.add(`${d.type}-${d.id}`))

        const failedCount = Number(res.failed_to_delete ?? 0)
        if (Number.isFinite(failedCount) && failedCount > 0) {
          totalFailed += failedCount
          lastWarnMessage = res.message || translate('trash.messages.deleteFailed')
        }
      }

      if (isUnmounted) {
        return { success: false, count: 0, failedCount: totalFailed }
      }

      documents.value = documents.value.filter((d) => !deletedKeys.has(getTrashItemKey(d)))
      trashList.total.value = documents.value.length

      return {
        success: deletedKeys.size > 0,
        count: deletedKeys.size,
        failedCount: totalFailed,
        warnMessage: lastWarnMessage,
      }
    } finally {
      if (!isUnmounted) {
        isBulkMutating.value = false
      }
    }
  }

  const handleEmptyTrash = async () => {
    if (isBulkMutating.value) return false
    isBulkMutating.value = true
    try {
      await TrashApi.emptyTrash({ silentError: true })
      if (isUnmounted) return false
      documents.value = []
      trashList.total.value = 0
      ToastService.success(translate('trash.messages.deleteSuccess'))
      return true
    } catch (err) {
      if (!isCanceledError(err) && !isUnmounted) {
        logger.error('useTrash', 'Empty trash failed', err)
        ToastService.error(extractApiErrorMessage(err, translate('trash.messages.deleteFailed')))
      }
      return false
    } finally {
      if (!isUnmounted) {
        isBulkMutating.value = false
      }
    }
  }

  const filteredDocuments = computed(() => {
    const query = String(search.value ?? '')
      .trim()
      .toLowerCase()
    if (!query) return documents.value
    return documents.value.filter((item) =>
      String(item.displayName ?? '')
        .toLowerCase()
        .includes(query),
    )
  })

  onMounted(() => {
    isUnmounted = false
    fetchDocuments()
  })
  onBeforeUnmount(() => {
    isUnmounted = true
    trashList.abort()
  })

  return {
    documents,
    filteredDocuments,
    search,
    loading,
    error,
    processing,
    mutatingKeys,
    fetchDocuments,
    formatSize: formatFileSize,
    formatDate: (dateStr) => formatDate(dateStr),
    getAutoDeleteInfo,
    getFileType,
    getTrashItemKey,
    handleRestore,
    handleRestoreBulk,
    handleHardDelete,
    handleHardDeleteBulk,
    handleEmptyTrash,
  }
}

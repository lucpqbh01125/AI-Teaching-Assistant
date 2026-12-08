import { ref, computed, onMounted, onUnmounted } from 'vue'
import { TrashApi } from '@/api'
import { useListQuery } from '@/composables'
import { APP_DOM_EVENTS, PAGINATION, TRASH_ITEM_TYPE, TRASH_RETENTION_DAYS } from '@/constants'
import { translate } from '@/plugins/i18n'
import ToastService from '@/services/toast.service'
import { formatDate } from '@/utils/date'
import { extractApiErrorMessage } from '@/utils/error'
import { formatFileSize, getFileType } from '@/utils/file'
import { normalizeListResponse } from '@/utils/list'
import { logger } from '@/utils/logger'
import { normalizeTrashItem } from './trashMapper'

export function getTrashItemKey(item) {
  return `${item.type}-${item.id}`
}

export function useTrash() {
  const search = ref('')
  const mutating = ref(false)

  const trashList = useListQuery({
    limit: PAGINATION.MAX_LIMIT,
    getKey: getTrashItemKey,
    fetcher: async (params, options) => {
      const [docRaw, folderRaw] = await Promise.all([
        TrashApi.getDocuments(params, options),
        TrashApi.getFolders(params, options),
      ])

      const docItems = normalizeListResponse(docRaw).items.map((doc) =>
        normalizeTrashItem(doc, TRASH_ITEM_TYPE.DOCUMENT)
      )

      const folderItems = normalizeListResponse(folderRaw).items.map((folder) =>
        normalizeTrashItem(folder, TRASH_ITEM_TYPE.FOLDER)
      )

      const combined = [...docItems, ...folderItems]
      return { items: combined, total: combined.length }
    },
    onError: (error) => {
      logger.error('useTrash', 'Failed to load trash items', error)
    },
  })

  const documents = trashList.items
  const processing = computed(() => trashList.loading.value || mutating.value)

  const getAutoDeleteInfo = (deletedAt, mode = 'date') => {
    if (!deletedAt) return '—'
    const deletedDate = new Date(deletedAt)
    if (Number.isNaN(deletedDate.getTime())) return '—'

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
    if (!item?.id) return
    mutating.value = true
    try {
      if (item.type === TRASH_ITEM_TYPE.FOLDER) {
        await TrashApi.restoreFolder(item.id, { silentError: true })
      } else {
        await TrashApi.restoreDocument(item.id, { folder_id: null }, { silentError: true })
      }
      await fetchDocuments()
      ToastService.success(translate('trash.messages.restoreSuccess'))
      window.dispatchEvent(
        new CustomEvent(APP_DOM_EVENTS.DOCUMENT_RESTORED, {
          detail: {
            id: item.id,
            type: item.type,
            name: item.type === TRASH_ITEM_TYPE.FOLDER ? item.name : item.original_name,
          },
        })
      )
    } catch (error) {
      logger.error('useTrash', 'Failed to restore item', error)
      ToastService.error(extractApiErrorMessage(error, translate('trash.messages.restoreFailed')))
    } finally {
      mutating.value = false
    }
  }

  const handleRestoreBulk = async (items) => {
    if (!Array.isArray(items) || items.length === 0) {
      return { success: false, successCount: 0, failCount: 0, total: 0 }
    }
    mutating.value = true
    try {
      const results = await Promise.allSettled(
        items.map((item) =>
          item.type === TRASH_ITEM_TYPE.FOLDER
            ? TrashApi.restoreFolder(item.id, { silentError: true })
            : TrashApi.restoreDocument(item.id, { folder_id: null }, { silentError: true })
        )
      )

      const successCount = results.filter((r) => r.status === 'fulfilled').length
      const failCount = results.length - successCount

      if (successCount > 0) {
        window.dispatchEvent(
          new CustomEvent(APP_DOM_EVENTS.DOCUMENT_RESTORED, { detail: { count: successCount } })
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
      mutating.value = false
    }
  }

  const handleHardDelete = async (item) => {
    if (!item?.id) return
    mutating.value = true
    try {
      await TrashApi.hardDeleteBulk({ items: [{ id: item.id, type: item.type }] }, { silentError: true })
      const targetKey = getTrashItemKey(item)
      documents.value = documents.value.filter((d) => getTrashItemKey(d) !== targetKey)
      ToastService.success(translate('trash.messages.deleteSuccess'))
    } catch (error) {
      logger.error('useTrash', 'Hard delete failed', error)
      ToastService.error(extractApiErrorMessage(error, translate('trash.messages.deleteFailed')))
    } finally {
      mutating.value = false
    }
  }

  const handleHardDeleteBulk = async (items) => {
    if (!Array.isArray(items) || items.length === 0) {
      return { success: false, count: 0 }
    }
    mutating.value = true
    try {
      const payload = items.map((item) => ({ id: item.id, type: item.type }))
      await TrashApi.hardDeleteBulk({ items: payload }, { silentError: true })

      const deletedKeys = new Set(items.map(getTrashItemKey))
      documents.value = documents.value.filter((d) => !deletedKeys.has(getTrashItemKey(d)))
      return { success: true, count: items.length }
    } finally {
      mutating.value = false
    }
  }

  const filteredDocuments = computed(() => {
    const query = search.value.trim().toLowerCase()
    if (!query) return documents.value
    return documents.value.filter((item) => item.displayName.toLowerCase().includes(query))
  })

  onMounted(fetchDocuments)
  onUnmounted(trashList.abort)

  return {
    documents,
    filteredDocuments,
    search,
    processing,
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
  }
}

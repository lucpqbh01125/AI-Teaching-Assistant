import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { FolderApi } from '@/api'
import { useAbortController } from '@/composables'
import {
  APP_DOM_EVENTS,
  DOCUMENT_FILTER_OPTIONS,
  DOCUMENT_SORT_OPTIONS,
  DOCUMENT_UI_LIMITS,
  TRASH_ITEM_TYPE,
} from '@/constants'
import { formatDate } from '@/utils/date'
import { extractApiErrorMessage, isCanceledError } from '@/utils/error'
import { formatFileSize, getFileType, truncateFileName } from '@/utils/file'
import { buildListParams, normalizeListResponse } from '@/utils/list'
import { logger } from '@/utils/logger'
import { parseToDate } from '@/utils/timezone'
import { translate } from '@/plugins/i18n'
import {
  mapDocumentItem,
  mapDocumentToGridItem,
  mapFolderItem,
  mapFolderToGridItem,
} from './documentMapper'
import { useDocumentActions } from './useDocumentActions'
import { useFolderActions } from './useFolderActions'

const SORT_MAP = Object.freeze({
  latest: DOCUMENT_SORT_OPTIONS.DATE_DESC,
  date_desc: DOCUMENT_SORT_OPTIONS.DATE_DESC,
  oldest: DOCUMENT_SORT_OPTIONS.DATE_ASC,
  date_asc: DOCUMENT_SORT_OPTIONS.DATE_ASC,
  name_asc: DOCUMENT_SORT_OPTIONS.NAME_ASC,
  name_desc: DOCUMENT_SORT_OPTIONS.NAME_DESC,
  size_asc: DOCUMENT_SORT_OPTIONS.SIZE_ASC,
  size_desc: DOCUMENT_SORT_OPTIONS.SIZE_DESC,
})

const FILTER_MAP = Object.freeze({
  all: DOCUMENT_FILTER_OPTIONS.ALL,
  Folder: DOCUMENT_FILTER_OPTIONS.FOLDER,
  folder: DOCUMENT_FILTER_OPTIONS.FOLDER,
  PDF: DOCUMENT_FILTER_OPTIONS.PDF,
  DOCX: DOCUMENT_FILTER_OPTIONS.DOCX,
  PPTX: DOCUMENT_FILTER_OPTIONS.PPTX,
  XLSX: 'xlsx',
})

function normalizeFilterType(rawType) {
  const key = String(rawType ?? DOCUMENT_FILTER_OPTIONS.ALL).trim()
  return FILTER_MAP[key] || key.toLowerCase() || DOCUMENT_FILTER_OPTIONS.ALL
}

/**
 * Orchestrator composable for Documents workspace (SRP).
 * Coordinates listing/filtering state with focused document & folder action composables.
 */
export function useDocuments({ autoFetch = true } = {}) {
  const documents = ref([])
  const foldersList = ref([])
  const selectedFolderId = ref(null)
  const selectedType = ref(DOCUMENT_FILTER_OPTIONS.ALL)
  const searchQuery = ref('')
  const sortBy = ref(DOCUMENT_SORT_OPTIONS.DATE_DESC)
  const processing = ref(false)
  const processingItemKeys = ref(new Set())
  const loading = ref(false)
  const fetchError = ref('')
  let lastLoadedFolderId = null

  const fileInput = ref(null)
  const folderFileInput = ref(null)

  const { newSignal, abort: abortInFlight } = useAbortController({ autoCleanup: false })

  const fetchDocumentsByFolder = async (folderId = selectedFolderId.value) => {
    const signal = newSignal()
    const isFolderChanged = String(folderId ?? '') !== String(lastLoadedFolderId ?? '')
    if (isFolderChanged) {
      documents.value = []
    }
    loading.value = true
    fetchError.value = ''

    try {
      const backendSort = SORT_MAP[sortBy.value] || DOCUMENT_SORT_OPTIONS.DATE_DESC
      const backendFilter = normalizeFilterType(selectedType.value)

      const contentsParams = buildListParams({
        folder_id: folderId,
        sort_by: backendSort,
        filter_by: backendFilter,
      })

      const requests = [FolderApi.getContents(contentsParams, { signal, silentError: true })]

      if (folderId) {
        requests.push(
          FolderApi.getContents(
            buildListParams({
              filter_by: DOCUMENT_FILTER_OPTIONS.FOLDER,
              sort_by: DOCUMENT_SORT_OPTIONS.DATE_DESC,
            }),
            { signal, silentError: true },
          ),
        )
      }

      const settled = await Promise.allSettled(requests)
      if (signal.aborted) return

      const contentsOutcome = settled[0]
      if (contentsOutcome.status !== 'fulfilled') {
        throw contentsOutcome.reason
      }
      const contentsRes = normalizeListResponse(contentsOutcome.value)

      let rootFoldersRes = null
      if (settled.length > 1) {
        const rootOutcome = settled[1]
        if (rootOutcome.status === 'fulfilled') {
          try {
            rootFoldersRes = normalizeListResponse(rootOutcome.value)
          } catch (err) {
            logger.warn('useDocuments', 'Invalid root folders response', err)
          }
        } else if (!isCanceledError(rootOutcome.reason)) {
          logger.warn('useDocuments', 'Failed to refresh root folders list', rootOutcome.reason)
        }
      }

      if (rootFoldersRes) {
        foldersList.value = rootFoldersRes.items.map(mapFolderItem)
      } else if (!folderId && backendFilter === DOCUMENT_FILTER_OPTIONS.ALL) {
        foldersList.value = contentsRes.items
          .filter((item) => item.type === TRASH_ITEM_TYPE.FOLDER)
          .map(mapFolderItem)
      } else if (!folderId && backendFilter === DOCUMENT_FILTER_OPTIONS.FOLDER) {
        foldersList.value = contentsRes.items.map(mapFolderItem)
      }

      const docsFromFolder = contentsRes.items.filter(
        (item) => item.type === TRASH_ITEM_TYPE.DOCUMENT,
      )
      documents.value = docsFromFolder.map((documentItem) =>
        mapDocumentItem(documentItem, { fromFolderContents: true }),
      )
      lastLoadedFolderId = folderId ?? null
    } catch (error) {
      if (!isCanceledError(error)) {
        logger.error('useDocuments', 'Failed to fetch folder contents', error)
        fetchError.value = extractApiErrorMessage(error, translate('errors.loadFailed'))
      }
    } finally {
      if (!signal.aborted) {
        loading.value = false
      }
    }
  }

  const refreshCurrentFolder = () => fetchDocumentsByFolder(selectedFolderId.value)

  const documentActions = useDocumentActions({
    documents,
    selectedFolderId,
    processing,
    processingItemKeys,
    fileInput,
    refreshCurrentFolder,
  })

  const folderActions = useFolderActions({
    foldersList,
    selectedFolderId,
    processing,
    processingItemKeys,
    folderFileInput,
    refreshCurrentFolder,
  })

  watch([sortBy, selectedType], refreshCurrentFolder)

  const goToFolder = (folderId) => {
    selectedFolderId.value = folderId
    fetchDocumentsByFolder(folderId)
  }

  const filterByType = (type) => {
    selectedType.value = normalizeFilterType(type)
  }

  const topFolders = computed(() =>
    [...foldersList.value]
      .sort(
        (firstFolder, secondFolder) =>
          (parseToDate(secondFolder.created_at)?.getTime() || 0) -
          (parseToDate(firstFolder.created_at)?.getTime() || 0),
      )
      .slice(0, DOCUMENT_UI_LIMITS.MAX_TOP_FOLDERS),
  )

  const recentFiles = computed(() => {
    let list = [...documents.value]
    const normalizedFilter = normalizeFilterType(selectedType.value)
    if (
      normalizedFilter !== DOCUMENT_FILTER_OPTIONS.ALL &&
      normalizedFilter !== DOCUMENT_FILTER_OPTIONS.FOLDER
    ) {
      list = list.filter((documentItem) => {
        const fileType = getFileType(documentItem.original_name || documentItem.file_type)
        return fileType.toLowerCase() === normalizedFilter
      })
    }

    return list
      .sort(
        (firstDoc, secondDoc) =>
          (parseToDate(secondDoc.created_at)?.getTime() || 0) -
          (parseToDate(firstDoc.created_at)?.getTime() || 0),
      )
      .slice(0, DOCUMENT_UI_LIMITS.MAX_RECENT_FILES)
      .map((documentItem) => ({
        ...documentItem,
        name: truncateFileName(
          documentItem.original_name,
          DOCUMENT_UI_LIMITS.TRUNCATE_FILENAME_LENGTH,
        ),
        fullName: documentItem.original_name,
        date: formatDate(documentItem.created_at),
        size: formatFileSize(documentItem.file_size),
      }))
  })

  const totalStorageBytes = computed(() =>
    documents.value.reduce(
      (totalBytes, documentItem) =>
        totalBytes + (Number(documentItem.file_size ?? documentItem.size) || 0),
      0,
    ),
  )

  const totalStorageFormatted = computed(() => formatFileSize(totalStorageBytes.value))

  const sortedAndFilteredItems = computed(() => {
    let result = []
    const normalizedFilter = normalizeFilterType(selectedType.value)
    if (selectedFolderId.value) {
      result = documents.value.map(mapDocumentToGridItem)
    } else if (normalizedFilter === DOCUMENT_FILTER_OPTIONS.FOLDER) {
      result = foldersList.value.map(mapFolderToGridItem)
    } else if (normalizedFilter === DOCUMENT_FILTER_OPTIONS.ALL) {
      result = [
        ...foldersList.value.map(mapFolderToGridItem),
        ...documents.value.map(mapDocumentToGridItem),
      ]
    } else {
      result = documents.value.map(mapDocumentToGridItem)
    }

    const normalizedQuery = String(searchQuery.value ?? '')
      .trim()
      .toLowerCase()
    if (normalizedQuery) {
      result = result.filter((item) =>
        String(item.displayName || item.name || '')
          .toLowerCase()
          .includes(normalizedQuery),
      )
    }

    return result
  })

  onMounted(() => {
    if (autoFetch) {
      refreshCurrentFolder()
    }
    window.addEventListener(APP_DOM_EVENTS.DOCUMENT_RESTORED, refreshCurrentFolder)
  })

  onBeforeUnmount(() => {
    abortInFlight()
    window.removeEventListener(APP_DOM_EVENTS.DOCUMENT_RESTORED, refreshCurrentFolder)
  })

  return {
    documents,
    foldersList,
    topFolders,
    selectedFolderId,
    selectedType,
    searchQuery,
    sortBy,
    processing,
    processingItemKeys,
    loading,
    fetchError,
    refreshCurrentFolder,
    totalStorageBytes,
    totalStorageFormatted,
    fileInput,
    folderFileInput,
    recentFiles,
    sortedAndFilteredItems,
    fetchDocumentsByFolder,
    goToFolder,
    filterByType,
    formatSize: formatFileSize,
    formatDate,
    truncateFileName,
    getFileType,
    ...documentActions,
    ...folderActions,
  }
}

import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { DocumentApi, FolderApi } from '@/api'
import { useAbortController } from '@/composables'
import {
  APP_DOM_EVENTS,
  DOCUMENT_FILTER_OPTIONS,
  DOCUMENT_SORT_OPTIONS,
  DOCUMENT_UI_LIMITS,
} from '@/constants'
import { formatDate } from '@/utils/date'
import { isCanceledError } from '@/utils/error'
import { formatFileSize, getFileType, truncateFileName } from '@/utils/file'
import { buildListParams, normalizeListResponse } from '@/utils/list'
import { logger } from '@/utils/logger'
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

/**
 * Orchestrator composable for Documents workspace (SRP).
 * Coordinates listing/filtering state with focused document & folder action composables.
 */
export function useDocuments() {
  const documents = ref([])
  const foldersList = ref([])
  const selectedFolderId = ref(null)
  const selectedType = ref('all')
  const searchQuery = ref('')
  const sortBy = ref(DOCUMENT_SORT_OPTIONS.DATE_DESC)
  const processing = ref(false)
  const loading = ref(false)

  const fileInput = ref(null)
  const folderFileInput = ref(null)

  const { newSignal, abort: abortInFlight } = useAbortController({ autoCleanup: false })

  const fetchDocumentsByFolder = async (folderId = selectedFolderId.value) => {
    const signal = newSignal()
    loading.value = true

    try {
      const backendSort = SORT_MAP[sortBy.value] || DOCUMENT_SORT_OPTIONS.DATE_DESC
      const backendFilter = FILTER_MAP[selectedType.value] || selectedType.value.toLowerCase()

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
            { signal, silentError: true }
          )
        )
      }

      const [contentsRaw, rootFoldersRaw] = await Promise.all(requests)
      const contentsRes = normalizeListResponse(contentsRaw)
      const rootFoldersRes = rootFoldersRaw ? normalizeListResponse(rootFoldersRaw) : null

      if (rootFoldersRes) {
        foldersList.value = rootFoldersRes.items.map(mapFolderItem)
      } else if (!folderId && backendFilter === DOCUMENT_FILTER_OPTIONS.ALL) {
        foldersList.value = contentsRes.items
          .filter((item) => item.type === 'folder')
          .map(mapFolderItem)
      } else if (!folderId && backendFilter === DOCUMENT_FILTER_OPTIONS.FOLDER) {
        foldersList.value = contentsRes.items.map(mapFolderItem)
      }

      const docsFromFolder = contentsRes.items.filter((item) => item.type === 'document')

      if (!folderId && selectedType.value === 'all') {
        try {
          const allDocsRaw = await DocumentApi.getList(
            buildListParams({ folder_id: 'all' }),
            { signal, silentError: true }
          )
          documents.value = normalizeListResponse(allDocsRaw).items.map((doc) =>
            mapDocumentItem(doc)
          )
        } catch (err) {
          if (isCanceledError(err)) return
          documents.value = docsFromFolder.map((doc) =>
            mapDocumentItem(doc, { fromFolderContents: true })
          )
        }
      } else {
        documents.value = docsFromFolder.map((doc) =>
          mapDocumentItem(doc, { fromFolderContents: true })
        )
      }
    } catch (error) {
      if (!isCanceledError(error)) {
        logger.error('useDocuments', 'Failed to fetch folder contents', error)
        documents.value = []
      }
    } finally {
      loading.value = false
    }
  }

  const refreshCurrentFolder = () => fetchDocumentsByFolder(selectedFolderId.value)

  const documentActions = useDocumentActions({
    documents,
    selectedFolderId,
    processing,
    fileInput,
    refreshCurrentFolder,
  })

  const folderActions = useFolderActions({
    foldersList,
    selectedFolderId,
    processing,
    folderFileInput,
    refreshCurrentFolder,
  })

  watch([sortBy, selectedType], refreshCurrentFolder)

  const goToFolder = (folderId) => {
    selectedFolderId.value = folderId
    fetchDocumentsByFolder(folderId)
  }

  const filterByType = (type) => {
    selectedType.value = type
  }

  const topFolders = computed(() =>
    [...foldersList.value]
      .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
      .slice(0, DOCUMENT_UI_LIMITS.MAX_TOP_FOLDERS)
  )

  const recentFiles = computed(() => {
    let list = [...documents.value]
    if (selectedType.value !== 'all' && selectedType.value !== 'Folder') {
      list = list.filter((doc) => {
        const type = getFileType(doc.original_name || doc.file_type)
        return type === selectedType.value
      })
    }

    return list
      .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
      .slice(0, DOCUMENT_UI_LIMITS.MAX_RECENT_FILES)
      .map((doc) => ({
        ...doc,
        name: truncateFileName(doc.original_name, DOCUMENT_UI_LIMITS.TRUNCATE_FILENAME_LENGTH),
        fullName: doc.original_name,
        date: formatDate(doc.created_at),
        size: formatFileSize(doc.file_size),
      }))
  })

  const totalStorageBytes = computed(() =>
    documents.value.reduce((acc, doc) => acc + (Number(doc.file_size ?? doc.size) || 0), 0)
  )

  const totalStorageFormatted = computed(() => formatFileSize(totalStorageBytes.value))

  const sortedAndFilteredItems = computed(() => {
    let result = []
    if (selectedFolderId.value) {
      result = documents.value.map(mapDocumentToGridItem)
    } else if (selectedType.value === 'Folder') {
      result = foldersList.value.map(mapFolderToGridItem)
    } else if (selectedType.value === 'all') {
      result = [
        ...foldersList.value.map(mapFolderToGridItem),
        ...documents.value.map(mapDocumentToGridItem),
      ]
    } else {
      result = documents.value.map(mapDocumentToGridItem)
    }

    const q = searchQuery.value.trim().toLowerCase()
    if (q) {
      result = result.filter((item) => (item.displayName || item.name || '').toLowerCase().includes(q))
    }

    return result
  })

  onMounted(() => {
    refreshCurrentFolder()
    window.addEventListener(APP_DOM_EVENTS.DOCUMENT_RESTORED, refreshCurrentFolder)
  })

  onUnmounted(() => {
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
    loading,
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

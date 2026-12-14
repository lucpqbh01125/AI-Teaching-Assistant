<template>
  <main class="main-content">
    <div class="documents-page">
      <VPageBanner
        :title="t('documents.title')"
        :subtitle="t('documents.subtitle')"
        :icon="APP_ICONS.DOCUMENTS"
        tone="primary"
      >
        <template #actions>
          <v-menu offset-y>
            <template #activator="{ props }">
              <VButton
                variant="primary"
                size="sm"
                :icon="APP_ICONS.ADD"
                :label="t('documents.newButton')"
                v-bind="props"
              />
            </template>

            <v-list>
              <v-list-item @click="triggerFileInput()">{{ t('documents.newFile') }}</v-list-item>
              <v-list-item @click="openCreateFolder()">{{ t('documents.newFolder') }}</v-list-item>
            </v-list>
          </v-menu>

          <v-menu offset-y>
            <template #activator="{ props }">
              <VButton
                variant="secondary"
                size="sm"
                :icon="APP_ICONS.FILTER"
                :label="t('documents.filters')"
                v-bind="props"
              />
            </template>

            <v-list>
              <v-list-item @click="filterByType(DOCUMENT_FILTER_OPTIONS.ALL)">
                {{ t('documents.filterAll') }}
              </v-list-item>
              <v-list-item @click="filterByType(DOCUMENT_FILTER_OPTIONS.PDF)">PDF</v-list-item>
              <v-list-item @click="filterByType(DOCUMENT_FILTER_OPTIONS.DOCX)">DOCX</v-list-item>
              <v-list-item @click="filterByType(DOCUMENT_FILTER_OPTIONS.PPTX)">PPTX</v-list-item>
              <v-list-item @click="filterByType(DOCUMENT_FILTER_OPTIONS.FOLDER)">
                {{ t('documents.filterFolder') }}
              </v-list-item>
            </v-list>
          </v-menu>

          <v-menu offset-y>
            <template #activator="{ props }">
              <VButton
                variant="secondary"
                size="sm"
                :icon="APP_ICONS.SORT"
                :label="t('documents.sortBy')"
                v-bind="props"
              />
            </template>

            <v-list>
              <v-list-item @click="updateSorting(DOCUMENT_SORT_OPTIONS.DATE_DESC)">
                {{ t('documents.sortLatest') }}
              </v-list-item>
              <v-list-item @click="updateSorting(DOCUMENT_SORT_OPTIONS.DATE_ASC)">
                {{ t('documents.sortOldest') }}
              </v-list-item>
              <v-list-item @click="updateSorting(DOCUMENT_SORT_OPTIONS.NAME_ASC)">
                {{ t('documents.sortNameAsc') }}
              </v-list-item>
              <v-list-item @click="updateSorting(DOCUMENT_SORT_OPTIONS.NAME_DESC)">
                {{ t('documents.sortNameDesc') }}
              </v-list-item>
              <v-list-item @click="updateSorting(DOCUMENT_SORT_OPTIONS.SIZE_DESC)">
                {{ t('documents.sortSizeDesc') }}
              </v-list-item>
              <v-list-item @click="updateSorting(DOCUMENT_SORT_OPTIONS.SIZE_ASC)">
                {{ t('documents.sortSizeAsc') }}
              </v-list-item>
            </v-list>
          </v-menu>
        </template>
      </VPageBanner>

      <div class="doc-kpi-strip r-grid-4">
        <VStatCard
          :label="t('documents.totalFilesLabel')"
          :value="documents.length"
          :icon="APP_ICONS.FILE"
          tone="blue"
        />
        <VStatCard
          :label="t('documents.totalFoldersLabel')"
          :value="foldersList.length"
          :icon="APP_ICONS.FOLDER"
          tone="purple"
        />
        <VStatCard
          :label="t('documents.storageUsedLabel')"
          :value="totalStorageFormatted"
          :icon="APP_ICONS.STORAGE"
          tone="green"
        />
        <VStatCard
          :label="t('documents.activeFilterLabel')"
          :value="activeFilterLabel"
          :icon="APP_ICONS.FILTER"
          tone="amber"
        />
      </div>

      <CreateFolderDialog
        v-model="createFolderDialog"
        v-model:folder-name="newFolderName"
        v-model:folder-description="newFolderDescription"
        :processing="processing"
        @file-change="onFolderFileChange"
        @submit="submitCreateFolder"
      />

      <input
        ref="fileInput"
        type="file"
        :accept="ACCEPTED_DOCUMENT_EXTENSIONS"
        class="hidden-file-input"
        @change="handleFileSelect"
      />

      <DocumentUploadZone
        :processing="processing"
        @browse="triggerFileInput()"
        @upload-file="uploadFile"
      />

      <div class="doc-toolbar">
        <div class="doc-search-box">
          <VInput
            v-model="searchQuery"
            type="search"
            size="md"
            :icon="APP_ICONS.SEARCH"
            :placeholder="t('documents.searchPlaceholder')"
            :clear-label="t('common.clear')"
            clearable
          />
        </div>

        <div class="doc-toolbar__right">
          <button
            v-if="selectedType !== 'all'"
            type="button"
            class="active-filter-chip"
            @click="filterByType('all')"
          >
            <span>{{ activeFilterLabel }}</span>
            <VIcon :icon="APP_ICONS.CLOSE" size="0.9286rem" />
          </button>

          <div class="view-mode-toggle" role="group" :aria-label="t('documents.viewList')">
            <button
              type="button"
              class="view-mode-btn"
              :class="{ 'is-active': viewMode === 'list' }"
              :title="t('documents.viewList')"
              :aria-label="t('documents.viewList')"
              @click="viewMode = 'list'"
            >
              <VIcon :icon="APP_ICONS.LIST_VIEW" size="1.2143rem" />
            </button>
            <button
              type="button"
              class="view-mode-btn"
              :class="{ 'is-active': viewMode === 'grid' }"
              :title="t('documents.viewGrid')"
              :aria-label="t('documents.viewGrid')"
              @click="viewMode = 'grid'"
            >
              <VIcon :icon="APP_ICONS.GRID_VIEW" size="1.2143rem" />
            </button>
          </div>
        </div>
      </div>

      <div v-if="selectedFolderId && isDesktop" class="breadcrumb-section">
        <VBreadcrumb :items="folderBreadcrumbs" />
      </div>

      <div v-else-if="selectedFolderId" class="mobile-folder-bar">
        <VButton
          variant="ghost"
          size="sm"
          :icon="APP_ICONS.CHEVRON_LEFT"
          :label="t('documents.allDocuments')"
          @click="navigateToFolder(null)"
        />
        <span class="mobile-folder-bar__name">{{ currentFolderName }}</span>
      </div>

      <DocumentFoldersGrid
        :folders="topFolders"
        :selected-folder-id="selectedFolderId"
        :format-size="formatSize"
        @select-folder="navigateToFolder"
      />

      <DocumentRecentGrid :recent-files="recentFiles" @view-file="handleView" />

      <DocumentTable
        :items="sortedAndFilteredItems"
        :loading="loading"
        :error="fetchError"
        :busy-keys="processingItemKeys"
        :view-mode="viewMode"
        :has-search="Boolean(searchQuery.trim()) || selectedType !== 'all'"
        :format-size="formatSize"
        :format-date="formatDate"
        @open-folder="navigateToFolder"
        @view-file="handleView"
        @download-file="handleDownload"
        @process-file="handleProcess"
        @delete-file="handleDelete"
        @upload-folder="triggerFolderFileUpload"
        @delete-folder="deleteFolder"
        @upload-new="triggerFileInput()"
        @clear-filters="clearDocumentFilters"
        @retry="refreshCurrentFolder"
      />
    </div>

    <input
      ref="folderFileInput"
      type="file"
      :accept="ACCEPTED_DOCUMENT_EXTENSIONS"
      class="hidden-file-input"
      @change="handleFolderUpload"
    />
  </main>
</template>

<script setup>
import { ref, computed, watch, onBeforeUnmount } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute, useRouter } from 'vue-router'
import { useBreadcrumb, useResponsive } from '@/composables'
import {
  ACCEPTED_DOCUMENT_EXTENSIONS,
  APP_ICONS,
  DOCUMENT_FILTER_OPTIONS,
  DOCUMENT_SORT_OPTIONS,
  ROUTES,
} from '@/constants'
import { useDocuments } from '@/modules/Documents'
import VBreadcrumb from '@/views/components/VBreadcrumb/VBreadcrumb.vue'
import VButton from '@/views/components/VButton/VButton.vue'
import VIcon from '@/views/components/VIcon/VIcon.vue'
import VInput from '@/views/components/VInput/VInput.vue'
import VPageBanner from '@/views/components/VPageBanner/VPageBanner.vue'
import VStatCard from '@/views/components/VStatCard/VStatCard.vue'
import CreateFolderDialog from '@/views/sections/Documents/CreateFolderDialog.vue'
import DocumentFoldersGrid from '@/views/sections/Documents/DocumentFoldersGrid.vue'
import DocumentRecentGrid from '@/views/sections/Documents/DocumentRecentGrid.vue'
import DocumentTable from '@/views/sections/Documents/DocumentTable.vue'
import DocumentUploadZone from '@/views/sections/Documents/DocumentUploadZone.vue'

const { t } = useI18n()
const route = useRoute()
const router = useRouter()
const { setDynamicBreadcrumbs, clearDynamicBreadcrumbs } = useBreadcrumb()
const { isDesktop } = useResponsive()
const createFolderDialog = ref(false)
const viewMode = ref('list')

const {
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
  totalStorageFormatted,
  fileInput,
  folderFileInput,
  newFolderName,
  newFolderDescription,
  recentFiles,
  sortedAndFilteredItems,
  triggerFileInput,
  uploadFile,
  handleFileSelect,
  handleDownload,
  handleView,
  handleDelete,
  handleProcess,
  resetNewFolderForm,
  createFolder,
  deleteFolder,
  triggerFolderFileUpload,
  handleFolderUpload,
  onFolderFileChange,
  goToFolder,
  filterByType,
  formatSize,
  formatDate,
} = useDocuments({ autoFetch: false })

const currentFolderName = computed(() => {
  if (!selectedFolderId.value) return ''
  const folder = foldersList.value.find(
    (folderItem) => String(folderItem.id) === String(selectedFolderId.value),
  )
  return folder ? folder.name : t('common.unknownFolder')
})

const navigateToFolder = (folderId) => {
  goToFolder(folderId)
  const nextQuery = folderId ? { folder: String(folderId) } : {}
  const currentQueryFolder = route.query.folder ? String(route.query.folder) : null
  const targetFolder = folderId ? String(folderId) : null
  if (currentQueryFolder !== targetFolder) {
    router.push({ path: ROUTES.DOCUMENTS, query: nextQuery })
  }
}

let hasInitialRouteSync = false
watch(
  () => route.query.folder,
  (queryFolder) => {
    const rawNumber = Number(queryFolder)
    const parsedId =
      queryFolder !== undefined &&
      queryFolder !== null &&
      String(queryFolder).trim() !== '' &&
      Number.isInteger(rawNumber) &&
      rawNumber > 0
        ? rawNumber
        : null
    if (!hasInitialRouteSync || String(selectedFolderId.value ?? '') !== String(parsedId ?? '')) {
      hasInitialRouteSync = true
      goToFolder(parsedId)
    }
  },
  { immediate: true },
)

const folderBreadcrumbs = computed(() => {
  if (!selectedFolderId.value) return []
  return [
    {
      label: t('documents.allDocuments'),
      icon: APP_ICONS.DOCUMENTS,
      onClick: () => navigateToFolder(null),
    },
    {
      label: currentFolderName.value,
      icon: APP_ICONS.FOLDER,
    },
  ]
})

watch(
  [selectedFolderId, currentFolderName],
  ([folderId, folderName]) => {
    if (folderId && folderName) {
      setDynamicBreadcrumbs([
        {
          rawLabel: folderName,
          icon: APP_ICONS.FOLDER,
        },
      ])
    } else {
      clearDynamicBreadcrumbs()
    }
  },
  { immediate: true },
)

watch(selectedFolderId, (folderId) => {
  if (!folderId && route.query.folder) {
    router.replace({ path: ROUTES.DOCUMENTS, query: {} })
  }
})

onBeforeUnmount(clearDynamicBreadcrumbs)

const activeFilterLabel = computed(() => {
  if (selectedType.value === DOCUMENT_FILTER_OPTIONS.ALL) return t('documents.filterAll')
  if (selectedType.value === DOCUMENT_FILTER_OPTIONS.FOLDER) return t('documents.filterFolder')
  return String(selectedType.value).toUpperCase()
})

const openCreateFolder = () => {
  resetNewFolderForm()
  createFolderDialog.value = true
}

const submitCreateFolder = async () => {
  const created = await createFolder()
  if (created) {
    createFolderDialog.value = false
  }
}

const updateSorting = (newSort) => {
  sortBy.value = newSort
}

const clearDocumentFilters = () => {
  searchQuery.value = ''
  if (selectedType.value !== DOCUMENT_FILTER_OPTIONS.ALL) {
    filterByType(DOCUMENT_FILTER_OPTIONS.ALL)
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
  max-width: 100%;
  box-sizing: border-box;
}

.documents-page {
  width: 100%;
  max-width: 100%;
}

.doc-kpi-strip {
  margin-bottom: var(--section-gap, 1.5rem);
}

.hidden-file-input {
  display: none;
}

.doc-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.8571rem;
  margin-bottom: var(--section-gap, 1.5rem);
  flex-wrap: wrap;
}

.doc-search-box {
  position: relative;
  flex: 1;
  min-width: 14rem;
  max-width: 28rem;
  display: flex;
  align-items: center;
}

.doc-toolbar__right {
  display: flex;
  align-items: center;
  gap: 0.6429rem;
}

.active-filter-chip {
  display: inline-flex;
  align-items: center;
  gap: 0.3571rem;
  padding: 0.4286rem 0.7857rem;
  border-radius: var(--radius-pill, 71.3571rem);
  border: 0.0714rem solid var(--color-primary-200);
  background: var(--color-primary-50);
  color: var(--color-primary-600);
  font-size: 0.8571rem;
  font-weight: 600;
  cursor: pointer;
}

.view-mode-toggle {
  display: inline-flex;
  align-items: center;
  padding: 0.2143rem;
  background: var(--color-surface);
  border: 0.0714rem solid var(--color-slate-200);
  border-radius: var(--radius-md, 0.7143rem);
  gap: 0.2143rem;
}

.view-mode-btn {
  width: 2.2857rem;
  height: 2.2857rem;
  border: none;
  border-radius: var(--radius-sm, 0.5rem);
  background: transparent;
  color: var(--color-slate-500);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.18s ease;
}

.view-mode-btn.is-active {
  background: var(--color-primary-50);
  color: var(--color-primary-600);
}

.breadcrumb-section {
  margin-bottom: 1.2857rem;
}

.mobile-folder-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5714rem;
  padding: 0.4286rem 0.6429rem;
  margin-bottom: 1rem;
  border-radius: var(--radius-md, 0.7143rem);
  background: var(--color-surface);
  border: 0.0714rem solid var(--color-slate-200);
  min-width: 0;
}

.mobile-folder-bar__name {
  font-size: 0.9286rem;
  font-weight: 700;
  color: var(--color-slate-900);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  min-width: 0;
}

@media (max-width: 47.9375rem) {
  .doc-search-box {
    max-width: none;
    min-width: 0;
    width: 100%;
  }

  .doc-toolbar__right {
    width: 100%;
    justify-content: space-between;
  }
}
</style>

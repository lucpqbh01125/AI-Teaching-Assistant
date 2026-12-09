<template>
  <main class="main-content">
    <div class="templates-page">
      <VPageBanner
        :title="t('templates.bannerTitle')"
        :subtitle="t('templates.bannerSubtitle')"
        :icon="APP_ICONS.TEMPLATES"
        tone="teal"
      >
        <template #actions>
          <VButton
            variant="white"
            size="md"
            :icon="APP_ICONS.ADD"
            :label="t('templates.createNew')"
            @click="openCreateDialog"
          />
        </template>
      </VPageBanner>

      <div class="templates-toolbar">
        <div class="templates-categories" role="tablist">
          <button
            v-for="cat in categoryTabs"
            :key="cat.value"
            type="button"
            role="tab"
            class="cat-pill"
            :class="{ 'is-active': selectedCategory === cat.value }"
            :aria-selected="selectedCategory === cat.value"
            @click="selectedCategory = cat.value"
          >
            {{ cat.label }}
          </button>
        </div>

        <div class="templates-search">
          <VInput
            v-model="searchQuery"
            size="sm"
            :icon="APP_ICONS.SEARCH"
            :placeholder="t('templates.searchPlaceholder')"
            clearable
          />
        </div>
      </div>

      <VLoadingState v-if="loading" :message="t('common.loading')" />

      <VNoData
        v-else-if="fetchError"
        variant="documents"
        :title="t('errors.unexpected')"
        :description="fetchError"
        :action-label="t('common.retry')"
        :action-icon="APP_ICONS.REFRESH"
        @action="fetchTemplates"
      />

      <VNoData
        v-else-if="filteredTemplates.length === 0"
        :variant="hasActiveFilters ? 'search' : 'documents'"
        :title="hasActiveFilters ? t('common.noResults') : t('templates.emptyTitle')"
        :description="hasActiveFilters ? '' : t('templates.emptyDesc')"
        :action-label="hasActiveFilters ? t('common.clear') : t('templates.createNew')"
        :action-icon="hasActiveFilters ? APP_ICONS.CLOSE : APP_ICONS.ADD"
        @action="hasActiveFilters ? resetFilters() : openCreateDialog()"
      />

      <div v-else class="templates-grid">
        <article v-for="tpl in filteredTemplates" :key="tpl.id" class="template-card">
          <div class="template-card__header">
            <span class="template-card__cat">{{ formatCategory(tpl.category) }}</span>
            <div class="template-card__actions">
              <button
                type="button"
                class="tpl-icon-btn"
                :title="t('templates.preview')"
                :aria-label="t('templates.preview')"
                @click="openPreviewDialog(tpl)"
              >
                <VIcon :icon="APP_ICONS.VISIBILITY" size="1rem" />
              </button>
              <button
                type="button"
                class="tpl-icon-btn"
                :title="t('common.edit')"
                :aria-label="t('common.edit')"
                @click="openEditDialog(tpl)"
              >
                <VIcon :icon="APP_ICONS.EDIT" size="1rem" />
              </button>
              <button
                type="button"
                class="tpl-icon-btn tpl-icon-btn--danger"
                :title="t('common.delete')"
                :aria-label="t('common.delete')"
                :disabled="deletingIds.has(String(tpl.id))"
                @click="confirmDelete(tpl)"
              >
                <VIcon :icon="APP_ICONS.DELETE" size="1rem" />
              </button>
            </div>
          </div>

          <h3 class="template-card__title">{{ tpl.name }}</h3>
          <p class="template-card__excerpt">{{ tpl.content }}</p>

          <div
            v-if="Array.isArray(tpl.variables) && tpl.variables.length"
            class="template-card__vars"
          >
            <span v-for="v in tpl.variables" :key="v" class="var-chip" v-text="formatVarChip(v)" />
          </div>

          <div class="template-card__footer">
            <VButton
              variant="secondary"
              size="xs"
              :icon="APP_ICONS.COPY"
              :label="t('common.copy')"
              @click="copyText(tpl.content)"
            />
            <VButton
              variant="tonal"
              size="xs"
              :icon="APP_ICONS.SPARKLES"
              :label="t('templates.preview')"
              @click="openPreviewDialog(tpl)"
            />
          </div>
        </article>
      </div>

      <TemplateEditorDialog
        v-model="editorOpen"
        :is-editing="Boolean(editingId)"
        :saving="saving"
        :is-dirty="isEditorDirty"
        :before-close="confirmCloseEditorIfDirty"
        :form="form"
        :category-options="categorySelectOptions"
        @update-field="handleFormFieldUpdate"
        @save="saveTemplate"
        @request-close="requestCloseEditor"
      />

      <TemplatePreviewDialog
        v-model="previewOpen"
        :target="previewTarget"
        :preview-values="previewValues"
        :rendered-preview="renderedPreview"
        @update-var="handlePreviewVarUpdate"
        @copy="copyText"
      />
    </div>
  </main>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { APP_ICONS } from '@/constants'
import { useTemplates } from '@/modules/Templates'
import VButton from '@/views/components/VButton/VButton.vue'
import VIcon from '@/views/components/VIcon/VIcon.vue'
import VInput from '@/views/components/VInput/VInput.vue'
import VLoadingState from '@/views/components/VLoadingState/VLoadingState.vue'
import VNoData from '@/views/components/VNoData/VNoData.vue'
import VPageBanner from '@/views/components/VPageBanner/VPageBanner.vue'
import TemplateEditorDialog from '@/views/sections/Templates/TemplateEditorDialog.vue'
import TemplatePreviewDialog from '@/views/sections/Templates/TemplatePreviewDialog.vue'

const { t } = useI18n()

const {
  loading,
  fetchError,
  saving,
  deletingIds,
  selectedCategory,
  searchQuery,
  editorOpen,
  editingId,
  form,
  isEditorDirty,
  previewOpen,
  previewTarget,
  previewValues,
  hasActiveFilters,
  categoryTabs,
  categorySelectOptions,
  filteredTemplates,
  renderedPreview,
  formatCategory,
  formatVarChip,
  resetFilters,
  fetchTemplates,
  openCreateDialog,
  openEditDialog,
  openPreviewDialog,
  confirmCloseEditorIfDirty,
  requestCloseEditor,
  saveTemplate,
  confirmDelete,
  copyText,
} = useTemplates()

function handleFormFieldUpdate({ field, value }) {
  form[field] = value
}

function handlePreviewVarUpdate({ key, value }) {
  previewValues[key] = value
}
</script>

<style scoped>
.templates-page {
  display: flex;
  flex-direction: column;
  gap: var(--section-gap, 1.25rem);
}

.templates-toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
}

.templates-categories {
  display: flex;
  flex-wrap: wrap;
  gap: 0.375rem;
}

.cat-pill {
  border: 1px solid var(--color-border);
  background: var(--color-surface);
  color: var(--color-text-secondary);
  padding: 0.375rem 0.75rem;
  border-radius: var(--radius-pill);
  font-size: 0.8125rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.16s ease;
}

.cat-pill:hover {
  border-color: var(--color-border-strong);
  color: var(--color-heading);
}

.cat-pill:focus-visible {
  outline: 2px solid var(--color-primary-500);
  outline-offset: 2px;
}

.cat-pill.is-active {
  background: var(--color-primary-600);
  border-color: var(--color-primary-600);
  color: var(--color-white);
}

.templates-search {
  width: min(18rem, 100%);
}

.templates-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 20rem), 1fr));
  gap: var(--grid-gap, 1rem);
}

.template-card {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  padding: var(--card-pad, 1.25rem);
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  box-shadow: var(--shadow-xs);
  transition:
    border-color 0.18s ease,
    box-shadow 0.18s ease,
    transform 0.16s ease;
}

.template-card:hover {
  border-color: var(--color-primary-300);
  box-shadow: var(--shadow-sm);
  transform: translateY(-2px);
}

.template-card__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
}

.template-card__cat {
  display: inline-flex;
  align-items: center;
  padding: 0.2rem 0.6rem;
  border-radius: var(--radius-pill);
  background: var(--color-accent-50);
  color: var(--color-accent-600);
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: capitalize;
}

.template-card__actions {
  display: flex;
  gap: 0.25rem;
}

.tpl-icon-btn {
  width: 1.875rem;
  height: 1.875rem;
  border-radius: var(--radius-sm);
  border: 1px solid transparent;
  background: transparent;
  color: var(--color-text-secondary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}

.tpl-icon-btn:hover:not(:disabled) {
  background: var(--color-surface-subtle);
  color: var(--color-primary-600);
}

.tpl-icon-btn--danger:hover:not(:disabled) {
  background: var(--color-danger-50);
  color: var(--color-danger-600);
}

.tpl-icon-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.tpl-icon-btn:focus-visible {
  outline: 2px solid var(--color-primary-500);
  outline-offset: 2px;
}

.template-card__title {
  margin: 0;
  font-size: 1rem;
  font-weight: 700;
  color: var(--color-heading);
  overflow-wrap: anywhere;
}

.template-card__excerpt {
  margin: 0;
  font-size: 0.875rem;
  color: var(--color-text-secondary);
  line-height: 1.5;
  overflow-wrap: anywhere;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
  flex: 1;
}

.template-card__vars {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
}

.var-chip {
  padding: 0.15rem 0.45rem;
  border-radius: var(--radius-sm);
  background: var(--color-primary-50);
  color: var(--color-primary-700);
  font-family: monospace;
  font-size: 0.75rem;
  font-weight: 600;
}

.template-card__footer {
  display: flex;
  justify-content: flex-end;
  gap: 0.5rem;
  padding-top: 0.625rem;
  border-top: 1px solid var(--color-border-subtle);
}
</style>

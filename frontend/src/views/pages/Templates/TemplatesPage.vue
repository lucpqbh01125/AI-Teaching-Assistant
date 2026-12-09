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
        v-else-if="filteredTemplates.length === 0"
        variant="documents"
        :title="t('templates.emptyTitle')"
        :description="t('templates.emptyDesc')"
        :action-label="t('templates.createNew')"
        :action-icon="APP_ICONS.ADD"
        @action="openCreateDialog"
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
                @click="confirmDelete(tpl)"
              >
                <VIcon :icon="APP_ICONS.DELETE" size="1rem" />
              </button>
            </div>
          </div>

          <h3 class="template-card__title">{{ tpl.name }}</h3>
          <p class="template-card__excerpt">{{ tpl.content }}</p>

          <div v-if="tpl.variables?.length" class="template-card__vars">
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

      <!-- Create / Edit Template Dialog -->
      <VDialog
        v-model="editorOpen"
        :title="editingId ? t('templates.editTitle') : t('templates.createTitle')"
        max-width="560"
      >
        <div class="tpl-form">
          <VInput
            v-model="form.name"
            :label="t('templates.nameLabel')"
            :placeholder="t('templates.namePlaceholder')"
            required
          />
          <VSelect
            v-model="form.category"
            :label="t('templates.categoryLabel')"
            :options="categorySelectOptions"
            required
          />
          <VTextarea
            v-model="form.content"
            :label="t('templates.contentLabel')"
            :placeholder="t('templates.contentPlaceholder')"
            :rows="6"
            :hint="t('templates.variableHint')"
            required
          />
        </div>
        <template #actions>
          <VButton variant="secondary" :label="t('common.cancel')" @click="editorOpen = false" />
          <VButton
            variant="primary"
            :loading="saving"
            :label="t('common.save')"
            @click="saveTemplate"
          />
        </template>
      </VDialog>

      <!-- Live Variable Preview Dialog -->
      <VDialog v-model="previewOpen" :title="previewTarget?.name || t('templates.preview')" max-width="580">
        <div v-if="previewTarget" class="tpl-preview">
          <div v-if="previewTarget.variables?.length" class="tpl-preview__inputs">
            <VInput
              v-for="varName in previewTarget.variables"
              :key="varName"
              v-model="previewValues[varName]"
              size="sm"
              :label="formatVarChip(varName)"
              :placeholder="varName"
            />
          </div>
          <div class="tpl-preview__box">
            <div class="tpl-preview__label">{{ t('templates.renderedOutput') }}</div>
            <pre class="tpl-preview__text">{{ renderedPreview }}</pre>
          </div>
        </div>
        <template #actions>
          <VButton variant="secondary" :label="t('common.close')" @click="previewOpen = false" />
          <VButton
            variant="primary"
            :icon="APP_ICONS.COPY"
            :label="t('common.copy')"
            @click="copyText(renderedPreview)"
          />
        </template>
      </VDialog>
    </div>
  </main>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { TemplateApi } from '@/api'
import { APP_ICONS } from '@/constants'
import ConfirmService from '@/services/confirm.service'
import ToastService from '@/services/toast.service'
import { extractApiErrorMessage } from '@/utils/error'
import VButton from '@/views/components/VButton/VButton.vue'
import VDialog from '@/views/components/VDialog/VDialog.vue'
import VIcon from '@/views/components/VIcon/VIcon.vue'
import VInput from '@/views/components/VInput/VInput.vue'
import VLoadingState from '@/views/components/VLoadingState/VLoadingState.vue'
import VNoData from '@/views/components/VNoData/VNoData.vue'
import VPageBanner from '@/views/components/VPageBanner/VPageBanner.vue'
import VSelect from '@/views/components/VSelect/VSelect.vue'
import VTextarea from '@/views/components/VTextarea/VTextarea.vue'

const { t } = useI18n()

const CATEGORIES = ['greeting', 'deadline', 'homework', 'assignment', 'reminder', 'feedback', 'general']

const templates = ref([])
const loading = ref(false)
const saving = ref(false)
const selectedCategory = ref('all')
const searchQuery = ref('')

const editorOpen = ref(false)
const editingId = ref(null)
const form = reactive({
  name: '',
  category: 'general',
  content: '',
})

const previewOpen = ref(false)
const previewTarget = ref(null)
const previewValues = reactive({})

const categoryTabs = computed(() => [
  { value: 'all', label: t('common.all') },
  ...CATEGORIES.map((c) => ({ value: c, label: formatCategory(c) })),
])

const categorySelectOptions = computed(() =>
  CATEGORIES.map((c) => ({ value: c, label: formatCategory(c) }))
)

const filteredTemplates = computed(() => {
  const q = searchQuery.value.trim().toLowerCase()
  return templates.value.filter((tpl) => {
    const matchCat = selectedCategory.value === 'all' || tpl.category === selectedCategory.value
    const matchSearch =
      !q ||
      tpl.name?.toLowerCase().includes(q) ||
      tpl.content?.toLowerCase().includes(q)
    return matchCat && matchSearch
  })
})

const renderedPreview = computed(() => {
  if (!previewTarget.value) return ''
  let text = previewTarget.value.content || ''
  for (const key of previewTarget.value.variables || []) {
    const val = previewValues[key]
    if (val !== undefined && val !== '') {
      text = text.split(`{{${key}}}`).join(String(val))
    }
  }
  return text
})

function formatCategory(cat) {
  return t(`templates.categories.${cat}`, cat)
}

function formatVarChip(name) {
  return `{{${name}}}`
}

async function fetchTemplates() {
  loading.value = true
  try {
    const data = await TemplateApi.getList({}, { silentError: true })
    templates.value = Array.isArray(data) ? data : []
  } catch (error) {
    ToastService.error(extractApiErrorMessage(error, t('errors.unexpected')))
  } finally {
    loading.value = false
  }
}

function openCreateDialog() {
  editingId.value = null
  form.name = ''
  form.category = 'general'
  form.content = ''
  editorOpen.value = true
}

function openEditDialog(tpl) {
  editingId.value = tpl.id
  form.name = tpl.name
  form.category = tpl.category
  form.content = tpl.content
  editorOpen.value = true
}

function openPreviewDialog(tpl) {
  previewTarget.value = tpl
  Object.keys(previewValues).forEach((k) => delete previewValues[k])
  for (const v of tpl.variables || []) {
    previewValues[v] = ''
  }
  previewOpen.value = true
}

async function saveTemplate() {
  if (!form.name.trim() || !form.content.trim()) {
    ToastService.error(t('templates.validationRequired'))
    return
  }
  saving.value = true
  try {
    const payload = {
      name: form.name.trim(),
      category: form.category,
      content: form.content.trim(),
    }
    if (editingId.value) {
      await TemplateApi.update(editingId.value, payload, { silentError: true })
    } else {
      await TemplateApi.create(payload, { silentError: true })
    }
    editorOpen.value = false
    ToastService.success(t('templates.saveSuccess'))
    await fetchTemplates()
  } catch (error) {
    ToastService.error(extractApiErrorMessage(error, t('errors.unexpected')))
  } finally {
    saving.value = false
  }
}

async function confirmDelete(tpl) {
  const ok = await ConfirmService.danger({
    title: t('templates.deleteTitle'),
    message: t('templates.deleteConfirm', { name: tpl.name }),
    confirmText: t('common.delete'),
    cancelText: t('common.cancel'),
  })
  if (!ok) return
  try {
    await TemplateApi.delete(tpl.id, { silentError: true })
    templates.value = templates.value.filter((item) => item.id !== tpl.id)
    ToastService.success(t('templates.deleteSuccess'))
  } catch (error) {
    ToastService.error(extractApiErrorMessage(error, t('errors.unexpected')))
  }
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text)
    ToastService.success(t('common.copied'))
  } catch {
    ToastService.error(t('errors.unexpected'))
  }
}

onMounted(fetchTemplates)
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

.tpl-icon-btn:hover {
  background: var(--color-surface-subtle);
  color: var(--color-primary-600);
}

.tpl-icon-btn--danger:hover {
  background: var(--color-danger-50);
  color: var(--color-danger-600);
}

.template-card__title {
  margin: 0;
  font-size: 1rem;
  font-weight: 700;
  color: var(--color-heading);
}

.template-card__excerpt {
  margin: 0;
  font-size: 0.875rem;
  color: var(--color-text-secondary);
  line-height: 1.5;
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

.tpl-form,
.tpl-preview {
  display: flex;
  flex-direction: column;
  gap: 0.875rem;
}

.tpl-preview__inputs {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(12rem, 1fr));
  gap: 0.625rem;
}

.tpl-preview__box {
  background: var(--color-surface-subtle);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: 0.875rem;
}

.tpl-preview__label {
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: uppercase;
  color: var(--color-text-muted);
  margin-bottom: 0.5rem;
}

.tpl-preview__text {
  margin: 0;
  white-space: pre-wrap;
  font-family: var(--font-sans);
  font-size: 0.9rem;
  color: var(--color-heading);
  line-height: 1.6;
}
</style>

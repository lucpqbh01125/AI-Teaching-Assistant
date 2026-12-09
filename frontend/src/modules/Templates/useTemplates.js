import { computed, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { TemplateApi } from '@/api'
import { useAbortController, useDirtyGuard } from '@/composables'
import ConfirmService from '@/services/confirm.service'
import ToastService from '@/services/toast.service'
import { extractApiErrorMessage, isCanceledError } from '@/utils/error'
import { createInvalidResponseError } from '@/utils/list'

export const TEMPLATE_CATEGORIES = Object.freeze([
  'greeting',
  'deadline',
  'homework',
  'assignment',
  'reminder',
  'feedback',
  'general',
])

export function formatTemplateVarChip(name) {
  return `{{${name}}}`
}

export function renderTemplateContent(template, values = {}) {
  if (!template) return ''
  let text = String(template.content || '')
  const vars = Array.isArray(template.variables) ? template.variables : []
  for (const key of vars) {
    const val = values[key]
    if (val !== undefined && val !== '') {
      text = text.split(`{{${key}}}`).join(String(val))
    }
  }
  return text
}

export function useTemplates() {
  const { t, te } = useI18n()
  const { newSignal } = useAbortController()

  const templates = ref([])
  const loading = ref(false)
  const fetchError = ref('')
  const saving = ref(false)
  const deletingIds = ref(new Set())
  const selectedCategory = ref('all')
  const searchQuery = ref('')

  const editorOpen = ref(false)
  const editingId = ref(null)
  const form = reactive({
    name: '',
    category: 'general',
    content: '',
  })

  const {
    isDirty: isEditorDirty,
    captureSnapshot,
    confirmDiscardIfDirty: confirmCloseEditorIfDirty,
  } = useDirtyGuard(() => ({ ...form }), editorOpen, saving)

  const previewOpen = ref(false)
  const previewTarget = ref(null)
  const previewValues = reactive({})

  let isUnmounted = false

  const hasActiveFilters = computed(
    () => selectedCategory.value !== 'all' || Boolean(String(searchQuery.value ?? '').trim()),
  )

  function formatCategory(cat) {
    const key = `templates.categories.${cat}`
    return te(key) ? t(key) : cat
  }

  const categoryTabs = computed(() => [
    { value: 'all', label: t('common.all') },
    ...TEMPLATE_CATEGORIES.map((c) => ({ value: c, label: formatCategory(c) })),
  ])

  const categorySelectOptions = computed(() =>
    TEMPLATE_CATEGORIES.map((c) => ({ value: c, label: formatCategory(c) })),
  )

  const filteredTemplates = computed(() => {
    const q = String(searchQuery.value ?? '')
      .trim()
      .toLowerCase()
    return templates.value.filter((tpl) => {
      const matchCat = selectedCategory.value === 'all' || tpl.category === selectedCategory.value
      const matchSearch =
        !q ||
        String(tpl.name ?? '')
          .toLowerCase()
          .includes(q) ||
        String(tpl.content ?? '')
          .toLowerCase()
          .includes(q)
      return matchCat && matchSearch
    })
  })

  const renderedPreview = computed(() => renderTemplateContent(previewTarget.value, previewValues))

  function resetFilters() {
    selectedCategory.value = 'all'
    searchQuery.value = ''
  }

  async function fetchTemplates() {
    const signal = newSignal()
    loading.value = true
    fetchError.value = ''
    try {
      const data = await TemplateApi.getList({}, { signal, silentError: true })
      if (signal.aborted) return
      if (!Array.isArray(data)) {
        throw createInvalidResponseError('Expected templates array')
      }
      templates.value = data
    } catch (error) {
      if (isCanceledError(error) || isUnmounted) return
      fetchError.value = extractApiErrorMessage(error, t('errors.unexpected'))
    } finally {
      if (!signal.aborted && !isUnmounted) {
        loading.value = false
      }
    }
  }

  function openCreateDialog() {
    editingId.value = null
    form.name = ''
    form.category = 'general'
    form.content = ''
    captureSnapshot()
    editorOpen.value = true
  }

  function openEditDialog(tpl) {
    editingId.value = tpl.id
    form.name = tpl.name
    form.category = tpl.category
    form.content = tpl.content
    captureSnapshot()
    editorOpen.value = true
  }

  function openPreviewDialog(tpl) {
    previewTarget.value = tpl
    Object.keys(previewValues).forEach((k) => delete previewValues[k])
    const vars = Array.isArray(tpl.variables) ? tpl.variables : []
    for (const v of vars) {
      previewValues[v] = ''
    }
    previewOpen.value = true
  }

  async function requestCloseEditor() {
    if (!(await confirmCloseEditorIfDirty())) return
    editorOpen.value = false
  }

  async function saveTemplate() {
    if (saving.value) return
    const cleanName = String(form.name ?? '').trim()
    const cleanContent = String(form.content ?? '').trim()
    if (!cleanName || !cleanContent) {
      ToastService.error(t('templates.validationRequired'))
      return
    }
    saving.value = true
    try {
      const payload = {
        name: cleanName,
        category: form.category,
        content: cleanContent,
      }
      if (editingId.value) {
        await TemplateApi.update(editingId.value, payload, { silentError: true })
      } else {
        await TemplateApi.create(payload, { silentError: true })
      }
      if (isUnmounted) return
      editorOpen.value = false
      ToastService.success(t('templates.saveSuccess'))
      await fetchTemplates()
    } catch (error) {
      if (!isCanceledError(error) && !isUnmounted) {
        ToastService.error(extractApiErrorMessage(error, t('errors.unexpected')))
      }
    } finally {
      if (!isUnmounted) {
        saving.value = false
      }
    }
  }

  async function confirmDelete(tpl) {
    const idKey = tpl?.id !== undefined && tpl?.id !== null ? String(tpl.id) : ''
    if (!idKey || deletingIds.value.has(idKey)) return
    const ok = await ConfirmService.danger({
      title: t('templates.deleteTitle'),
      message: t('templates.deleteConfirm', { name: tpl.name }),
      confirmText: t('common.delete'),
      cancelText: t('common.cancel'),
    })
    if (!ok || isUnmounted) return

    const nextDeleting = new Set(deletingIds.value)
    nextDeleting.add(idKey)
    deletingIds.value = nextDeleting
    try {
      await TemplateApi.delete(tpl.id, { silentError: true })
      if (isUnmounted) return
      templates.value = templates.value.filter((item) => String(item.id) !== idKey)
      if (previewTarget.value && String(previewTarget.value.id) === idKey) {
        previewOpen.value = false
        previewTarget.value = null
      }
      ToastService.success(t('templates.deleteSuccess'))
    } catch (error) {
      if (!isCanceledError(error) && !isUnmounted) {
        ToastService.error(extractApiErrorMessage(error, t('errors.unexpected')))
      }
    } finally {
      if (!isUnmounted) {
        const cleaned = new Set(deletingIds.value)
        cleaned.delete(idKey)
        deletingIds.value = cleaned
      }
    }
  }

  async function copyText(text) {
    try {
      if (navigator?.clipboard?.writeText) {
        await navigator.clipboard.writeText(text)
      } else {
        const textarea = document.createElement('textarea')
        textarea.value = text
        textarea.style.position = 'fixed'
        textarea.style.opacity = '0'
        document.body.appendChild(textarea)
        textarea.select()
        const copied = document.execCommand('copy')
        document.body.removeChild(textarea)
        if (!copied) throw new Error('Clipboard copy failed')
      }
      ToastService.success(t('common.copied'))
    } catch {
      ToastService.error(t('errors.unexpected'))
    }
  }

  onMounted(fetchTemplates)
  onBeforeUnmount(() => {
    isUnmounted = true
  })

  return {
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
    formatVarChip: formatTemplateVarChip,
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
  }
}

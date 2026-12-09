<template>
  <VDialog
    :model-value="modelValue"
    :title="t('documents.newFolder')"
    :icon="APP_ICONS.FOLDER"
    :persistent="processing || isDirty"
    :closable="!processing"
    :before-close="confirmCloseIfDirty"
    max-width="32rem"
    @update:model-value="$emit('update:modelValue', $event)"
  >
    <form id="create-folder-form" class="folder-dialog-body" @submit.prevent="$emit('submit')">
      <VInput
        :model-value="folderName"
        :label="t('documents.folderName')"
        :placeholder="t('documents.folderName')"
        :maxlength="255"
        :icon="APP_ICONS.FOLDER"
        required
        @update:model-value="$emit('update:folderName', $event)"
      />
      <VTextarea
        :model-value="folderDescription"
        :label="t('documents.description')"
        :placeholder="t('documents.description')"
        :maxlength="512"
        :rows="3"
        @update:model-value="$emit('update:folderDescription', $event)"
      />
      <input
        ref="folderFileInputRef"
        type="file"
        class="folder-file-input"
        :disabled="processing"
        :aria-label="t('documents.newFile')"
        :accept="ACCEPTED_DOCUMENT_EXTENSIONS"
        @change="$emit('file-change', $event)"
      />
    </form>

    <template #footer>
      <VButton
        variant="secondary"
        size="sm"
        :disabled="processing"
        :label="t('common.cancel')"
        @click="requestClose"
      />
      <VButton
        type="submit"
        form="create-folder-form"
        variant="primary"
        size="sm"
        :loading="processing"
        :disabled="processing"
        :label="t('common.create')"
      />
    </template>
  </VDialog>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { ACCEPTED_DOCUMENT_EXTENSIONS, APP_ICONS } from '@/constants'
import ConfirmService from '@/services/confirm.service'
import VButton from '@/views/components/VButton/VButton.vue'
import VDialog from '@/views/components/VDialog/VDialog.vue'
import VInput from '@/views/components/VInput/VInput.vue'
import VTextarea from '@/views/components/VTextarea/VTextarea.vue'

const props = defineProps({
  modelValue: { type: Boolean, default: false },
  folderName: { type: String, default: '' },
  folderDescription: { type: String, default: '' },
  processing: { type: Boolean, default: false },
})

const emit = defineEmits([
  'update:modelValue',
  'update:folderName',
  'update:folderDescription',
  'file-change',
  'submit',
])

const { t } = useI18n()
const folderFileInputRef = ref(null)

const isDirty = computed(() =>
  Boolean(String(props.folderName ?? '').trim() || String(props.folderDescription ?? '').trim()),
)

async function confirmCloseIfDirty() {
  if (props.processing) return false
  if (!isDirty.value) return true
  return ConfirmService.warning({
    title: t('common.unsavedTitle'),
    message: t('common.unsavedMessage'),
    confirmText: t('common.discardChanges'),
    cancelText: t('common.cancel'),
  })
}

async function requestClose() {
  if (!(await confirmCloseIfDirty())) return
  emit('update:modelValue', false)
}

watch(
  () => props.modelValue,
  (isOpen) => {
    if (!isOpen && folderFileInputRef.value) {
      folderFileInputRef.value.value = ''
    }
  },
)
</script>

<style scoped>
.folder-dialog-body {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.folder-file-input {
  width: 100%;
  padding: 0.6429rem 0.8571rem;
  border: 0.0714rem dashed var(--color-slate-300);
  border-radius: var(--radius-sm, 0.5714rem);
  background: var(--color-slate-50);
  font-size: 0.8571rem;
  color: var(--color-slate-600);
  cursor: pointer;
  transition:
    border-color 0.16s ease,
    background-color 0.16s ease;
}

.folder-file-input:hover {
  border-color: var(--color-primary-400);
  background: var(--color-surface);
}
</style>

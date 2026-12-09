<template>
  <VDialog
    :model-value="modelValue"
    :title="t('documents.newFolder')"
    :icon="APP_ICONS.FOLDER"
    max-width="32rem"
    @update:model-value="$emit('update:modelValue', $event)"
  >
    <div class="folder-dialog-body">
      <VInput
        :model-value="folderName"
        :label="t('documents.folderName')"
        :placeholder="t('documents.folderName')"
        :icon="APP_ICONS.FOLDER"
        required
        @update:model-value="$emit('update:folderName', $event)"
      />
      <VTextarea
        :model-value="folderDescription"
        :label="t('documents.description')"
        :placeholder="t('documents.description')"
        :rows="3"
        @update:model-value="$emit('update:folderDescription', $event)"
      />
      <input
        type="file"
        class="folder-file-input"
        :accept="ACCEPTED_DOCUMENT_EXTENSIONS"
        @change="$emit('file-change', $event)"
      />
    </div>

    <template #footer>
      <VButton
        variant="secondary"
        size="sm"
        :label="t('common.cancel')"
        @click="$emit('update:modelValue', false)"
      />
      <VButton
        variant="primary"
        size="sm"
        :loading="processing"
        :label="t('common.create')"
        @click="$emit('submit')"
      />
    </template>
  </VDialog>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { ACCEPTED_DOCUMENT_EXTENSIONS, APP_ICONS } from '@/constants'
import VButton from '@/views/components/VButton/VButton.vue'
import VDialog from '@/views/components/VDialog/VDialog.vue'
import VInput from '@/views/components/VInput/VInput.vue'
import VTextarea from '@/views/components/VTextarea/VTextarea.vue'

defineProps({
  modelValue: { type: Boolean, default: false },
  folderName: { type: String, default: '' },
  folderDescription: { type: String, default: '' },
  processing: { type: Boolean, default: false },
})

defineEmits([
  'update:modelValue',
  'update:folderName',
  'update:folderDescription',
  'file-change',
  'submit',
])

const { t } = useI18n()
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
  transition: border-color 0.16s ease, background-color 0.16s ease;
}

.folder-file-input:hover {
  border-color: var(--color-primary-400);
  background: var(--color-surface);
}
</style>

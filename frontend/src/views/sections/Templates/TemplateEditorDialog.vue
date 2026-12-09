<template>
  <VDialog
    :model-value="modelValue"
    :title="isEditing ? t('templates.editTitle') : t('templates.createTitle')"
    :persistent="saving || isDirty"
    :closable="!saving"
    :before-close="beforeClose"
    max-width="560"
    @update:model-value="$emit('update:modelValue', $event)"
  >
    <form id="template-editor-form" class="tpl-form" @submit.prevent="$emit('save')">
      <VInput
        :model-value="form.name"
        :label="t('templates.nameLabel')"
        :placeholder="t('templates.namePlaceholder')"
        :maxlength="128"
        required
        @update:model-value="updateField('name', $event)"
      />
      <VSelect
        :model-value="form.category"
        :label="t('templates.categoryLabel')"
        :options="categoryOptions"
        required
        @update:model-value="updateField('category', $event)"
      />
      <VTextarea
        :model-value="form.content"
        :label="t('templates.contentLabel')"
        :placeholder="t('templates.contentPlaceholder')"
        :rows="6"
        :hint="t('templates.variableHint')"
        required
        @update:model-value="updateField('content', $event)"
      />
    </form>
    <template #footer>
      <VButton
        variant="secondary"
        :disabled="saving"
        :label="t('common.cancel')"
        @click="$emit('request-close')"
      />
      <VButton
        type="submit"
        form="template-editor-form"
        variant="primary"
        :loading="saving"
        :disabled="saving"
        :label="t('common.save')"
      />
    </template>
  </VDialog>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import VButton from '@/views/components/VButton/VButton.vue'
import VDialog from '@/views/components/VDialog/VDialog.vue'
import VInput from '@/views/components/VInput/VInput.vue'
import VSelect from '@/views/components/VSelect/VSelect.vue'
import VTextarea from '@/views/components/VTextarea/VTextarea.vue'

const { t } = useI18n()

defineProps({
  modelValue: { type: Boolean, default: false },
  isEditing: { type: Boolean, default: false },
  saving: { type: Boolean, default: false },
  isDirty: { type: Boolean, default: false },
  beforeClose: { type: Function, default: null },
  form: { type: Object, required: true },
  categoryOptions: { type: Array, default: () => [] },
})

const emit = defineEmits(['update:modelValue', 'update-field', 'save', 'request-close'])

function updateField(field, value) {
  emit('update-field', { field, value })
}
</script>

<style scoped>
.tpl-form {
  display: flex;
  flex-direction: column;
  gap: 0.875rem;
}
</style>

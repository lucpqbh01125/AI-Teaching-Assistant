<template>
  <VDialog
    :model-value="modelValue"
    :title="target?.name || t('templates.preview')"
    max-width="580"
    @update:model-value="$emit('update:modelValue', $event)"
  >
    <div v-if="target" class="tpl-preview">
      <div
        v-if="Array.isArray(target.variables) && target.variables.length"
        class="tpl-preview__inputs"
      >
        <VInput
          v-for="varName in target.variables"
          :key="varName"
          :model-value="previewValues[varName] ?? ''"
          size="sm"
          :label="formatTemplateVarChip(varName)"
          :placeholder="varName"
          @update:model-value="$emit('update-var', { key: varName, value: $event })"
        />
      </div>
      <div class="tpl-preview__box">
        <div class="tpl-preview__label">{{ t('templates.renderedOutput') }}</div>
        <pre class="tpl-preview__text">{{ renderedPreview }}</pre>
      </div>
    </div>
    <template #footer>
      <VButton
        variant="secondary"
        :label="t('common.close')"
        @click="$emit('update:modelValue', false)"
      />
      <VButton
        variant="primary"
        :icon="APP_ICONS.COPY"
        :label="t('common.copy')"
        @click="$emit('copy', renderedPreview)"
      />
    </template>
  </VDialog>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { APP_ICONS } from '@/constants'
import { formatTemplateVarChip } from '@/modules/Templates'
import VButton from '@/views/components/VButton/VButton.vue'
import VDialog from '@/views/components/VDialog/VDialog.vue'
import VInput from '@/views/components/VInput/VInput.vue'

const { t } = useI18n()

defineProps({
  modelValue: { type: Boolean, default: false },
  target: { type: Object, default: null },
  previewValues: { type: Object, default: () => ({}) },
  renderedPreview: { type: String, default: '' },
})

defineEmits(['update:modelValue', 'update-var', 'copy'])
</script>

<style scoped>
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
  overflow-wrap: anywhere;
  font-family: var(--font-sans);
  font-size: 0.9rem;
  color: var(--color-heading);
  line-height: 1.6;
}
</style>

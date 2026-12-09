<template>
  <div
    class="ui-field"
    :class="{
      'ui-field--error': Boolean(error),
      'ui-field--disabled': disabled,
    }"
  >
    <label v-if="label" :for="textareaId" class="ui-field__label">
      <span>{{ label }}</span>
      <span v-if="required" class="ui-field__required" aria-hidden="true">*</span>
    </label>

    <textarea
      :id="textareaId"
      ref="textareaRef"
      :value="modelValue"
      :placeholder="placeholder"
      :rows="rows"
      :maxlength="maxlength || undefined"
      :disabled="disabled"
      :readonly="readonly"
      :required="required"
      class="ui-textarea"
      @input="onInput"
      @focus="$emit('focus', $event)"
      @blur="$emit('blur', $event)"
      @keydown="$emit('keydown', $event)"
    />

    <div v-if="error || hint || (showCount && maxlength)" class="ui-field__footer">
      <p v-if="error" class="ui-field__error">{{ error }}</p>
      <p v-else-if="hint" class="ui-field__hint">{{ hint }}</p>
      <span v-if="showCount && maxlength" class="ui-field__count">
        {{ String(modelValue || '').length }} / {{ maxlength }}
      </span>
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, ref, watch } from 'vue'

let textareaCounter = 0

const props = defineProps({
  modelValue: {
    type: String,
    default: '',
  },
  label: {
    type: String,
    default: '',
  },
  placeholder: {
    type: String,
    default: '',
  },
  rows: {
    type: Number,
    default: 3,
  },
  maxlength: {
    type: [String, Number],
    default: null,
  },
  disabled: {
    type: Boolean,
    default: false,
  },
  readonly: {
    type: Boolean,
    default: false,
  },
  required: {
    type: Boolean,
    default: false,
  },
  autoResize: {
    type: Boolean,
    default: false,
  },
  showCount: {
    type: Boolean,
    default: false,
  },
  error: {
    type: String,
    default: '',
  },
  hint: {
    type: String,
    default: '',
  },
  id: {
    type: String,
    default: '',
  },
})

const emit = defineEmits(['update:modelValue', 'focus', 'blur', 'keydown'])

const generatedId = `v-textarea-${++textareaCounter}`
const textareaId = computed(() => props.id || generatedId)
const textareaRef = ref(null)

const adjustHeight = () => {
  if (!props.autoResize || !textareaRef.value) return
  textareaRef.value.style.height = 'auto'
  textareaRef.value.style.height = `${textareaRef.value.scrollHeight / 14}rem`
}

const onInput = (event) => {
  emit('update:modelValue', event.target.value)
  if (props.autoResize) {
    nextTick(adjustHeight)
  }
}

watch(
  () => props.modelValue,
  () => {
    if (props.autoResize) {
      nextTick(adjustHeight)
    }
  }
)

defineExpose({
  focus: () => textareaRef.value?.focus(),
  resetHeight: () => {
    if (textareaRef.value) {
      textareaRef.value.style.height = 'auto'
    }
  },
})
</script>

<style scoped>
.ui-field {
  display: flex;
  flex-direction: column;
  gap: 0.3571rem;
  width: 100%;
  min-width: 0;
}

.ui-field__label {
  font-size: 0.8571rem;
  font-weight: 600;
  color: var(--color-slate-700);
  display: inline-flex;
  align-items: center;
  gap: 0.2143rem;
}

.ui-field__required {
  color: var(--color-danger);
}

.ui-textarea {
  width: 100%;
  min-height: 5.7143rem;
  padding: 0.75rem 1rem;
  border: 0.1429rem solid var(--color-slate-200);
  border-radius: var(--radius-md, 0.8571rem);
  background: var(--color-surface);
  color: var(--color-slate-900);
  caret-color: var(--color-primary-500);
  font-family: inherit;
  font-size: 0.9643rem;
  font-weight: 500;
  line-height: 1.5;
  resize: vertical;
  outline: none;
  transition:
    border-color 0.16s ease,
    box-shadow 0.16s ease,
    background-color 0.16s ease;
}

.ui-textarea::placeholder {
  color: var(--color-slate-400);
  font-weight: 400;
}

.ui-textarea:hover:not(:disabled):not(:focus) {
  border-color: var(--color-primary-500);
}

.ui-textarea:focus {
  border-color: var(--color-primary-500);
  box-shadow: 0 0 0 0.2143rem var(--color-primary-alpha-15);
}

.ui-field--error .ui-textarea {
  border-color: var(--color-danger-500);
  background: var(--color-danger-50);
  caret-color: var(--color-danger-500);
}

.ui-field--error .ui-textarea:focus {
  box-shadow: 0 0 0 0.2143rem var(--color-danger-alpha-15);
}

.ui-field--disabled .ui-textarea {
  background: var(--color-slate-100);
  border-color: var(--color-slate-200);
  color: var(--color-slate-400);
  cursor: not-allowed;
  box-shadow: none;
}

.ui-field__footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5714rem;
}

.ui-field__error {
  margin: 0;
  font-size: 0.8214rem;
  color: var(--color-danger);
}

.ui-field__hint {
  margin: 0;
  font-size: 0.8214rem;
  color: var(--color-slate-500);
}

.ui-field__count {
  margin-left: auto;
  font-size: 0.7857rem;
  color: var(--color-slate-400);
}
</style>

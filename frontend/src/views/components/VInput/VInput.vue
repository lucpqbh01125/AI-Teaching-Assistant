<template>
  <div
    class="ui-field"
    :class="[
      `ui-field--${size}`,
      {
        'ui-field--error': isInvalid,
        'ui-field--warning': !isInvalid && warning,
        'ui-field--success': !isInvalid && !warning && success,
        'ui-field--disabled': disabled,
      },
    ]"
  >
    <label v-if="label" :for="inputId" class="ui-field__label">
      <span>{{ label }}</span>
      <span v-if="required" class="ui-field__required" aria-hidden="true">*</span>
    </label>

    <div class="ui-input">
      <VIcon
        v-if="icon && iconPosition === 'left'"
        :icon="icon"
        :size="resolvedIconSize"
        :color="iconColor || undefined"
        class="ui-input__icon ui-input__icon--left"
      />

      <input
        :id="inputId"
        ref="inputRef"
        :type="computedType"
        :value="modelValue"
        :placeholder="placeholder"
        :disabled="disabled"
        :readonly="readonly"
        :required="required"
        :autocomplete="autocomplete"
        :maxlength="maxlength || undefined"
        :min="min"
        :max="max"
        :step="step"
        :aria-invalid="isInvalid || undefined"
        class="ui-input__control"
        :class="{
          'has-left-icon': Boolean(icon && iconPosition === 'left'),
          'has-right-action': rightActionCount === 1,
          'has-two-right-actions': rightActionCount >= 2,
        }"
        @input="onInput"
        @change="$emit('change', $event)"
        @focus="$emit('focus', $event)"
        @blur="$emit('blur', $event)"
        @keydown.enter="$emit('enter', $event)"
      />

      <div v-if="rightActionCount > 0" class="ui-input__actions">
        <button
          v-if="showClearBtn"
          type="button"
          class="ui-input__action-btn"
          :aria-label="resolvedClearLabel"
          :title="resolvedClearLabel"
          @click="onClear"
        >
          <VIcon :icon="APP_ICONS.CLOSE" size="0.95rem" />
        </button>

        <button
          v-if="showPasswordBtn"
          type="button"
          class="ui-input__action-btn"
          :aria-label="showPassword ? resolvedHidePasswordLabel : resolvedShowPasswordLabel"
          :title="showPassword ? resolvedHidePasswordLabel : resolvedShowPasswordLabel"
          @click="showPassword = !showPassword"
        >
          <VIcon
            :icon="showPassword ? APP_ICONS.VISIBILITY_OFF : APP_ICONS.VISIBILITY"
            size="1.05rem"
          />
        </button>

        <VIcon
          v-else-if="resolvedRightIcon"
          :icon="resolvedRightIcon"
          :size="resolvedIconSize"
          :color="iconColor || undefined"
          class="ui-input__icon ui-input__icon--right"
        />
      </div>
    </div>

    <p v-if="error" class="ui-field__message ui-field__message--error">
      <VIcon :icon="APP_ICONS.ALERT" size="0.875rem" class="ui-field__message-icon" />
      <span>{{ error }}</span>
    </p>
    <p v-else-if="warningMessage" class="ui-field__message ui-field__message--warning">
      <VIcon :icon="APP_ICONS.ALERT" size="0.875rem" class="ui-field__message-icon" />
      <span>{{ warningMessage }}</span>
    </p>
    <p v-else-if="successMessage" class="ui-field__message ui-field__message--success">
      <VIcon :icon="APP_ICONS.CHECK_CIRCLE" size="0.875rem" class="ui-field__message-icon" />
      <span>{{ successMessage }}</span>
    </p>
    <p v-else-if="hint" class="ui-field__hint">{{ hint }}</p>
  </div>
</template>

<script setup>
import { computed, ref, useId } from 'vue'
import { useI18n } from 'vue-i18n'
import { APP_ICONS } from '@/constants'
import VIcon from '@/views/components/VIcon/VIcon.vue'

const ICON_SIZE_MAP = Object.freeze({
  xs: '0.875rem',
  sm: '1rem',
  md: '1.05rem',
  lg: '1.15rem',
})

const props = defineProps({
  modelValue: { type: [String, Number], default: '' },
  label: { type: String, default: '' },
  type: { type: String, default: 'text' },
  placeholder: { type: String, default: '' },
  icon: { type: String, default: '' },
  iconRight: { type: String, default: '' },
  iconPosition: {
    type: String,
    default: 'left',
    validator: (v) => ['left', 'right'].includes(v),
  },
  iconColor: { type: String, default: '' },
  size: {
    type: String,
    default: 'md',
    validator: (v) => ['xs', 'sm', 'md', 'lg'].includes(v),
  },
  clearable: { type: Boolean, default: false },
  passwordToggle: { type: Boolean, default: false },
  clearLabel: { type: String, default: '' },
  showPasswordLabel: { type: String, default: '' },
  hidePasswordLabel: { type: String, default: '' },
  disabled: { type: Boolean, default: false },
  readonly: { type: Boolean, default: false },
  required: { type: Boolean, default: false },
  invalid: { type: Boolean, default: false },
  warning: { type: Boolean, default: false },
  success: { type: Boolean, default: false },
  error: { type: String, default: '' },
  warningMessage: { type: String, default: '' },
  successMessage: { type: String, default: '' },
  hint: { type: String, default: '' },
  autocomplete: { type: String, default: undefined },
  maxlength: { type: [String, Number], default: null },
  min: { type: [String, Number], default: undefined },
  max: { type: [String, Number], default: undefined },
  step: { type: [String, Number], default: undefined },
  id: { type: String, default: '' },
})

const emit = defineEmits(['update:modelValue', 'change', 'focus', 'blur', 'enter', 'clear'])

const { t } = useI18n()
const generatedId = `v-input-${useId()}`
const inputId = computed(() => props.id || generatedId)
const inputRef = ref(null)
const showPassword = ref(false)

const isInvalid = computed(() => props.invalid || Boolean(props.error))
const resolvedIconSize = computed(() => ICON_SIZE_MAP[props.size] || ICON_SIZE_MAP.md)
const resolvedRightIcon = computed(() => {
  if (props.iconRight) return props.iconRight
  if (props.icon && props.iconPosition === 'right') return props.icon
  return ''
})

const resolvedClearLabel = computed(() => props.clearLabel || t('common.clear', 'Clear'))
const resolvedShowPasswordLabel = computed(
  () => props.showPasswordLabel || t('auth.showPassword', 'Show password'),
)
const resolvedHidePasswordLabel = computed(
  () => props.hidePasswordLabel || t('auth.hidePassword', 'Hide password'),
)

const computedType = computed(() => {
  if (props.passwordToggle && props.type === 'password') {
    return showPassword.value ? 'text' : 'password'
  }
  return props.type
})

const hasValue = computed(
  () => props.modelValue !== '' && props.modelValue !== null && props.modelValue !== undefined,
)
const showClearBtn = computed(
  () => props.clearable && hasValue.value && !props.disabled && !props.readonly,
)
const showPasswordBtn = computed(() => props.passwordToggle && props.type === 'password')
const rightActionCount = computed(
  () =>
    (showClearBtn.value ? 1 : 0) + (showPasswordBtn.value ? 1 : resolvedRightIcon.value ? 1 : 0),
)

const onInput = (event) => {
  emit('update:modelValue', event.target.value)
}

const onClear = () => {
  emit('update:modelValue', '')
  emit('clear')
}

defineExpose({
  focus: () => inputRef.value?.focus(),
})
</script>

<style scoped>
.ui-field {
  display: flex;
  flex-direction: column;
  gap: 0.375rem;
  width: 100%;
  min-width: 0;
}

.ui-field__label {
  font-size: 0.8125rem;
  font-weight: 600;
  color: var(--color-text);
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
}

.ui-field__required {
  color: var(--color-danger-500);
}

.ui-input {
  position: relative;
  display: flex;
  align-items: center;
  width: 100%;
  min-width: 0;
}

.ui-input__control {
  width: 100%;
  min-width: 0;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background-color: var(--color-surface);
  color: var(--color-heading);
  caret-color: var(--color-primary-600);
  font-family: inherit;
  font-weight: 500;
  outline: none;
  transition:
    border-color 0.16s ease,
    box-shadow 0.16s ease,
    background-color 0.16s ease;
}

.ui-field--xs .ui-input__control {
  height: 1.875rem;
  padding: 0 0.625rem;
  font-size: 0.75rem;
}

.ui-field--sm .ui-input__control {
  height: 2.125rem;
  padding: 0 0.75rem;
  font-size: 0.8125rem;
}

.ui-field--md .ui-input__control {
  height: 2.5rem;
  padding: 0 0.875rem;
  font-size: 0.875rem;
}

.ui-field--lg .ui-input__control {
  height: 2.875rem;
  padding: 0 1rem;
  font-size: 0.9375rem;
}

.ui-input__control.has-left-icon {
  padding-left: 2.375rem;
}

.ui-field--xs .ui-input__control.has-left-icon {
  padding-left: 2rem;
}

.ui-input__control.has-right-action {
  padding-right: 2.375rem;
}

.ui-input__control.has-two-right-actions {
  padding-right: 4.25rem;
}

.ui-input__control::placeholder {
  color: var(--color-text-placeholder);
  font-weight: 400;
}

.ui-input__control:hover:not(:disabled):not(:focus) {
  border-color: var(--color-border-strong);
}

.ui-input__control:focus {
  border-color: var(--color-primary-600);
  box-shadow: 0 0 0 3px var(--color-primary-alpha-15);
}

.ui-field--error .ui-input__control {
  border-color: var(--color-danger-500);
  background-color: var(--color-danger-50);
  caret-color: var(--color-danger-500);
}

.ui-field--error .ui-input__control:focus {
  box-shadow: 0 0 0 3px var(--color-danger-alpha-15);
}

.ui-field--warning .ui-input__control {
  border-color: var(--color-warning-500);
  background-color: var(--color-warning-50);
}

.ui-field--success .ui-input__control {
  border-color: var(--color-success-500);
  background-color: var(--color-success-50);
}

.ui-field--disabled .ui-input__control {
  background-color: var(--color-surface-subtle);
  border-color: var(--color-border);
  color: var(--color-text-muted);
  cursor: not-allowed;
}

.ui-input__icon {
  color: var(--color-text-muted);
  pointer-events: none;
  transition: color 0.16s ease;
}

.ui-input:focus-within .ui-input__icon--left {
  color: var(--color-primary-600);
}

.ui-input__icon--left {
  position: absolute;
  left: 0.75rem;
}

.ui-input__actions {
  position: absolute;
  right: 0.5rem;
  display: inline-flex;
  align-items: center;
  gap: 0.125rem;
}

.ui-input__action-btn {
  width: 1.75rem;
  height: 1.75rem;
  border-radius: var(--radius-sm);
  border: none;
  background: transparent;
  color: var(--color-text-muted);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition:
    background-color 0.15s ease,
    color 0.15s ease;
}

.ui-input__action-btn:hover {
  background: var(--color-surface-subtle);
  color: var(--color-heading);
}

.ui-input__action-btn:focus-visible {
  outline: 2px solid var(--color-primary-500);
  outline-offset: 2px;
}

.ui-field__message {
  margin: 0;
  display: inline-flex;
  align-items: flex-start;
  gap: 0.3rem;
  font-size: 0.75rem;
  font-weight: 500;
  line-height: 1.4;
}

.ui-field__message-icon {
  flex-shrink: 0;
  margin-top: 0.1rem;
}

.ui-field__message--error {
  color: var(--color-danger-600);
}

.ui-field__message--warning {
  color: var(--color-warning-700);
}

.ui-field__message--success {
  color: var(--color-success-700);
}

.ui-field__hint {
  margin: 0;
  font-size: 0.75rem;
  color: var(--color-text-muted);
}
</style>

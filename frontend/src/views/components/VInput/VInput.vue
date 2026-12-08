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
          'has-right-action': hasRightAction,
        }"
        @input="onInput"
        @change="$emit('change', $event)"
        @focus="$emit('focus', $event)"
        @blur="$emit('blur', $event)"
        @keydown.enter="$emit('enter', $event)"
      />

      <div v-if="hasRightAction" class="ui-input__actions">
        <button
          v-if="clearable && hasValue && !disabled && !readonly"
          type="button"
          class="ui-input__action-btn"
          :aria-label="clearLabel"
          @click="onClear"
        >
          <VIcon :icon="APP_ICONS.CLOSE" size="1.0714rem" />
        </button>

        <button
          v-if="passwordToggle && type === 'password'"
          type="button"
          class="ui-input__action-btn"
          :aria-label="showPassword ? hidePasswordLabel : showPasswordLabel"
          @click="showPassword = !showPassword"
        >
          <VIcon
            :icon="showPassword ? APP_ICONS.VISIBILITY_OFF : APP_ICONS.VISIBILITY"
            size="1.2143rem"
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
      <VIcon :icon="APP_ICONS.ALERT" size="0.9286rem" class="ui-field__message-icon" />
      <span>{{ error }}</span>
    </p>
    <p v-else-if="warningMessage" class="ui-field__message ui-field__message--warning">
      <VIcon :icon="APP_ICONS.ALERT" size="0.9286rem" class="ui-field__message-icon" />
      <span>{{ warningMessage }}</span>
    </p>
    <p v-else-if="successMessage" class="ui-field__message ui-field__message--success">
      <VIcon :icon="APP_ICONS.CHECK_CIRCLE" size="0.9286rem" class="ui-field__message-icon" />
      <span>{{ successMessage }}</span>
    </p>
    <p v-else-if="hint" class="ui-field__hint">{{ hint }}</p>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { APP_ICONS } from '@/constants'
import VIcon from '@/views/components/VIcon/VIcon.vue'

let fieldCounter = 0

const ICON_SIZE_MAP = Object.freeze({
  xs: '1rem',
  sm: '1.1429rem',
  md: '1.2857rem',
  lg: '1.4286rem',
})

const props = defineProps({
  modelValue: {
    type: [String, Number],
    default: '',
  },
  label: {
    type: String,
    default: '',
  },
  type: {
    type: String,
    default: 'text',
  },
  placeholder: {
    type: String,
    default: '',
  },
  icon: {
    type: String,
    default: '',
  },
  iconRight: {
    type: String,
    default: '',
  },
  iconPosition: {
    type: String,
    default: 'left',
    validator: (v) => ['left', 'right'].includes(v),
  },
  iconColor: {
    type: String,
    default: '',
  },
  size: {
    type: String,
    default: 'md',
    validator: (v) => ['xs', 'sm', 'md', 'lg'].includes(v),
  },
  clearable: {
    type: Boolean,
    default: false,
  },
  passwordToggle: {
    type: Boolean,
    default: false,
  },
  clearLabel: {
    type: String,
    default: 'Clear',
  },
  showPasswordLabel: {
    type: String,
    default: 'Show password',
  },
  hidePasswordLabel: {
    type: String,
    default: 'Hide password',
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
  invalid: {
    type: Boolean,
    default: false,
  },
  warning: {
    type: Boolean,
    default: false,
  },
  success: {
    type: Boolean,
    default: false,
  },
  error: {
    type: String,
    default: '',
  },
  warningMessage: {
    type: String,
    default: '',
  },
  successMessage: {
    type: String,
    default: '',
  },
  hint: {
    type: String,
    default: '',
  },
  autocomplete: {
    type: String,
    default: undefined,
  },
  maxlength: {
    type: [String, Number],
    default: null,
  },
  min: {
    type: [String, Number],
    default: undefined,
  },
  max: {
    type: [String, Number],
    default: undefined,
  },
  step: {
    type: [String, Number],
    default: undefined,
  },
  id: {
    type: String,
    default: '',
  },
})

const emit = defineEmits(['update:modelValue', 'change', 'focus', 'blur', 'enter', 'clear'])

const generatedId = `v-input-${++fieldCounter}`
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

const computedType = computed(() => {
  if (props.passwordToggle && props.type === 'password') {
    return showPassword.value ? 'text' : 'password'
  }
  return props.type
})

const hasValue = computed(
  () => props.modelValue !== '' && props.modelValue !== null && props.modelValue !== undefined
)

const hasRightAction = computed(
  () =>
    (props.clearable && hasValue.value && !props.disabled && !props.readonly) ||
    (props.passwordToggle && props.type === 'password') ||
    Boolean(resolvedRightIcon.value)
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
/* ==========================================================================
   VInput — Foxgo-inspired crisp 2px-border input with 12px radius,
   brand hover/focus ring, and semantic error/warning/success surfaces.
   ========================================================================== */
.ui-field {
  display: flex;
  flex-direction: column;
  gap: 0.4286rem;
  width: 100%;
  min-width: 0;
}

.ui-field__label {
  font-size: 0.8929rem;
  font-weight: 600;
  color: var(--color-slate-700);
  display: inline-flex;
  align-items: center;
  gap: 0.2143rem;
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
  border: 0.1429rem solid var(--color-slate-200);
  border-radius: var(--radius-md, 0.8571rem);
  background-color: var(--color-white);
  color: var(--color-slate-900);
  caret-color: var(--color-primary-500);
  font-family: inherit;
  font-weight: 500;
  outline: none;
  transition:
    border-color 0.16s ease,
    box-shadow 0.16s ease,
    background-color 0.16s ease;
}

/* Sizes — exact Foxgo heights (xs: 32px, sm: 40px, md: 48px, lg: 56px) */
.ui-field--xs .ui-input__control {
  height: 2.2857rem;
  padding: 0 0.8571rem;
  font-size: 0.8571rem;
}

.ui-field--sm .ui-input__control {
  height: 2.8571rem;
  padding: 0 1rem;
  font-size: 0.9286rem;
}

.ui-field--md .ui-input__control {
  height: 3.4286rem;
  padding: 0 1.0714rem;
  font-size: 1rem;
}

.ui-field--lg .ui-input__control {
  height: 4rem;
  padding: 0 1.1429rem;
  font-size: 1.0714rem;
}

.ui-input__control.has-left-icon {
  padding-left: 2.7143rem;
}

.ui-field--xs .ui-input__control.has-left-icon {
  padding-left: 2.2857rem;
}

.ui-input__control.has-right-action {
  padding-right: 2.7143rem;
}

.ui-input__control::placeholder {
  color: var(--color-slate-400);
  font-weight: 400;
}

/* Hover & Focus — Foxgo signature primary border + 3px soft focus ring */
.ui-input__control:hover:not(:disabled):not(:focus) {
  border-color: var(--color-primary-500);
}

.ui-input__control:focus {
  border-color: var(--color-primary-500);
  box-shadow: 0 0 0 0.2143rem var(--color-primary-alpha-15);
}

/* Semantic States — Error / Warning / Success (Foxgo tinted surface + 2px border) */
.ui-field--error .ui-input__control {
  border-color: var(--color-danger-500);
  background-color: var(--color-danger-50);
  color: var(--color-slate-900);
  caret-color: var(--color-danger-500);
  box-shadow: none;
}

.ui-field--error .ui-input__control:hover,
.ui-field--error .ui-input__control:focus {
  border-color: var(--color-danger-500);
  box-shadow: 0 0 0 0.2143rem var(--color-danger-alpha-15);
}

.ui-field--warning .ui-input__control {
  border-color: var(--color-warning-500);
  background-color: var(--color-warning-50);
}

.ui-field--warning .ui-input__control:hover,
.ui-field--warning .ui-input__control:focus {
  border-color: var(--color-warning-500);
  box-shadow: none;
}

.ui-field--success .ui-input__control {
  border-color: var(--color-success-500);
  background-color: var(--color-success-50);
}

.ui-field--success .ui-input__control:hover,
.ui-field--success .ui-input__control:focus {
  border-color: var(--color-success-500);
  box-shadow: none;
}

/* Disabled — Foxgo crisp slate-100 surface + slate-200 2px border */
.ui-field--disabled .ui-input__control {
  background-color: var(--color-slate-100);
  border-color: var(--color-slate-200);
  color: var(--color-slate-400);
  cursor: not-allowed;
  box-shadow: none;
}

.ui-field--disabled .ui-input__control::placeholder {
  color: var(--color-slate-400);
}

/* Icons & Actions */
.ui-input__icon {
  color: var(--color-slate-500);
  pointer-events: none;
  transition: color 0.16s ease;
}

.ui-field--disabled .ui-input__icon {
  color: var(--color-slate-300);
}

.ui-input:focus-within .ui-input__icon--left {
  color: var(--color-primary-600);
}

.ui-field--error .ui-input:focus-within .ui-input__icon--left {
  color: var(--color-danger-600);
}

.ui-input__icon--left {
  position: absolute;
  left: 0.9286rem;
}

.ui-field--xs .ui-input__icon--left {
  left: 0.7143rem;
}

.ui-input__actions {
  position: absolute;
  right: 0.5714rem;
  display: inline-flex;
  align-items: center;
  gap: 0.2143rem;
}

.ui-input__action-btn {
  width: 1.9286rem;
  height: 1.9286rem;
  border-radius: var(--radius-sm, 0.5714rem);
  border: none;
  background: transparent;
  color: var(--color-slate-500);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background-color 0.15s ease, color 0.15s ease;
}

.ui-input__action-btn:hover {
  background: var(--color-slate-100);
  color: var(--color-slate-800);
}

/* Foxgo field-message styling */
.ui-field__message {
  margin: 0;
  display: inline-flex;
  align-items: flex-start;
  gap: 0.3571rem;
  font-size: 0.8571rem;
  font-weight: 500;
  line-height: 1.4;
}

.ui-field__message-icon {
  flex-shrink: 0;
  margin-top: 0.1429rem;
}

.ui-field__message--error {
  color: var(--color-danger-700);
}

.ui-field__message--warning {
  color: var(--color-warning-700);
}

.ui-field__message--success {
  color: var(--color-success-700);
}

.ui-field__hint {
  margin: 0;
  font-size: 0.8214rem;
  color: var(--color-slate-500);
  line-height: 1.35;
}
</style>

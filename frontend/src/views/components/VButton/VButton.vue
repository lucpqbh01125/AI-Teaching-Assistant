<template>
  <component
    :is="componentTag"
    :to="to || undefined"
    :type="to ? undefined : type"
    :disabled="to ? undefined : isDisabled"
    :aria-busy="loading || undefined"
    :aria-disabled="isDisabled || undefined"
    class="ui-button"
    :class="[
      `ui-button--${variant}`,
      `ui-button--${size}`,
      {
        'ui-button--block': block,
        'ui-button--rounded': rounded,
        'ui-button--icon-only': iconOnly,
        'ui-button--uppercase': uppercase,
        'ui-button--loading': loading,
        'ui-button--disabled': isDisabled,
      },
    ]"
    @click="handleClick"
  >
    <VIcon
      v-if="loading"
      :icon="APP_ICONS.LOADING"
      :size="resolvedIconSize"
      spin
      class="ui-button__icon"
    />
    <VIcon
      v-else-if="icon && iconPosition === 'left'"
      :icon="icon"
      :size="resolvedIconSize"
      :color="iconColor"
      class="ui-button__icon"
    />

    <span v-if="!iconOnly && (label || $slots.default)" class="ui-button__label">
      <slot>{{ label }}</slot>
    </span>

    <VIcon
      v-if="!loading && resolvedRightIcon"
      :icon="resolvedRightIcon"
      :size="resolvedIconSize"
      :color="iconColor"
      class="ui-button__icon"
    />
  </component>
</template>

<script setup>
import { computed } from 'vue'
import { APP_ICONS } from '@/constants'
import VIcon from '@/views/components/VIcon/VIcon.vue'

const ICON_SIZE_MAP = Object.freeze({
  xs: '0.875rem',
  sm: '1rem',
  md: '1.125rem',
  lg: '1.25rem',
})

const props = defineProps({
  label: {
    type: String,
    default: '',
  },
  variant: {
    type: String,
    default: 'primary',
    validator: (v) =>
      [
        'primary',
        'secondary',
        'tertiary',
        'select',
        'outline',
        'ghost',
        'tonal',
        'success',
        'danger',
        'danger-tonal',
        'white',
      ].includes(v),
  },
  size: {
    type: String,
    default: 'md',
    validator: (v) => ['xs', 'sm', 'md', 'lg'].includes(v),
  },
  type: {
    type: String,
    default: 'button',
    validator: (v) => ['button', 'submit', 'reset'].includes(v),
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
  iconSize: {
    type: String,
    default: '',
  },
  iconColor: {
    type: String,
    default: 'currentColor',
  },
  iconOnly: {
    type: Boolean,
    default: false,
  },
  shadow: {
    type: Boolean,
    default: false,
  },
  uppercase: {
    type: Boolean,
    default: false,
  },
  loading: {
    type: Boolean,
    default: false,
  },
  disabled: {
    type: Boolean,
    default: false,
  },
  block: {
    type: Boolean,
    default: false,
  },
  rounded: {
    type: Boolean,
    default: false,
  },
  to: {
    type: [String, Object],
    default: null,
  },
})

const emit = defineEmits(['click'])

const componentTag = computed(() => (props.to ? 'router-link' : 'button'))
const isDisabled = computed(() => props.disabled || props.loading)
const resolvedIconSize = computed(() => props.iconSize || ICON_SIZE_MAP[props.size] || ICON_SIZE_MAP.md)
const resolvedRightIcon = computed(() => {
  if (props.iconRight) return props.iconRight
  if (props.icon && props.iconPosition === 'right') return props.icon
  return ''
})

const handleClick = (event) => {
  if (isDisabled.value) {
    event.preventDefault()
    return
  }
  emit('click', event)
}
</script>

<style scoped>
/* ==========================================================================
   VButton — Warm Academic Flat SaaS Design System (16px Rem Scale)
   Crisp 1px borders, balanced heights (28/34/40/46px), zero 3D protrusion.
   ========================================================================== */
.ui-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.45rem;
  border: 1px solid transparent;
  border-radius: var(--radius-md);
  font-weight: 600;
  font-family: var(--font-sans);
  line-height: 1.25;
  text-decoration: none;
  cursor: pointer;
  white-space: nowrap;
  user-select: none;
  position: relative;
  transition:
    background-color 0.16s ease,
    border-color 0.16s ease,
    color 0.16s ease,
    box-shadow 0.16s ease,
    transform 0.1s ease;
}

.ui-button:focus-visible {
  outline: none;
  box-shadow: 0 0 0 3px var(--color-primary-alpha-28);
}

.ui-button:active:not(:disabled):not(.ui-button--disabled) {
  transform: translateY(1px);
}

/* Balanced SaaS Heights */
.ui-button--xs {
  height: 1.75rem;
  padding: 0 0.625rem;
  font-size: 0.75rem;
  border-radius: var(--radius-sm);
}

.ui-button--sm {
  height: 2.125rem;
  padding: 0 0.875rem;
  font-size: 0.8125rem;
}

.ui-button--md {
  height: 2.5rem;
  padding: 0 1.125rem;
  font-size: 0.875rem;
}

.ui-button--lg {
  height: 2.875rem;
  padding: 0 1.375rem;
  font-size: 0.9375rem;
}

/* Icon-only square buttons */
.ui-button--icon-only.ui-button--xs {
  width: 1.75rem;
  padding: 0;
}

.ui-button--icon-only.ui-button--sm {
  width: 2.125rem;
  padding: 0;
}

.ui-button--icon-only.ui-button--md {
  width: 2.5rem;
  padding: 0;
}

.ui-button--icon-only.ui-button--lg {
  width: 2.875rem;
  padding: 0;
}

.ui-button--block {
  width: 100%;
}

.ui-button--rounded {
  border-radius: var(--radius-pill);
}

.ui-button--uppercase {
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

/* Primary — Deep Teal */
.ui-button--primary {
  background: var(--color-primary-600);
  border-color: var(--color-primary-600);
  color: var(--color-white);
  box-shadow: var(--shadow-xs);
}

.ui-button--primary:hover:not(:disabled):not(.ui-button--disabled) {
  background: var(--color-primary-700);
  border-color: var(--color-primary-700);
  box-shadow: var(--shadow-sm);
}

/* Secondary — Crisp Surface */
.ui-button--secondary,
.ui-button--outline,
.ui-button--select {
  background: var(--color-surface);
  border-color: var(--color-border);
  color: var(--color-text);
  box-shadow: var(--shadow-xs);
}

.ui-button--secondary:hover:not(:disabled):not(.ui-button--disabled),
.ui-button--outline:hover:not(:disabled):not(.ui-button--disabled),
.ui-button--select:hover:not(:disabled):not(.ui-button--disabled) {
  background: var(--color-surface-subtle);
  border-color: var(--color-border-strong);
  color: var(--color-heading);
}

/* Tertiary / Tonal */
.ui-button--tertiary,
.ui-button--tonal {
  background: var(--color-primary-50);
  border-color: var(--color-primary-200);
  color: var(--color-primary-700);
}

.ui-button--tertiary:hover:not(:disabled):not(.ui-button--disabled),
.ui-button--tonal:hover:not(:disabled):not(.ui-button--disabled) {
  background: var(--color-primary-100);
  border-color: var(--color-primary-300);
}

/* Ghost */
.ui-button--ghost {
  background: transparent;
  border-color: transparent;
  color: var(--color-text-secondary);
}

.ui-button--ghost:hover:not(:disabled):not(.ui-button--disabled) {
  background: var(--color-surface-subtle);
  color: var(--color-heading);
}

/* White (on Brand Hero Banner) */
.ui-button--white {
  background: var(--color-white);
  border-color: rgba(255, 255, 255, 0.85);
  color: #0f766e;
  box-shadow: var(--shadow-sm);
}

.ui-button--white:hover:not(:disabled):not(.ui-button--disabled) {
  background: #f0fdfa;
  border-color: var(--color-white);
}

/* Success */
.ui-button--success {
  background: var(--color-success-500);
  border-color: var(--color-success-500);
  color: var(--color-white);
}

.ui-button--success:hover:not(:disabled):not(.ui-button--disabled) {
  background: var(--color-success-700);
  border-color: var(--color-success-700);
}

/* Danger */
.ui-button--danger {
  background: var(--color-danger-500);
  border-color: var(--color-danger-500);
  color: var(--color-white);
}

.ui-button--danger:hover:not(:disabled):not(.ui-button--disabled) {
  background: var(--color-danger-600);
  border-color: var(--color-danger-600);
}

.ui-button--danger:focus-visible {
  box-shadow: 0 0 0 3px var(--color-danger-alpha-25);
}

/* Danger Tonal */
.ui-button--danger-tonal {
  background: var(--color-danger-50);
  border-color: var(--color-danger-200);
  color: var(--color-danger-600);
}

.ui-button--danger-tonal:hover:not(:disabled):not(.ui-button--disabled) {
  background: var(--color-danger-500);
  border-color: var(--color-danger-500);
  color: var(--color-white);
}

/* Disabled */
.ui-button--disabled,
.ui-button:disabled {
  opacity: 0.55;
  cursor: not-allowed;
  box-shadow: none;
  transform: none;
}

.ui-button__label {
  display: inline-flex;
  align-items: center;
}
</style>

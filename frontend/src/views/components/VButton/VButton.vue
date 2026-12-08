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
        'ui-button--raised': isRaised,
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
  xs: '1.1429rem',
  sm: '1.2857rem',
  md: '1.4286rem',
  lg: '1.5714rem',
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
    default: true,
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
const isRaised = computed(() => props.shadow && props.variant !== 'ghost')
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
   VButton — Exact Foxgo `_button.scss` Design Language
   - 12px border-radius (0.8571rem)
   - Bold 700 label typography
   - Signature 4px (0.2857rem) beveled border + 4px (0.2857rem) 3D bottom lip
   - Exact Foxgo heights: xs 32px / sm 40px / md 48px / lg 56px
   ========================================================================== */
.ui-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  border-style: solid;
  border-width: 0.1429rem;
  border-color: transparent;
  border-radius: 0.8571rem;
  font-weight: 700;
  font-family: inherit;
  line-height: 1.25;
  text-decoration: none;
  cursor: pointer;
  white-space: nowrap;
  user-select: none;
  position: relative;
  transition:
    background-color 0.12s ease,
    border-color 0.12s ease,
    color 0.12s ease,
    box-shadow 0.12s ease,
    transform 0.08s ease;
}

.ui-button:focus-visible {
  outline: none;
  box-shadow: 0 0 0 0.2143rem var(--color-primary-alpha-15);
}

.ui-button--uppercase {
  text-transform: uppercase;
  letter-spacing: 0.03em;
}

/* Exact Foxgo Sizes (1rem = 14px -> xs: 32px, sm: 40px, md: 48px, lg: 56px) */
.ui-button--xs {
  height: 2.2857rem;
  padding: 0 1rem;
  font-size: 0.8571rem;
  line-height: 1.1429rem;
}

.ui-button--sm {
  height: 2.8571rem;
  padding: 0 1.1429rem;
  font-size: 1rem;
  line-height: 1.4286rem;
}

.ui-button--md {
  height: 3.4286rem;
  padding: 0 1.2857rem;
  font-size: 1.1429rem;
  line-height: 1.7143rem;
}

.ui-button--lg {
  height: 4rem;
  padding: 0 1.4286rem;
  font-size: 1.2857rem;
  line-height: 1.7143rem;
}

/* Icon-only targets matching Foxgo proportions */
.ui-button--icon-only.ui-button--xs {
  width: 2.2857rem;
  min-width: 2.2857rem;
  padding: 0;
}

.ui-button--icon-only.ui-button--sm {
  width: 2.8571rem;
  min-width: 2.8571rem;
  padding: 0;
}

.ui-button--icon-only.ui-button--md {
  width: 3.4286rem;
  min-width: 3.4286rem;
  padding: 0;
}

.ui-button--icon-only.ui-button--lg {
  width: 4rem;
  min-width: 4rem;
  padding: 0;
}

.ui-button--block {
  width: 100%;
}

.ui-button--rounded {
  border-radius: var(--radius-pill, 71.3571rem);
}

/* --------------------------------------------------------------------------
   1. PRIMARY (Foxgo Primary: 4px lighter rim + 4px deep bottom ledge)
   -------------------------------------------------------------------------- */
.ui-button--primary {
  background: var(--color-primary-600);
  border-width: 0;
  color: var(--color-slate-50);
}

.ui-button--primary.ui-button--raised {
  border-width: 0.2857rem;
  border-color: var(--color-primary-500);
  box-shadow: 0 0.2857rem 0 0 var(--color-primary-800);
}

.ui-button--primary.ui-button--raised:hover:not(.ui-button--disabled) {
  background: var(--color-primary-500);
  border-color: var(--color-primary-400);
  box-shadow: 0 0.2857rem 0 0 var(--color-primary-700);
}

.ui-button--primary.ui-button--raised:active:not(.ui-button--disabled) {
  background: var(--color-primary-500);
  border-color: var(--color-primary-600);
  box-shadow: 0 0.1429rem 0 0 var(--color-primary-800);
  transform: translateY(0.1429rem);
}

/* --------------------------------------------------------------------------
   2. SECONDARY & OUTLINE (Foxgo Secondary: white bg + 4px primary-200 border
      + primary text + 4px primary-500 bottom ledge)
   -------------------------------------------------------------------------- */
.ui-button--secondary,
.ui-button--outline {
  background: var(--color-white);
  color: var(--color-primary-600);
  border-width: 0.2857rem;
  border-color: var(--color-primary-200);
}

.ui-button--secondary.ui-button--raised,
.ui-button--outline.ui-button--raised {
  box-shadow: 0 0.2857rem 0 0 var(--color-primary-500);
}

.ui-button--secondary.ui-button--raised:hover:not(.ui-button--disabled),
.ui-button--outline.ui-button--raised:hover:not(.ui-button--disabled) {
  background: var(--color-primary-50);
  color: var(--color-primary-700);
  border-color: var(--color-primary-300);
  box-shadow: 0 0.2857rem 0 0 var(--color-primary-400);
}

.ui-button--secondary.ui-button--raised:active:not(.ui-button--disabled),
.ui-button--outline.ui-button--raised:active:not(.ui-button--disabled) {
  background: var(--color-primary-100);
  color: var(--color-primary-700);
  border-color: var(--color-primary-400);
  box-shadow: 0 0.1429rem 0 0 var(--color-primary-600);
  transform: translateY(0.1429rem);
}

/* --------------------------------------------------------------------------
   3. TERTIARY (Foxgo Tertiary: white bg + 4px slate-100 border + primary text
      + 4px slate-200 bottom ledge)
   -------------------------------------------------------------------------- */
.ui-button--tertiary {
  background: var(--color-white);
  color: var(--color-primary-600);
  border-width: 0.1429rem;
  border-color: var(--color-slate-200);
}

.ui-button--tertiary.ui-button--raised {
  border-width: 0.2857rem;
  border-color: var(--color-slate-100);
  box-shadow: 0 0.2857rem 0 0 var(--color-slate-200);
}

.ui-button--tertiary.ui-button--raised:hover:not(.ui-button--disabled) {
  background: var(--color-slate-100);
  border-color: var(--color-slate-200);
  box-shadow: 0 0.2857rem 0 0 var(--color-slate-300);
}

.ui-button--tertiary.ui-button--raised:active:not(.ui-button--disabled) {
  background: var(--color-primary-50);
  border-color: var(--color-slate-300);
  box-shadow: 0 0.1429rem 0 0 var(--color-slate-400);
  transform: translateY(0.1429rem);
}

/* --------------------------------------------------------------------------
   4. SELECT (Foxgo Select: slate-50 bg + 2px slate-200 border + 2px shadow)
   -------------------------------------------------------------------------- */
.ui-button--select {
  background: var(--color-slate-50);
  color: var(--color-slate-800);
  border-width: 0.1429rem;
  border-color: var(--color-slate-200);
}

.ui-button--select.ui-button--raised {
  box-shadow: 0 0.1429rem 0 0 var(--color-slate-200);
}

.ui-button--select.ui-button--raised:hover:not(.ui-button--disabled) {
  background: var(--color-slate-100);
  box-shadow: 0 0.1429rem 0 0 var(--color-slate-200);
}

.ui-button--select.ui-button--raised:active:not(.ui-button--disabled) {
  background: var(--color-primary-50);
  color: var(--color-primary-600);
  border-color: var(--color-primary-300);
  box-shadow: none;
  transform: translateY(0.1429rem);
}

/* --------------------------------------------------------------------------
   5. TONAL (Soft primary status button matching Foxgo status style)
   -------------------------------------------------------------------------- */
.ui-button--tonal {
  background: var(--color-primary-50);
  color: var(--color-primary-700);
  border-width: 0.1429rem;
  border-color: var(--color-primary-200);
}

.ui-button--tonal.ui-button--raised {
  box-shadow: 0 0.1429rem 0 0 var(--color-primary-200);
}

.ui-button--tonal.ui-button--raised:hover:not(.ui-button--disabled) {
  background: var(--color-primary-100);
  border-color: var(--color-primary-300);
}

.ui-button--tonal.ui-button--raised:active:not(.ui-button--disabled) {
  box-shadow: none;
  transform: translateY(0.1429rem);
}

/* --------------------------------------------------------------------------
   6. SUCCESS (Foxgo Success status button: 2px border + 2px bottom lip)
   -------------------------------------------------------------------------- */
.ui-button--success {
  background: var(--color-success-50);
  color: var(--color-success-700);
  border-width: 0.1429rem;
  border-color: var(--color-success-200);
}

.ui-button--success.ui-button--raised {
  box-shadow: 0 0.1429rem 0 0 var(--color-success-200);
}

.ui-button--success.ui-button--raised:hover:not(.ui-button--disabled) {
  background: var(--color-success-200);
  border-color: var(--color-success-500);
}

.ui-button--success.ui-button--raised:active:not(.ui-button--disabled) {
  box-shadow: none;
  transform: translateY(0.1429rem);
}

/* --------------------------------------------------------------------------
   7. DANGER & DANGER-TONAL
   - danger: 4px beveled solid red (confirm delete CTAs)
   - danger-tonal: exact Foxgo soft danger status (2px border + 2px shadow)
   -------------------------------------------------------------------------- */
.ui-button--danger {
  background: var(--color-danger-600);
  color: var(--color-white);
  border-width: 0;
}

.ui-button--danger.ui-button--raised {
  border-width: 0.2857rem;
  border-color: var(--color-danger-400);
  box-shadow: 0 0.2857rem 0 0 var(--color-danger-700);
}

.ui-button--danger.ui-button--raised:hover:not(.ui-button--disabled) {
  background: var(--color-danger-500);
  border-color: var(--color-danger-400);
  box-shadow: 0 0.2857rem 0 0 var(--color-danger-600);
}

.ui-button--danger.ui-button--raised:active:not(.ui-button--disabled) {
  background: var(--color-danger-600);
  border-color: var(--color-danger-600);
  box-shadow: 0 0.1429rem 0 0 var(--color-danger-700);
  transform: translateY(0.1429rem);
}

.ui-button--danger:focus-visible {
  box-shadow: 0 0 0 0.2143rem var(--color-danger-alpha-15);
}

.ui-button--danger-tonal {
  background: var(--color-danger-50);
  color: var(--color-danger-700);
  border-width: 0.1429rem;
  border-color: var(--color-danger-200);
}

.ui-button--danger-tonal.ui-button--raised {
  box-shadow: 0 0.1429rem 0 0 var(--color-danger-200);
}

.ui-button--danger-tonal.ui-button--raised:hover:not(.ui-button--disabled) {
  background: var(--color-danger-200);
  border-color: var(--color-danger-400);
}

.ui-button--danger-tonal.ui-button--raised:active:not(.ui-button--disabled) {
  box-shadow: none;
  transform: translateY(0.1429rem);
}

/* --------------------------------------------------------------------------
   8. WHITE (Foxgo raised white button for brand hero banners)
   -------------------------------------------------------------------------- */
.ui-button--white {
  background: var(--color-white);
  color: var(--color-primary-600);
  border-width: 0.2857rem;
  border-color: var(--color-primary-100);
}

.ui-button--white.ui-button--raised {
  box-shadow: 0 0.2857rem 0 0 var(--color-primary-300);
}

.ui-button--white.ui-button--raised:hover:not(.ui-button--disabled) {
  background: var(--color-primary-50);
  border-color: var(--color-primary-200);
  color: var(--color-primary-700);
  box-shadow: 0 0.2857rem 0 0 var(--color-primary-300);
}

.ui-button--white.ui-button--raised:active:not(.ui-button--disabled) {
  box-shadow: 0 0.1429rem 0 0 var(--color-primary-300);
  transform: translateY(0.1429rem);
}

/* --------------------------------------------------------------------------
   9. GHOST (Flat utility button for close icons / snackbars)
   -------------------------------------------------------------------------- */
.ui-button--ghost {
  background: transparent;
  border-width: 0;
  color: var(--color-slate-600);
  box-shadow: none;
}

.ui-button--ghost:hover:not(.ui-button--disabled) {
  background: var(--color-slate-100);
  color: var(--color-slate-900);
}

.ui-button--ghost:active:not(.ui-button--disabled) {
  transform: translateY(0.0357rem);
}

/* --------------------------------------------------------------------------
   DISABLED (Exact Foxgo crisp disabled state: slate-200 bg + 4px slate-100
   border + 4px slate-300 shadow, opacity: 1)
   -------------------------------------------------------------------------- */
.ui-button--disabled:not(.ui-button--ghost) {
  background: var(--color-slate-200);
  border-color: var(--color-slate-100);
  color: var(--color-slate-400);
  box-shadow: 0 0.2857rem 0 0 var(--color-slate-300);
  opacity: 1;
  cursor: not-allowed;
  pointer-events: none;
}

.ui-button--disabled.ui-button--ghost {
  opacity: 0.45;
  cursor: not-allowed;
  pointer-events: none;
}

.ui-button__icon {
  flex-shrink: 0;
}

.ui-button__label {
  display: inline-flex;
  align-items: center;
  gap: 0.2857rem;
}
</style>

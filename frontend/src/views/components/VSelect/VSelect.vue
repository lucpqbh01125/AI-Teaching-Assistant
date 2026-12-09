<template>
  <div
    class="ui-field"
    :class="[
      `ui-field--${size}`,
      { 'ui-field--error': Boolean(error), 'ui-field--disabled': disabled },
    ]"
  >
    <label v-if="label" :for="selectId" class="ui-field__label">
      <span>{{ label }}</span>
      <span v-if="required" class="ui-field__required" aria-hidden="true">*</span>
    </label>

    <v-menu
      v-model="isOpen"
      :disabled="disabled"
      location="bottom start"
      :offset="6"
      transition="scale-transition"
    >
      <template #activator="{ props: menuProps }">
        <button
          :id="selectId"
          type="button"
          class="ui-select__trigger"
          :class="{ 'is-open': isOpen, 'is-placeholder': !selectedOption }"
          :disabled="disabled"
          :aria-expanded="isOpen"
          aria-haspopup="listbox"
          v-bind="menuProps"
          @keydown="handleTriggerKeydown"
        >
          <span class="ui-select__value">
            {{ selectedOption ? selectedOption.label : placeholder || '—' }}
          </span>
          <VIcon
            :icon="APP_ICONS.CHEVRON_DOWN"
            size="1rem"
            class="ui-select__chevron"
            :class="{ 'is-rotated': isOpen }"
          />
        </button>
      </template>

      <div class="ui-select__menu" role="listbox" @keydown="handleMenuKeydown">
        <button
          v-for="(opt, idx) in normalizedOptions"
          :key="String(opt.value)"
          type="button"
          role="option"
          class="ui-select__option"
          :class="{
            'is-selected': isSelected(opt.value),
            'is-focused': idx === activeIndex,
            'is-disabled': opt.disabled,
          }"
          :aria-selected="isSelected(opt.value)"
          :disabled="opt.disabled"
          @click="selectOption(opt)"
          @mouseenter="activeIndex = idx"
        >
          <span class="ui-select__option-label">{{ opt.label }}</span>
          <VIcon
            v-if="isSelected(opt.value)"
            :icon="APP_ICONS.CHECK_CIRCLE"
            size="1rem"
            class="ui-select__option-check"
          />
        </button>
      </div>
    </v-menu>

    <p v-if="error" class="ui-field__message ui-field__message--error">
      <VIcon :icon="APP_ICONS.ALERT" size="0.875rem" class="ui-field__message-icon" />
      <span>{{ error }}</span>
    </p>
    <p v-else-if="hint" class="ui-field__hint">{{ hint }}</p>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { APP_ICONS } from '@/constants'
import VIcon from '@/views/components/VIcon/VIcon.vue'

let selectCounter = 0

const props = defineProps({
  modelValue: { type: [String, Number, Boolean], default: '' },
  options: { type: Array, default: () => [] },
  optionLabel: { type: String, default: 'label' },
  optionValue: { type: String, default: 'value' },
  label: { type: String, default: '' },
  placeholder: { type: String, default: '' },
  size: {
    type: String,
    default: 'md',
    validator: (v) => ['xs', 'sm', 'md', 'lg'].includes(v),
  },
  disabled: { type: Boolean, default: false },
  required: { type: Boolean, default: false },
  error: { type: String, default: '' },
  hint: { type: String, default: '' },
  id: { type: String, default: '' },
})

const emit = defineEmits(['update:modelValue', 'change'])

const generatedId = `v-select-${++selectCounter}`
const selectId = computed(() => props.id || generatedId)
const isOpen = ref(false)
const activeIndex = ref(-1)

const normalizedOptions = computed(() =>
  props.options.map((item) => {
    if (item !== null && typeof item === 'object') {
      return {
        label: item[props.optionLabel] ?? item.title ?? String(item[props.optionValue] ?? ''),
        value: item[props.optionValue],
        disabled: Boolean(item.disabled),
      }
    }
    return { label: String(item), value: item, disabled: false }
  })
)

const isSelected = (value) => String(value) === String(props.modelValue)

const selectedOption = computed(
  () => normalizedOptions.value.find((opt) => isSelected(opt.value)) || null
)

watch(isOpen, (open) => {
  if (open) {
    activeIndex.value = normalizedOptions.value.findIndex((opt) => isSelected(opt.value))
  }
})

const selectOption = (opt) => {
  if (!opt || opt.disabled) return
  isOpen.value = false
  emit('update:modelValue', opt.value)
  emit('change', opt.value)
}

function moveActive(delta) {
  const opts = normalizedOptions.value
  if (!opts.length) return
  let next = activeIndex.value
  for (let i = 0; i < opts.length; i++) {
    next = (next + delta + opts.length) % opts.length
    if (!opts[next].disabled) {
      activeIndex.value = next
      return
    }
  }
}

function handleTriggerKeydown(event) {
  if (props.disabled) return
  if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
    event.preventDefault()
    if (!isOpen.value) {
      isOpen.value = true
      return
    }
    moveActive(event.key === 'ArrowDown' ? 1 : -1)
  } else if (event.key === 'Enter' && isOpen.value && activeIndex.value >= 0) {
    event.preventDefault()
    selectOption(normalizedOptions.value[activeIndex.value])
  } else if (event.key === 'Escape' && isOpen.value) {
    event.preventDefault()
    isOpen.value = false
  }
}

function handleMenuKeydown(event) {
  handleTriggerKeydown(event)
}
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

.ui-select__trigger {
  width: 100%;
  display: inline-flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background: var(--color-surface);
  color: var(--color-heading);
  font-family: inherit;
  font-weight: 500;
  text-align: left;
  cursor: pointer;
  outline: none;
  transition:
    border-color 0.16s ease,
    box-shadow 0.16s ease,
    background-color 0.16s ease;
}

.ui-field--xs .ui-select__trigger {
  height: 1.875rem;
  padding: 0 0.625rem;
  font-size: 0.75rem;
}

.ui-field--sm .ui-select__trigger {
  height: 2.125rem;
  padding: 0 0.75rem;
  font-size: 0.8125rem;
}

.ui-field--md .ui-select__trigger {
  height: 2.5rem;
  padding: 0 0.875rem;
  font-size: 0.875rem;
}

.ui-field--lg .ui-select__trigger {
  height: 2.875rem;
  padding: 0 1rem;
  font-size: 0.9375rem;
}

.ui-select__trigger:hover:not(:disabled) {
  border-color: var(--color-border-strong);
}

.ui-select__trigger.is-open,
.ui-select__trigger:focus-visible {
  border-color: var(--color-primary-600);
  box-shadow: 0 0 0 3px var(--color-primary-alpha-15);
}

.ui-select__trigger.is-placeholder {
  color: var(--color-text-placeholder);
  font-weight: 400;
}

.ui-field--error .ui-select__trigger {
  border-color: var(--color-danger-500);
  background: var(--color-danger-50);
}

.ui-field--disabled .ui-select__trigger {
  background: var(--color-surface-subtle);
  color: var(--color-text-muted);
  cursor: not-allowed;
}

.ui-select__value {
  flex: 1;
  min-width: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.ui-select__chevron {
  color: var(--color-text-muted);
  flex-shrink: 0;
  transition:
    transform 0.18s ease,
    color 0.16s ease;
}

.ui-select__chevron.is-rotated {
  transform: rotate(180deg);
  color: var(--color-primary-600);
}

.ui-select__menu {
  min-width: 11.5rem;
  max-height: 18rem;
  overflow-y: auto;
  padding: 0.375rem;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-lg);
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
}

.ui-select__option {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  padding: 0.5rem 0.625rem;
  border: none;
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--color-text);
  font-family: inherit;
  font-size: 0.875rem;
  font-weight: 500;
  text-align: left;
  cursor: pointer;
  transition:
    background-color 0.14s ease,
    color 0.14s ease;
}

.ui-select__option:hover:not(:disabled),
.ui-select__option.is-focused:not(:disabled) {
  background: var(--color-surface-subtle);
  color: var(--color-heading);
}

.ui-select__option.is-selected {
  background: var(--color-primary-50);
  color: var(--color-primary-700);
  font-weight: 600;
}

.ui-select__option.is-disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.ui-select__option-label {
  flex: 1;
  min-width: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.ui-select__option-check {
  color: var(--color-primary-600);
  flex-shrink: 0;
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

.ui-field__message--error {
  color: var(--color-danger-600);
}

.ui-field__hint {
  margin: 0;
  font-size: 0.75rem;
  color: var(--color-text-muted);
}
</style>

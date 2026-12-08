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
        >
          <span class="ui-select__value">
            {{ selectedOption ? selectedOption.label : placeholder || '—' }}
          </span>
          <VIcon
            :icon="APP_ICONS.CHEVRON_DOWN"
            size="1.1429rem"
            class="ui-select__chevron"
            :class="{ 'is-rotated': isOpen }"
          />
        </button>
      </template>

      <div class="ui-select__menu" role="listbox">
        <button
          v-for="opt in normalizedOptions"
          :key="String(opt.value)"
          type="button"
          role="option"
          class="ui-select__option"
          :class="{
            'is-selected': isSelected(opt.value),
            'is-disabled': opt.disabled,
          }"
          :aria-selected="isSelected(opt.value)"
          :disabled="opt.disabled"
          @click="selectOption(opt)"
        >
          <span class="ui-select__option-label">{{ opt.label }}</span>
          <VIcon
            v-if="isSelected(opt.value)"
            :icon="APP_ICONS.CHECK_CIRCLE"
            size="1.1429rem"
            class="ui-select__option-check"
          />
        </button>
      </div>
    </v-menu>

    <p v-if="error" class="ui-field__error">{{ error }}</p>
    <p v-else-if="hint" class="ui-field__hint">{{ hint }}</p>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { APP_ICONS } from '@/constants'
import VIcon from '@/views/components/VIcon/VIcon.vue'

let selectCounter = 0

const props = defineProps({
  modelValue: {
    type: [String, Number, Boolean],
    default: '',
  },
  options: {
    type: Array,
    default: () => [],
  },
  optionLabel: {
    type: String,
    default: 'label',
  },
  optionValue: {
    type: String,
    default: 'value',
  },
  label: {
    type: String,
    default: '',
  },
  placeholder: {
    type: String,
    default: '',
  },
  size: {
    type: String,
    default: 'md',
    validator: (v) => ['xs', 'sm', 'md', 'lg'].includes(v),
  },
  disabled: {
    type: Boolean,
    default: false,
  },
  required: {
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

const emit = defineEmits(['update:modelValue', 'change'])

const generatedId = `v-select-${++selectCounter}`
const selectId = computed(() => props.id || generatedId)
const isOpen = ref(false)

const normalizedOptions = computed(() =>
  props.options.map((item) => {
    if (item !== null && typeof item === 'object') {
      return {
        label: item[props.optionLabel] ?? item.title ?? String(item[props.optionValue] ?? ''),
        value: item[props.optionValue],
        disabled: Boolean(item.disabled),
      }
    }
    return {
      label: String(item),
      value: item,
      disabled: false,
    }
  })
)

const isSelected = (value) => String(value) === String(props.modelValue)

const selectedOption = computed(() =>
  normalizedOptions.value.find((opt) => isSelected(opt.value)) || null
)

const selectOption = (opt) => {
  if (opt.disabled) return
  isOpen.value = false
  emit('update:modelValue', opt.value)
  emit('change', opt.value)
}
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

.ui-select__trigger {
  width: 100%;
  display: inline-flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  border: 0.1429rem solid var(--color-slate-200);
  border-radius: var(--radius-md, 0.8571rem);
  background: var(--color-white);
  color: var(--color-slate-900);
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
  height: 2.2857rem;
  padding: 0 0.7143rem 0 0.8571rem;
  font-size: 0.8571rem;
}

.ui-field--sm .ui-select__trigger {
  height: 2.8571rem;
  padding: 0 0.8571rem 0 1rem;
  font-size: 0.9286rem;
}

.ui-field--md .ui-select__trigger {
  height: 3.4286rem;
  padding: 0 0.9286rem 0 1.0714rem;
  font-size: 1rem;
}

.ui-field--lg .ui-select__trigger {
  height: 4rem;
  padding: 0 1rem 0 1.1429rem;
  font-size: 1.0714rem;
}

.ui-select__trigger:hover:not(:disabled) {
  border-color: var(--color-primary-500);
  background: var(--color-white);
}

.ui-select__trigger.is-open,
.ui-select__trigger:focus-visible {
  border-color: var(--color-primary-500);
  background: var(--color-white);
  box-shadow: 0 0 0 0.2143rem var(--color-primary-alpha-15);
}

.ui-select__trigger.is-placeholder {
  color: var(--color-slate-400);
  font-weight: 400;
}

.ui-field--error .ui-select__trigger {
  border-color: var(--color-danger-500);
  background: var(--color-danger-50);
}

.ui-field--disabled .ui-select__trigger {
  background: var(--color-slate-100);
  border-color: var(--color-slate-200);
  color: var(--color-slate-400);
  cursor: not-allowed;
  box-shadow: none;
}

.ui-select__value {
  flex: 1;
  min-width: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.ui-select__chevron {
  color: var(--color-slate-500);
  flex-shrink: 0;
  transition: transform 0.18s ease, color 0.16s ease;
}

.ui-select__chevron.is-rotated {
  transform: rotate(180deg);
  color: var(--color-primary-600);
}

.ui-select__menu {
  min-width: 11.4286rem;
  max-height: 19rem;
  overflow-y: auto;
  padding: 0.4286rem;
  background: var(--color-white);
  border: 0.1429rem solid var(--color-slate-200);
  border-radius: var(--radius-md, 0.8571rem);
  box-shadow: var(--shadow-lg);
  display: flex;
  flex-direction: column;
  gap: 0.2143rem;
}

.ui-select__option {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.7143rem;
  padding: 0.5rem 0.7143rem;
  border: none;
  border-radius: 0.4643rem;
  background: transparent;
  color: var(--color-slate-700);
  font-family: inherit;
  font-size: 0.8929rem;
  font-weight: 500;
  text-align: left;
  cursor: pointer;
  transition: background-color 0.14s ease, color 0.14s ease;
}

.ui-select__option:hover:not(:disabled) {
  background: var(--color-slate-100);
  color: var(--color-slate-900);
}

.ui-select__option.is-selected {
  background: var(--color-primary-50);
  color: var(--color-primary-600);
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
</style>

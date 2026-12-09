<template>
  <v-dialog
    :model-value="modelValue"
    :max-width="maxWidth"
    :persistent="persistent || !closable"
    @update:model-value="handleModelUpdate"
    @keydown.esc="!persistent && closable && close()"
  >
    <div class="ui-dialog-card">
      <header v-if="title || $slots.header" class="ui-dialog-card__header">
        <slot name="header">
          <div class="ui-dialog-card__title-group">
            <div v-if="icon" class="ui-dialog-card__icon" :class="`ui-dialog-card__icon--${tone}`">
              <VIcon :icon="icon" size="1.4286rem" />
            </div>
            <div class="ui-dialog-card__heading">
              <h3 class="ui-dialog-card__title">{{ title }}</h3>
              <p v-if="subtitle" class="ui-dialog-card__subtitle">{{ subtitle }}</p>
            </div>
          </div>
        </slot>

        <VButton
          v-if="closable"
          variant="ghost"
          size="xs"
          icon-only
          :icon="APP_ICONS.CLOSE"
          :aria-label="t('common.close')"
          :title="t('common.close')"
          @click="close"
        />
      </header>

      <div class="ui-dialog-card__body" :class="{ 'ui-dialog-card__body--flush': flush }">
        <slot />
      </div>

      <footer v-if="$slots.footer" class="ui-dialog-card__footer">
        <slot name="footer" />
      </footer>
    </div>
  </v-dialog>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { APP_ICONS } from '@/constants'
import VButton from '@/views/components/VButton/VButton.vue'
import VIcon from '@/views/components/VIcon/VIcon.vue'

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false,
  },
  title: {
    type: String,
    default: '',
  },
  subtitle: {
    type: String,
    default: '',
  },
  icon: {
    type: String,
    default: '',
  },
  tone: {
    type: String,
    default: 'primary',
    validator: (v) => ['primary', 'danger', 'warning', 'info', 'success'].includes(v),
  },
  maxWidth: {
    type: String,
    default: '34rem',
  },
  persistent: {
    type: Boolean,
    default: false,
  },
  closable: {
    type: Boolean,
    default: true,
  },
  beforeClose: {
    type: Function,
    default: null,
  },
  flush: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['update:modelValue', 'close'])
const { t } = useI18n()

const close = async () => {
  if (!props.closable) return
  if (typeof props.beforeClose === 'function') {
    const canClose = await props.beforeClose()
    if (canClose === false) return
  }
  emit('update:modelValue', false)
  emit('close')
}

const handleModelUpdate = async (value) => {
  if (value === false) {
    await close()
    return
  }
  emit('update:modelValue', value)
}
</script>

<style scoped>
.ui-dialog-card {
  background: var(--color-surface);
  border-radius: 1rem;
  border: 0.0714rem solid var(--color-slate-200);
  box-shadow:
    0 1.4286rem 3.5714rem var(--color-ink-alpha-18),
    0 0.2857rem 0.8571rem var(--color-ink-alpha-08);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  max-height: calc(100dvh - 2.5rem);
  width: 100%;
}

.ui-dialog-card__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.8571rem;
  padding: 1.0714rem 1.4286rem;
  border-bottom: 0.0714rem solid var(--color-slate-100);
  flex-shrink: 0;
}

.ui-dialog-card__title-group {
  display: flex;
  align-items: center;
  gap: 0.7857rem;
  min-width: 0;
}

.ui-dialog-card__icon {
  width: 2.4286rem;
  height: 2.4286rem;
  border-radius: var(--radius-sm, 0.5714rem);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  border: 0.0714rem solid transparent;
}

.ui-dialog-card__icon--primary {
  background: var(--color-primary-50);
  border-color: var(--color-primary-100);
  color: var(--color-primary-600);
}

.ui-dialog-card__icon--danger {
  background: var(--color-danger-50);
  border-color: var(--color-danger-200);
  color: var(--color-danger-600);
}

.ui-dialog-card__icon--warning {
  background: var(--color-warning-50);
  border-color: var(--color-warning-200);
  color: var(--color-warning-700);
}

.ui-dialog-card__icon--info {
  background: var(--color-accent-50);
  border-color: var(--color-accent-200);
  color: var(--color-accent-600);
}

.ui-dialog-card__icon--success {
  background: var(--color-success-50);
  border-color: var(--color-success-200);
  color: var(--color-success-700);
}

.ui-dialog-card__heading {
  min-width: 0;
}

.ui-dialog-card__title {
  margin: 0;
  font-size: 1.0714rem;
  font-weight: 700;
  color: var(--color-slate-900);
  line-height: 1.3;
  letter-spacing: -0.01em;
  overflow-wrap: anywhere;
}

.ui-dialog-card__subtitle {
  margin: 0.1429rem 0 0;
  font-size: 0.8571rem;
  color: var(--color-slate-500);
  line-height: 1.4;
  overflow-wrap: anywhere;
}

.ui-dialog-card__body {
  padding: 1.2857rem 1.4286rem;
  overflow-y: auto;
  flex: 1;
  min-height: 0;
}

.ui-dialog-card__body--flush {
  padding: 0;
}

.ui-dialog-card__footer {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 0.5714rem;
  padding: 0.9286rem 1.4286rem;
  border-top: 0.0714rem solid var(--color-slate-100);
  background: var(--color-slate-50);
  flex-shrink: 0;
  flex-wrap: wrap;
}

@media (max-width: 22.4375rem) {
  .ui-dialog-card__header,
  .ui-dialog-card__body,
  .ui-dialog-card__footer {
    padding-left: 1rem;
    padding-right: 1rem;
  }

  .ui-dialog-card__footer {
    flex-direction: column-reverse;
    align-items: stretch;
  }
}
</style>

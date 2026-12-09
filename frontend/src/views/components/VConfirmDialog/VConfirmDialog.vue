<template>
  <VDialog
    :model-value="modelValue"
    :max-width="maxWidth"
    :persistent="persistent"
    :closable="!loading"
    @update:model-value="onVisibilityChange"
  >
    <div class="v-confirm-row">
      <div class="v-confirm-badge" :class="`v-confirm-badge--${resolvedTone}`">
        <VIcon :icon="resolvedIcon" size="1.4286rem" />
      </div>

      <div class="v-confirm-content">
        <h3 class="v-confirm-title">{{ title || t('common.confirmAction') }}</h3>
        <p class="v-confirm-message">{{ message || t('common.confirmProceed') }}</p>
      </div>

      <VButton
        v-if="!loading"
        variant="ghost"
        size="xs"
        icon-only
        :icon="APP_ICONS.CLOSE"
        :aria-label="t('common.close')"
        :title="t('common.close')"
        class="v-confirm-close"
        @click="handleCancel"
      />
    </div>

    <template #footer>
      <div class="v-confirm-actions">
        <VButton
          variant="secondary"
          size="sm"
          :disabled="loading"
          :label="cancelText || t('common.cancel')"
          @click="handleCancel"
        />
        <VButton
          :variant="confirmButtonVariant"
          size="sm"
          :loading="loading"
          :label="confirmText || t('common.confirm')"
          @click="handleConfirm"
        />
      </div>
    </template>
  </VDialog>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { APP_ICONS } from '@/constants'
import VButton from '@/views/components/VButton/VButton.vue'
import VDialog from '@/views/components/VDialog/VDialog.vue'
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
  message: {
    type: String,
    default: '',
  },
  confirmText: {
    type: String,
    default: '',
  },
  cancelText: {
    type: String,
    default: '',
  },
  variant: {
    type: String,
    default: 'primary',
    validator: (v) => ['primary', 'danger', 'error', 'warning', 'info'].includes(v),
  },
  icon: {
    type: String,
    default: '',
  },
  maxWidth: {
    type: String,
    default: '28.5714rem',
  },
  loading: {
    type: Boolean,
    default: false,
  },
  persistent: {
    type: Boolean,
    default: true,
  },
})

const emit = defineEmits(['update:modelValue', 'confirm', 'cancel'])
const { t } = useI18n()

const resolvedTone = computed(() => {
  if (props.variant === 'error' || props.variant === 'danger') return 'danger'
  if (props.variant === 'warning') return 'warning'
  if (props.variant === 'info') return 'info'
  return 'primary'
})

const confirmButtonVariant = computed(() =>
  resolvedTone.value === 'danger' ? 'danger' : 'primary',
)

const resolvedIcon = computed(() => {
  if (props.icon) return props.icon
  if (resolvedTone.value === 'danger') return APP_ICONS.DELETE
  if (resolvedTone.value === 'warning') return APP_ICONS.ALERT
  return APP_ICONS.INFO
})

const onVisibilityChange = (visible) => {
  emit('update:modelValue', visible)
  if (!visible) {
    emit('cancel')
  }
}

const handleCancel = () => {
  if (props.loading) return
  emit('update:modelValue', false)
  emit('cancel')
}

const handleConfirm = () => {
  if (props.loading) return
  emit('confirm')
}
</script>

<style scoped>
.v-confirm-row {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  position: relative;
}

.v-confirm-badge {
  width: 2.8571rem;
  height: 2.8571rem;
  border-radius: 0.7143rem;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  border: 0.0714rem solid transparent;
}

.v-confirm-badge--danger {
  background: var(--color-danger-50);
  color: var(--color-danger-600);
  border-color: var(--color-danger-200);
}

.v-confirm-badge--primary {
  background: var(--color-primary-50);
  color: var(--color-primary-600);
  border-color: var(--color-primary-100);
}

.v-confirm-badge--warning {
  background: var(--color-warning-50);
  color: var(--color-warning-700);
  border-color: var(--color-warning-200);
}

.v-confirm-badge--info {
  background: var(--color-accent-50);
  color: var(--color-accent-600);
  border-color: var(--color-accent-200);
}

.v-confirm-content {
  flex: 1;
  min-width: 0;
  padding-top: 0.0714rem;
}

.v-confirm-title {
  margin: 0 0 0.3571rem;
  font-size: 1.0714rem;
  font-weight: 700;
  color: var(--color-slate-900);
  line-height: 1.3;
  letter-spacing: -0.01em;
  overflow-wrap: anywhere;
}

.v-confirm-message {
  margin: 0;
  font-size: 0.9286rem;
  color: var(--color-slate-600);
  line-height: 1.55;
  overflow-wrap: anywhere;
}

.v-confirm-close {
  flex-shrink: 0;
  margin-top: -0.1429rem;
  margin-right: -0.2857rem;
}

.v-confirm-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 0.5714rem;
  width: 100%;
}

@media (max-width: 22.4375rem) {
  .v-confirm-row {
    gap: 0.7857rem;
  }

  .v-confirm-badge {
    width: 2.4286rem;
    height: 2.4286rem;
  }

  .v-confirm-actions {
    flex-direction: column-reverse;
    align-items: stretch;
  }
}
</style>

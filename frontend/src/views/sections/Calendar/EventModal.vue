<template>
  <VDialog
    v-model="internalDialog"
    :title="isEditMode ? t('calendar.editEvent') : t('calendar.createEvent')"
    :icon="APP_ICONS.CALENDAR"
    :persistent="submitting || deleting || isDirty"
    :closable="!(submitting || deleting)"
    :before-close="confirmCloseIfDirty"
    max-width="44rem"
    @close="onDialogClosed"
  >
    <form id="calendar-event-form" class="event-form" @submit.prevent="handleSave">
      <div v-if="validationErrors?.general" class="event-error-banner">
        {{ validationErrors.general }}
      </div>

      <VInput
        v-model="localEvent.title"
        :label="t('calendar.title')"
        :placeholder="t('calendar.title')"
        :maxlength="255"
        :error="titleError"
        required
        @update:model-value="clearFieldError('title')"
      />

      <VTextarea
        v-model="localEvent.description"
        :label="t('calendar.description')"
        :placeholder="t('calendar.description')"
        :rows="3"
        :error="descriptionError"
        @update:model-value="clearFieldError('description')"
      />

      <div class="event-type-row">
        <VSelect
          v-model="localEvent.type"
          :label="t('calendar.eventType')"
          :options="eventTypeOptions"
          :error="validationErrors?.type || ''"
          required
          @change="onEventTypeChange"
        />
        <div
          class="color-preview-circle"
          :style="{ backgroundColor: currentEventColor }"
          :title="t('calendar.colorPreview', { color: currentEventColor })"
        />
      </div>

      <div class="r-grid-2">
        <VInput
          v-model="localEvent.startTime"
          type="datetime-local"
          :label="t('calendar.startTime')"
          :error="startTimeErrorText"
          required
          @update:model-value="clearStartTimeError"
        />

        <VInput
          v-model="localEvent.endTime"
          type="datetime-local"
          :label="t('calendar.endTime')"
          :error="endTimeErrorText"
          required
          @update:model-value="clearEndTimeError"
        />
      </div>

      <div class="r-grid-2">
        <VInput
          v-model="localEvent.location"
          :label="t('calendar.location')"
          :placeholder="t('calendar.location')"
          :maxlength="255"
          :icon="APP_ICONS.LOCATION"
          :error="validationErrors?.location || ''"
          @update:model-value="clearValidationError('location')"
        />

        <VInput
          v-model="localEvent.remind"
          type="number"
          :min="0"
          :max="MAX_REMINDER_MINUTES"
          :label="t('calendar.reminderMinutes')"
          :icon="APP_ICONS.CLOCK"
          :error="remindError"
          @update:model-value="clearFieldError('remind')"
        />
      </div>
    </form>

    <template #footer>
      <div class="event-modal-actions">
        <VButton
          v-if="isEditMode"
          variant="danger-tonal"
          size="sm"
          :icon="APP_ICONS.DELETE"
          :loading="deleting"
          :disabled="submitting || deleting"
          :label="t('common.delete')"
          @click="showDeleteConfirm = true"
        />
        <div class="event-modal-actions__right">
          <VButton
            variant="secondary"
            size="sm"
            :disabled="submitting || deleting"
            :label="t('common.cancel')"
            @click="requestClose"
          />
          <VButton
            type="submit"
            form="calendar-event-form"
            variant="primary"
            size="sm"
            :loading="submitting"
            :disabled="submitting || deleting"
            :label="t('common.save')"
          />
        </div>
      </div>
    </template>
  </VDialog>

  <VConfirmDialog
    v-model="showDeleteConfirm"
    :title="t('calendar.confirm.deleteTitle')"
    :message="
      t('calendar.confirm.deleteMessage', { title: localEvent.title || t('common.untitled') })
    "
    :confirm-text="t('common.delete')"
    :cancel-text="t('common.cancel')"
    variant="danger"
    :icon="APP_ICONS.DELETE"
    @confirm="confirmDeleteEvent"
  />
</template>

<script setup>
import { ref, watch, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import {
  APP_ICONS,
  DEFAULT_EVENT_COLOR,
  DEFAULT_REMINDER_MINUTES,
  EVENT_TYPE_OPTIONS,
  MAX_REMINDER_MINUTES,
  normalizeEventTypeOption,
} from '@/constants'
import { useEventColors } from '@/composables'
import ConfirmService from '@/services/confirm.service'
import {
  addHours,
  getCurrentDatetimeLocal,
  parseToDate,
  toBackendDatetime,
  toDatetimeLocal,
} from '@/utils/timezone'
import VButton from '@/views/components/VButton/VButton.vue'
import VConfirmDialog from '@/views/components/VConfirmDialog/VConfirmDialog.vue'
import VDialog from '@/views/components/VDialog/VDialog.vue'
import VInput from '@/views/components/VInput/VInput.vue'
import VSelect from '@/views/components/VSelect/VSelect.vue'
import VTextarea from '@/views/components/VTextarea/VTextarea.vue'

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false,
  },
  eventData: {
    type: Object,
    default: null,
  },
  validationErrors: {
    type: Object,
    default: () => ({}),
  },
  submitting: {
    type: Boolean,
    default: false,
  },
  deleting: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['update:modelValue', 'save', 'delete', 'clear-validation'])
const { t } = useI18n()
const { getColorByType } = useEventColors()

const internalDialog = ref(props.modelValue)
const showDeleteConfirm = ref(false)
const localEvent = ref({})
const initialSnapshot = ref('')
const localErrors = ref({})

const isDirty = computed(() => {
  if (!internalDialog.value || !initialSnapshot.value) return false
  return JSON.stringify(localEvent.value) !== initialSnapshot.value
})

const eventTypeOptions = computed(() =>
  EVENT_TYPE_OPTIONS.map((type) => ({
    value: type,
    label: t(`calendar.types.${type}`),
  })),
)

const currentEventColor = computed(() => {
  if (!localEvent.value.type) return DEFAULT_EVENT_COLOR
  if (localEvent.value.customColor) return localEvent.value.customColor
  return getColorByType(localEvent.value.type)
})

const isEditMode = computed(() => Boolean(localEvent.value?.id))

const resolveLocalError = (descriptor) => {
  if (!descriptor) return ''
  if (typeof descriptor === 'string') return descriptor
  return t(descriptor.key, descriptor.params || {})
}

const titleError = computed(
  () => resolveLocalError(localErrors.value.title) || props.validationErrors?.title || '',
)
const descriptionError = computed(
  () =>
    resolveLocalError(localErrors.value.description) || props.validationErrors?.description || '',
)
const startTimeErrorText = computed(
  () => resolveLocalError(localErrors.value.startTime) || props.validationErrors?.startTime || '',
)
const endTimeErrorText = computed(
  () => resolveLocalError(localErrors.value.endTime) || props.validationErrors?.endTime || '',
)
const remindError = computed(
  () => resolveLocalError(localErrors.value.remind) || props.validationErrors?.remind || '',
)

const clearValidationError = (field) => emit('clear-validation', field)

const clearFieldError = (field) => {
  if (localErrors.value[field]) {
    const next = { ...localErrors.value }
    delete next[field]
    localErrors.value = next
  }
  clearValidationError(field)
}

const clearStartTimeError = () => {
  clearFieldError('startTime')
  clearFieldError('endTime')
}
const clearEndTimeError = () => clearFieldError('endTime')

const onEventTypeChange = () => {
  localEvent.value.customColor = null
  clearValidationError('type')
}

watch(
  () => props.modelValue,
  (isOpen) => {
    internalDialog.value = isOpen
    if (!isOpen) {
      showDeleteConfirm.value = false
      return
    }

    localErrors.value = {}

    if (props.eventData) {
      const normalizedType = normalizeEventTypeOption(
        props.eventData.type || props.eventData.event_type,
        EVENT_TYPE_OPTIONS[0],
      )
      if (props.eventData.id) {
        localEvent.value = {
          ...props.eventData,
          type: normalizedType,
          startTime: toDatetimeLocal(props.eventData.start),
          endTime: toDatetimeLocal(props.eventData.end),
          customColor: props.eventData.color || null,
        }
      } else {
        localEvent.value = {
          ...props.eventData,
          type: normalizedType,
          customColor: props.eventData.color || null,
        }
      }
    } else {
      const startTime = getCurrentDatetimeLocal()
      localEvent.value = {
        title: '',
        type: EVENT_TYPE_OPTIONS[0],
        location: '',
        description: '',
        startTime,
        endTime: addHours(startTime, 1),
        customColor: null,
        remind: DEFAULT_REMINDER_MINUTES,
      }
    }
    initialSnapshot.value = JSON.stringify(localEvent.value)
  },
  { immediate: true },
)

watch(internalDialog, (val) => emit('update:modelValue', val))

const handleSave = () => {
  if (props.submitting || props.deleting) return
  localErrors.value = {}
  emit('clear-validation')

  const errors = {}
  if (!String(localEvent.value.title ?? '').trim()) {
    errors.title = { key: 'calendar.validation.titleRequired' }
  }
  if (!localEvent.value.startTime) {
    errors.startTime = { key: 'calendar.validation.startTimeRequired' }
  }
  if (!localEvent.value.endTime) {
    errors.endTime = { key: 'calendar.validation.endTimeRequired' }
  }

  const nowMinute = new Date()
  nowMinute.setSeconds(0, 0)
  const startTime = parseToDate(localEvent.value.startTime)
  const endTime = parseToDate(localEvent.value.endTime)

  if (!errors.startTime && !startTime) {
    errors.startTime = { key: 'calendar.validation.startTimeRequired' }
  }
  if (!errors.endTime && !endTime) {
    errors.endTime = { key: 'calendar.validation.endTimeRequired' }
  }
  if (!errors.startTime && startTime && !isEditMode.value && startTime < nowMinute) {
    errors.startTime = { key: 'calendar.validation.startInPast' }
  }
  if (!errors.endTime && endTime && !isEditMode.value && endTime < nowMinute) {
    errors.endTime = { key: 'calendar.validation.endInPast' }
  }
  if (!errors.startTime && !errors.endTime && startTime && endTime && endTime <= startTime) {
    errors.endTime = { key: 'calendar.validation.endAfterStart' }
  }

  const remindNum = Number(localEvent.value.remind)
  if (
    localEvent.value.remind === '' ||
    localEvent.value.remind === null ||
    localEvent.value.remind === undefined
  ) {
    errors.remind = { key: 'calendar.validation.reminderRequired' }
  } else if (!Number.isInteger(remindNum) || remindNum < 0 || remindNum > MAX_REMINDER_MINUTES) {
    errors.remind = {
      key: 'calendar.validation.reminderRange',
      params: { max: MAX_REMINDER_MINUTES },
    }
  }

  if (Object.keys(errors).length > 0) {
    localErrors.value = errors
    return
  }

  emit('save', {
    ...localEvent.value,
    start: toBackendDatetime(localEvent.value.startTime),
    end: toBackendDatetime(localEvent.value.endTime),
    color: currentEventColor.value,
  })
}

const confirmCloseIfDirty = async () => {
  if (props.submitting || props.deleting) return false
  if (!isDirty.value) return true
  return ConfirmService.warning({
    title: t('common.unsavedTitle'),
    message: t('common.unsavedMessage'),
    confirmText: t('common.discardChanges'),
    cancelText: t('common.cancel'),
  })
}

const onDialogClosed = () => {
  emit('clear-validation')
}

const requestClose = async () => {
  if (!(await confirmCloseIfDirty())) return
  emit('clear-validation')
  internalDialog.value = false
}

const confirmDeleteEvent = () => {
  if (props.deleting || props.submitting) return
  showDeleteConfirm.value = false
  emit('delete', localEvent.value.id)
}
</script>

<style scoped>
.event-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.event-error-banner {
  padding: 0.7143rem 1rem;
  border-radius: var(--radius-sm, 0.5714rem);
  background: var(--color-danger-50);
  color: var(--color-danger-600);
  border: 0.0714rem solid var(--color-danger-200);
  font-size: 0.8929rem;
}

.event-type-row {
  display: flex;
  align-items: flex-end;
  gap: 0.7857rem;
}

.color-preview-circle {
  width: 2.5714rem;
  height: 2.5714rem;
  border-radius: 50%;
  border: 0.1429rem solid var(--color-slate-200);
  flex-shrink: 0;
  margin-bottom: 0.1429rem;
}

.event-modal-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.7143rem;
  width: 100%;
  flex-wrap: wrap;
}

.event-modal-actions__right {
  display: flex;
  align-items: center;
  gap: 0.5714rem;
  margin-left: auto;
}
</style>

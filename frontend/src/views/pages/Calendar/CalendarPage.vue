<template>
  <div class="calendar-main">
    <CalendarToolbar
      :total-count="visibleEventsCount"
      :selected-type="selectedTypeFilter"
      :get-color-by-type="getColorByType"
      @create="handleCreate()"
      @select-type="selectedTypeFilter = $event"
    />

    <v-progress-linear v-if="loading" indeterminate color="primary" height="2" />

    <div v-if="fetchError" class="calendar-error-banner">
      <span>{{ fetchError }}</span>
      <VButton
        variant="secondary"
        size="xs"
        :icon="APP_ICONS.REFRESH"
        :label="t('common.retry')"
        @click="loadEvents"
      />
    </div>

    <div class="sx-vue-calendar-wrapper">
      <ScheduleXCalendar :calendar-app="calendarApp" />
    </div>

    <EventModal
      v-model="showDialog"
      :event-data="editEvent"
      :validation-errors="validationErrors"
      :submitting="submitting"
      :deleting="deleting"
      @save="saveEvent"
      @delete="handleDelete"
      @clear-validation="clearValidation"
    />
  </div>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { ScheduleXCalendar } from '@schedule-x/vue'
import '@schedule-x/theme-default/dist/index.css'
import { APP_ICONS } from '@/constants'
import { useCalendarPage } from '@/modules/Calendar'
import VButton from '@/views/components/VButton/VButton.vue'
import CalendarToolbar from '@/views/sections/Calendar/CalendarToolbar.vue'
import EventModal from '@/views/sections/Calendar/EventModal.vue'

const { t } = useI18n()

const {
  calendarApp,
  loading,
  fetchError,
  selectedTypeFilter,
  visibleEventsCount,
  showDialog,
  editEvent,
  validationErrors,
  submitting,
  deleting,
  getColorByType,
  loadEvents,
  handleCreate,
  saveEvent,
  handleDelete,
  clearValidation,
} = useCalendarPage()
</script>

<style scoped>
.calendar-main {
  flex: 1;
  min-height: 0;
  margin: 0;
  padding: 0;
  height: 100%;
  width: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.calendar-error-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.625rem 1rem;
  background: var(--color-danger-50, rgba(239, 68, 68, 0.08));
  color: var(--color-danger-600, #dc2626);
  border-bottom: 1px solid var(--color-danger-200, rgba(239, 68, 68, 0.25));
  font-size: 0.875rem;
}

.sx-vue-calendar-wrapper {
  --sx-color-primary: var(--color-primary-600);
  --sx-color-on-primary: var(--color-white);
  --sx-color-primary-container: var(--color-primary-50);
  --sx-color-on-primary-container: var(--color-primary-700);
  --sx-color-surface: var(--color-surface);
  --sx-color-surface-dim: var(--color-slate-50);
  --sx-color-surface-bright: var(--color-surface);
  --sx-color-surface-container: var(--color-slate-50);
  --sx-color-surface-container-low: var(--color-slate-50);
  --sx-color-surface-container-high: var(--color-slate-100);
  --sx-color-background: var(--color-surface);
  --sx-color-on-surface: var(--color-slate-900);
  --sx-color-outline: var(--color-slate-300);
  --sx-color-outline-variant: var(--color-slate-200);
  --sx-internal-color-text: var(--color-slate-900);
  --sx-internal-color-gray-ripple-background: var(--color-slate-100);
  --sx-internal-color-light-gray: var(--color-slate-50);
  --sx-font-primary: var(--font-sans);
  flex: 1;
  min-height: 0;
  width: 100%;
  height: 100%;
  max-width: none;
  max-height: none;
  border-radius: 0;
  background: var(--color-surface);
  overflow: hidden;
  box-shadow: none;
  margin: 0;
  padding: 0;
}

.sx-vue-calendar-wrapper :deep(.sx-vue-calendar) {
  border-radius: 0;
  overflow: hidden;
  height: 100%;
  width: 100%;
  margin: 0;
  padding: 0;
}

.sx-vue-calendar-wrapper :deep(.sx-vue-calendar-month-grid-wrapper),
.sx-vue-calendar-wrapper :deep(.sx-vue-calendar-week-wrapper) {
  height: 100%;
}

@media (max-width: 48rem) {
  .sx-vue-calendar-wrapper {
    font-size: 0.8571rem;
  }

  .sx-vue-calendar-wrapper :deep(.sx__calendar-header) {
    flex-wrap: wrap !important;
    gap: 0.5rem !important;
    padding: 0.6429rem 0.7857rem !important;
  }

  .sx-vue-calendar-wrapper :deep(.sx__calendar-header-content) {
    flex-wrap: wrap !important;
    gap: 0.4286rem !important;
    max-width: 100% !important;
  }

  .sx-vue-calendar-wrapper :deep(.sx__range-heading) {
    font-size: 0.9643rem !important;
  }
}

@media (max-width: 30rem) {
  .sx-vue-calendar-wrapper :deep(.sx__calendar-header) {
    padding: 0.5714rem 0.6429rem !important;
    gap: 0.4286rem !important;
  }

  .sx-vue-calendar-wrapper :deep(.sx__calendar-header-content) {
    width: 100% !important;
    justify-content: space-between !important;
  }

  .sx-vue-calendar-wrapper :deep(.sx__date-picker-wrapper) {
    width: 100% !important;
    max-width: 100% !important;
  }

  .sx-vue-calendar-wrapper :deep(.sx__date-input-wrapper) {
    width: 100% !important;
  }

  .sx-vue-calendar-wrapper :deep(.sx__today-button) {
    padding: 0.3571rem 0.6429rem !important;
    font-size: 0.8214rem !important;
  }
}

.sx-vue-calendar-wrapper :deep(.sx__view-selection-selected-item) {
  border-radius: var(--radius-md, 0.7143rem) !important;
  border: 0.0714rem solid var(--color-slate-200) !important;
  background: var(--color-surface) !important;
  color: var(--color-slate-800) !important;
  font-weight: 600 !important;
  box-shadow: var(--shadow-xs) !important;
  transition:
    border-color 0.18s ease,
    background-color 0.18s ease !important;
}

.sx-vue-calendar-wrapper :deep(.sx__view-selection-selected-item:hover) {
  border-color: var(--color-slate-300) !important;
  background: var(--color-slate-50) !important;
}

.sx-vue-calendar-wrapper :deep(.sx__view-selection-items) {
  margin-top: 0.3571rem !important;
  padding: 0.3571rem !important;
  border-radius: var(--radius-lg, 1rem) !important;
  border: 0.0714rem solid var(--color-slate-200) !important;
  background: var(--color-surface) !important;
  box-shadow: var(--shadow-lg) !important;
  overflow: hidden !important;
}

.sx-vue-calendar-wrapper :deep(.sx__view-selection-item) {
  border-radius: var(--radius-sm, 0.5714rem) !important;
  padding: 0.5714rem 0.9286rem !important;
  font-size: 0.9286rem !important;
  font-weight: 500 !important;
  color: var(--color-slate-700) !important;
  transition:
    background-color 0.15s ease,
    color 0.15s ease !important;
}

.sx-vue-calendar-wrapper :deep(.sx__view-selection-item:hover) {
  background: var(--color-slate-100) !important;
  color: var(--color-slate-900) !important;
}

.sx-vue-calendar-wrapper :deep(.sx__view-selection-item.is-selected) {
  background: var(--color-primary-50) !important;
  color: var(--color-primary-600) !important;
  font-weight: 700 !important;
}

.sx-vue-calendar-wrapper :deep(*) {
  box-sizing: border-box;
}
</style>

<template>
  <VDialog
    :model-value="modelValue"
    :title="t('dashboard.tomorrowModal.title')"
    :icon="APP_ICONS.CALENDAR_TOMORROW"
    max-width="40rem"
    @update:model-value="$emit('update:modelValue', $event)"
  >
    <VNoData
      v-if="tomorrowEvents.length === 0"
      variant="calendar"
      compact
      :title="t('dashboard.tomorrowModal.empty')"
      :action-label="t('calendar.addEvent')"
      :action-icon="APP_ICONS.ADD"
      :action-to="ROUTES.CALENDAR"
      @action="$emit('update:modelValue', false)"
    />

    <div v-else class="events-list">
      <article v-for="event in tomorrowEvents" :key="event.id" class="event-item-modal">
        <div class="event-item-modal__icon">
          <VIcon :icon="APP_ICONS.CLOCK" size="1.3571rem" :color="BASE_COLORS.primary" />
        </div>
        <div class="event-item-modal__body">
          <div class="event-item-modal__title">{{ event.title }}</div>
          <div class="event-item-modal__meta">
            <span>{{ formatEventTime(event.start) }}</span>
            <span v-if="event.location" class="event-item-modal__location">
              <VIcon :icon="APP_ICONS.LOCATION" size="1rem" />
              <span>{{ event.location }}</span>
            </span>
          </div>
          <p v-if="event.description" class="event-item-modal__desc">{{ event.description }}</p>
        </div>
      </article>
    </div>

    <template #footer>
      <VButton
        variant="primary"
        size="sm"
        :label="t('common.close')"
        @click="$emit('update:modelValue', false)"
      />
    </template>
  </VDialog>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { APP_ICONS, BASE_COLORS, ROUTES } from '@/constants'
import VButton from '@/views/components/VButton/VButton.vue'
import VDialog from '@/views/components/VDialog/VDialog.vue'
import VIcon from '@/views/components/VIcon/VIcon.vue'
import VNoData from '@/views/components/VNoData/VNoData.vue'

defineProps({
  modelValue: {
    type: Boolean,
    default: false,
  },
  tomorrowEvents: {
    type: Array,
    default: () => [],
  },
  formatEventTime: {
    type: Function,
    required: true,
  },
})

defineEmits(['update:modelValue'])

const { t } = useI18n()
</script>

<style scoped>
.events-list {
  display: flex;
  flex-direction: column;
  gap: 0.7857rem;
}

.event-item-modal {
  display: flex;
  align-items: flex-start;
  gap: 0.8571rem;
  padding: 0.9286rem 1rem;
  border: 0.0714rem solid var(--color-slate-200);
  border-radius: var(--radius-md, 0.7857rem);
  background: var(--color-slate-50);
  transition: border-color 0.18s ease;
}

.event-item-modal:hover {
  border-color: var(--color-primary-200);
}

.event-item-modal__icon {
  width: 2.4286rem;
  height: 2.4286rem;
  border-radius: var(--radius-sm, 0.5714rem);
  background: var(--color-primary-50);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.event-item-modal__body {
  flex: 1;
  min-width: 0;
}

.event-item-modal__title {
  font-size: 1rem;
  font-weight: 700;
  color: var(--color-slate-900);
  overflow-wrap: anywhere;
}

.event-item-modal__meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.5714rem;
  margin-top: 0.2143rem;
  font-size: 0.8571rem;
  color: var(--color-slate-500);
}

.event-item-modal__location {
  display: inline-flex;
  align-items: center;
  gap: 0.2143rem;
}

.event-item-modal__desc {
  margin: 0.4286rem 0 0;
  font-size: 0.8929rem;
  color: var(--color-slate-600);
  line-height: 1.45;
  overflow-wrap: anywhere;
}
</style>

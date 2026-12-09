<template>
  <section class="calendar-section" :class="{ mobile: isMobile }">
    <div class="section-header">
      <div class="section-title-group">
        <span class="section-icon">
          <VIcon :icon="APP_ICONS.CALENDAR" size="1.2143rem" />
        </span>
        <h3>{{ t('dashboard.calendar.title') }}</h3>
      </div>

      <div class="calendar-nav">
        <button
          type="button"
          class="calendar-nav__btn"
          :aria-label="t('calendar.previousMonth', 'Previous month')"
          @click="$emit('previous-month')"
        >
          <VIcon :icon="APP_ICONS.CHEVRON_LEFT" size="1.2857rem" />
        </button>
        <span class="calendar-month">{{ currentMonthYear }}</span>
        <button
          type="button"
          class="calendar-nav__btn"
          :aria-label="t('calendar.nextMonth', 'Next month')"
          @click="$emit('next-month')"
        >
          <VIcon :icon="APP_ICONS.CHEVRON_RIGHT" size="1.2857rem" />
        </button>
      </div>
    </div>

    <div class="calendar-grid">
      <div class="calendar-weekdays">
        <div v-for="day in weekdays" :key="day" class="weekday">
          {{ isMobile ? day.substring(0, 2) : day }}
        </div>
      </div>

      <div class="calendar-days">
        <button
          v-for="date in calendarDays"
          :key="date.date"
          type="button"
          :class="[
            'calendar-day',
            {
              'other-month': !date.isCurrentMonth,
              today: date.isToday,
              selected: date.isSelected && !date.isToday,
              'has-events': date.events.length > 0,
            },
          ]"
          @click="$emit('select-date', date)"
        >
          <span class="day-number">{{ date.day }}</span>
          <div v-if="date.events.length > 0" class="event-indicators">
            <span
              v-for="event in date.events.slice(0, isMobile ? 2 : 3)"
              :key="event.id"
              :class="['event-dot', (event.type || '').toLowerCase()]"
            />
          </div>
        </button>
      </div>
    </div>

    <div class="todays-events">
      <div class="todays-events__header">
        <h4>{{ activeEventsHeading }}</h4>
        <span class="events-count-pill">{{ activeEvents.length }}</span>
      </div>

      <VNoData
        v-if="activeEvents.length === 0"
        variant="calendar"
        compact
        :title="
          isSelectedToday
            ? t('dashboard.calendar.noEventsToday')
            : t('dashboard.calendar.noEventsSelected')
        "
        :action-label="t('calendar.addEvent')"
        :action-icon="APP_ICONS.ADD"
        :action-to="ROUTES.CALENDAR"
      />

      <div v-else class="event-list">
        <div v-for="event in activeEvents" :key="event.id" class="event-item">
          <div class="event-accent" :class="(event.type || '').toLowerCase()" />
          <div class="event-time">{{ formatEventTime(event.start) }}</div>
          <div class="event-details">
            <div class="event-title">{{ event.title }}</div>
            <div v-if="event.location && !isIphone5" class="event-location">
              {{ event.location }}
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useResponsive } from '@/composables'
import { APP_ICONS, ROUTES } from '@/constants'
import VIcon from '@/views/components/VIcon/VIcon.vue'
import VNoData from '@/views/components/VNoData/VNoData.vue'

const { t } = useI18n()
const { isMobile, isIphone5 } = useResponsive()

const props = defineProps({
  currentMonthYear: {
    type: String,
    default: '',
  },
  weekdays: {
    type: Array,
    default: () => [],
  },
  calendarDays: {
    type: Array,
    default: () => [],
  },
  todaysEvents: {
    type: Array,
    default: () => [],
  },
  selectedDateEvents: {
    type: Array,
    default: null,
  },
  isSelectedToday: {
    type: Boolean,
    default: true,
  },
  selectedDateLabel: {
    type: String,
    default: '',
  },
  formatEventTime: {
    type: Function,
    required: true,
  },
})

defineEmits(['previous-month', 'next-month', 'select-date'])

const activeEvents = computed(() =>
  Array.isArray(props.selectedDateEvents) ? props.selectedDateEvents : props.todaysEvents
)

const activeEventsHeading = computed(() =>
  props.isSelectedToday || !props.selectedDateLabel
    ? t('dashboard.calendar.todaysEvents')
    : t('dashboard.calendar.selectedDateEvents', { date: props.selectedDateLabel })
)
</script>

<style scoped>
.calendar-section {
  background: var(--color-surface);
  border-radius: var(--radius-lg, 1.1429rem);
  padding: var(--card-pad, 1.4286rem);
  border: 0.0714rem solid var(--color-slate-200);
  box-shadow: var(--shadow-xs);
  min-width: 0;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.7143rem;
  margin-bottom: 1rem;
  flex-wrap: wrap;
}

.section-title-group {
  display: flex;
  align-items: center;
  gap: 0.5714rem;
}

.section-icon {
  width: 2.1429rem;
  height: 2.1429rem;
  border-radius: var(--radius-sm, 0.5714rem);
  background: var(--color-primary-50);
  color: var(--color-primary-600);
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.section-header h3 {
  font-size: var(--fs-lg, 1.1429rem);
  font-weight: 700;
  color: var(--color-slate-900);
  margin: 0;
}

.calendar-nav {
  display: flex;
  align-items: center;
  gap: 0.4286rem;
}

.calendar-nav__btn {
  width: 2rem;
  height: 2rem;
  border-radius: 50%;
  border: 0.0714rem solid var(--color-slate-200);
  background: var(--color-surface);
  color: var(--color-slate-600);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.18s ease;
}

.calendar-nav__btn:hover {
  background: var(--color-primary-50);
  color: var(--color-primary-600);
  border-color: var(--color-primary-200);
}

.calendar-month {
  font-size: 0.9643rem;
  font-weight: 600;
  color: var(--color-slate-900);
  min-width: 7.5rem;
  text-align: center;
}

.calendar-grid {
  margin-top: 0.5714rem;
}

.calendar-weekdays {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  margin-bottom: 0.3571rem;
}

.weekday {
  text-align: center;
  font-size: 0.7857rem;
  font-weight: 600;
  color: var(--color-slate-500);
  padding: 0.3571rem 0.1429rem;
}

.calendar-days {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: 0.3571rem;
  padding: 0.2857rem 0;
}

.calendar-day {
  background: transparent;
  height: 2.5rem;
  width: 2.5rem;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s ease;
  position: relative;
  padding: 0.1429rem;
  border-radius: 50%;
  border: 0.1071rem solid transparent;
  color: var(--color-slate-800);
}

.calendar-day:hover {
  background: var(--color-slate-100);
}

.calendar-day.selected {
  background: var(--color-primary-50);
  border-color: var(--color-primary-500);
  color: var(--color-primary-600);
  font-weight: 700;
}

.calendar-day.today {
  background: var(--color-primary-600);
  color: var(--color-white);
  font-weight: 700;
  border-color: var(--color-primary-600);
  box-shadow: 0 0.2143rem 0.7143rem var(--color-primary-alpha-28);
}

.calendar-day.today:hover {
  background: var(--color-primary-700);
}

.calendar-day.other-month {
  color: var(--color-slate-400);
  opacity: 0.55;
}

.day-number {
  font-size: 0.8571rem;
  font-weight: 600;
  line-height: 1;
}

.event-indicators {
  display: flex;
  gap: 0.1429rem;
  position: absolute;
  bottom: 0.2143rem;
}

.event-dot {
  width: 0.25rem;
  height: 0.25rem;
  border-radius: 50%;
  background: var(--color-accent-500);
}

.event-dot.meeting {
  background: var(--color-primary-600);
}

.event-dot.exam,
.event-dot.deadline {
  background: var(--color-danger-500);
}

.event-dot.presentation,
.event-dot.workshop {
  background: var(--color-warning-500);
}

.calendar-day.today .event-dot {
  background: var(--color-surface-alpha-92);
}

.todays-events {
  margin-top: 1.1429rem;
  padding-top: 1.1429rem;
  border-top: 0.0714rem solid var(--color-slate-200);
}

.todays-events__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5714rem;
  margin-bottom: 0.8571rem;
}

.todays-events h4 {
  font-size: 1rem;
  font-weight: 700;
  color: var(--color-slate-900);
  margin: 0;
}

.events-count-pill {
  min-width: 1.5714rem;
  height: 1.5714rem;
  padding: 0 0.4286rem;
  border-radius: var(--radius-pill, 71.3571rem);
  background: var(--color-primary-50);
  color: var(--color-primary-600);
  font-size: 0.7857rem;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.no-events {
  color: var(--color-slate-500);
  font-size: 0.9286rem;
  text-align: center;
  padding: 1rem 0.5714rem;
  background: var(--color-slate-50);
  border-radius: var(--radius-md, 0.7143rem);
}

.event-list {
  display: flex;
  flex-direction: column;
  gap: 0.5714rem;
}

.event-item {
  display: flex;
  align-items: center;
  gap: 0.7143rem;
  padding: 0.7143rem 0.8571rem;
  background: var(--color-slate-50);
  border: 0.0714rem solid var(--color-slate-200);
  border-radius: var(--radius-md, 0.7143rem);
  min-width: 0;
}

.event-accent {
  width: 0.2857rem;
  align-self: stretch;
  border-radius: var(--radius-pill, 71.3571rem);
  background: var(--color-primary-500);
  flex-shrink: 0;
}

.event-accent.exam,
.event-accent.deadline {
  background: var(--color-danger);
}

.event-accent.presentation,
.event-accent.workshop {
  background: var(--color-warning);
}

.event-time {
  font-size: 0.8214rem;
  color: var(--color-primary-600);
  background: var(--color-primary-50);
  padding: 0.2143rem 0.5rem;
  border-radius: var(--radius-sm, 0.4286rem);
  font-weight: 600;
  white-space: nowrap;
  flex-shrink: 0;
}

.event-details {
  flex: 1;
  min-width: 0;
}

.event-title {
  font-size: 0.9286rem;
  font-weight: 600;
  color: var(--color-slate-900);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.event-location {
  font-size: 0.8214rem;
  color: var(--color-slate-500);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  margin-top: 0.1429rem;
}

@media (max-width: 48rem) {
  .calendar-days {
    gap: 0.2143rem;
  }

  .calendar-day {
    height: 2.2857rem;
    width: 2.2857rem;
  }
}

@media (max-width: 22.4375rem) {
  .calendar-month {
    min-width: 6.2857rem;
    font-size: 0.8571rem;
  }

  .calendar-days {
    gap: 0.1429rem;
  }

  .calendar-day {
    height: 1.9286rem;
    width: 1.9286rem;
  }

  .day-number {
    font-size: 0.7857rem;
  }

  .event-dot {
    width: 0.1786rem;
    height: 0.1786rem;
  }
}
</style>

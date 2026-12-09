<template>
  <section class="calendar-toolbar">
    <div class="calendar-toolbar__top">
      <div class="calendar-toolbar__title-group">
        <div class="calendar-toolbar__icon">
          <VIcon :icon="APP_ICONS.CALENDAR" size="1.4286rem" />
        </div>
        <div class="calendar-toolbar__text">
          <div class="calendar-toolbar__heading-row">
            <h2>{{ t('routes.calendar') }}</h2>
            <span class="calendar-count-badge">
              {{ t('calendar.eventsCount', { count: totalCount }) }}
            </span>
          </div>
          <p class="calendar-toolbar__subtitle">{{ t('calendar.toolbarSubtitle') }}</p>
        </div>
      </div>

      <VButton
        variant="primary"
        size="sm"
        :icon="APP_ICONS.ADD"
        :label="t('calendar.addEvent')"
        class="calendar-add-btn"
        @click="$emit('create')"
      />
    </div>

    <div class="calendar-toolbar__filters" role="tablist" :aria-label="t('calendar.eventType')">
      <button
        type="button"
        role="tab"
        :aria-selected="selectedType === 'all'"
        class="type-chip"
        :class="{ 'is-active': selectedType === 'all' }"
        @click="$emit('select-type', 'all')"
      >
        <span>{{ t('calendar.allTypes') }}</span>
      </button>

      <button
        v-for="type in EVENT_TYPE_OPTIONS"
        :key="type"
        type="button"
        role="tab"
        :aria-selected="selectedType === type"
        class="type-chip"
        :class="{ 'is-active': selectedType === type }"
        @click="$emit('select-type', type)"
      >
        <span class="type-chip__dot" :style="{ backgroundColor: getColorByType(type) }" />
        <span>{{ t(`calendar.types.${type}`) }}</span>
      </button>
    </div>
  </section>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { APP_ICONS, EVENT_TYPE_OPTIONS } from '@/constants'
import VButton from '@/views/components/VButton/VButton.vue'
import VIcon from '@/views/components/VIcon/VIcon.vue'

defineProps({
  totalCount: {
    type: Number,
    default: 0,
  },
  selectedType: {
    type: String,
    default: 'all',
  },
  getColorByType: {
    type: Function,
    required: true,
  },
})

defineEmits(['create', 'select-type'])

const { t } = useI18n()
</script>

<style scoped>
.calendar-toolbar {
  background: var(--color-surface);
  border-bottom: 0.0714rem solid var(--color-slate-200);
  padding: 0.9286rem var(--page-pad-x, 1.5rem);
  display: flex;
  flex-direction: column;
  gap: 0.7857rem;
  flex-shrink: 0;
}

.calendar-toolbar__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.8571rem;
  flex-wrap: wrap;
}

.calendar-toolbar__title-group {
  display: flex;
  align-items: center;
  gap: 0.7857rem;
  min-width: 0;
}

.calendar-toolbar__icon {
  width: 2.7143rem;
  height: 2.7143rem;
  border-radius: var(--radius-md, 0.7143rem);
  background: var(--color-primary-50);
  color: var(--color-primary-600);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.calendar-toolbar__text {
  min-width: 0;
}

.calendar-toolbar__heading-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.calendar-toolbar__heading-row h2 {
  margin: 0;
  font-size: var(--fs-lg, 1.2143rem);
  font-weight: 700;
  color: var(--color-slate-900);
}

.calendar-count-badge {
  padding: 0.1429rem 0.5714rem;
  border-radius: var(--radius-pill, 71.3571rem);
  background: var(--color-primary-50);
  color: var(--color-primary-600);
  font-size: 0.7857rem;
  font-weight: 700;
}

.calendar-toolbar__subtitle {
  margin: 0.1429rem 0 0;
  font-size: 0.8571rem;
  color: var(--color-slate-500);
}

.calendar-add-btn {
  flex-shrink: 0;
}

.calendar-toolbar__filters {
  display: flex;
  align-items: center;
  gap: 0.4286rem;
  overflow-x: auto;
  padding-bottom: 0.1429rem;
  scrollbar-width: none;
}

.calendar-toolbar__filters::-webkit-scrollbar {
  display: none;
}

.type-chip {
  display: inline-flex;
  align-items: center;
  gap: 0.3571rem;
  padding: 0.3571rem 0.7857rem;
  border-radius: var(--radius-pill, 71.3571rem);
  border: 0.0714rem solid var(--color-slate-200);
  background: var(--color-slate-50);
  color: var(--color-slate-700);
  font-size: 0.8214rem;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
  flex-shrink: 0;
  transition: all 0.16s ease;
}

.type-chip:hover {
  background: var(--color-slate-100);
}

.type-chip.is-active {
  background: var(--color-primary-600);
  border-color: var(--color-primary-600);
  color: var(--color-white);
}

.type-chip__dot {
  width: 0.5rem;
  height: 0.5rem;
  border-radius: 50%;
  flex-shrink: 0;
}

.type-chip.is-active .type-chip__dot {
  box-shadow: 0 0 0 0.0714rem var(--color-white);
}

@media (max-width: 47.9375rem) {
  .calendar-toolbar {
    padding: 0.7857rem var(--page-pad-x, 1rem);
  }

  .calendar-toolbar__subtitle {
    display: none;
  }

  .calendar-add-btn {
    width: 100%;
  }
}

@media (max-width: 22.4375rem) {
  .calendar-toolbar__icon {
    width: 2.2857rem;
    height: 2.2857rem;
  }

  .type-chip {
    padding: 0.2857rem 0.6429rem;
    font-size: 0.7857rem;
  }
}
</style>

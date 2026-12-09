<template>
  <main class="main-content">
    <div class="home-dashboard-page">
      <DashboardHeroBanner :username="username" />

      <div v-if="dashboardError" class="dashboard-error-banner">
        <span>{{ dashboardError }}</span>
        <VButton
          variant="secondary"
          size="xs"
          :icon="APP_ICONS.REFRESH"
          :label="t('common.retry')"
          @click="loadDashboardData"
        />
      </div>

      <VLoadingState v-if="loading && !hasLoaded" :message="t('common.loading')" />

      <template v-else>
        <StatsGrid :stats="stats" @show-tomorrow-events="showTomorrowEventsModal = true" />

        <div class="content-grid">
          <section class="activity-section">
            <div class="section-header">
              <div class="section-title-group">
                <span class="section-icon">
                  <VIcon :icon="APP_ICONS.TRENDING_UP" size="1.2143rem" />
                </span>
                <h3>{{ t('dashboard.activityOverview') }}</h3>
              </div>
              <div
                class="segmented-control"
                role="tablist"
                :aria-label="t('dashboard.activityOverview')"
              >
                <button
                  v-for="opt in timeFilterOptions"
                  :key="opt.value"
                  type="button"
                  role="tab"
                  class="segmented-control__item"
                  :class="{ 'is-active': timeFilter === opt.value }"
                  :aria-selected="timeFilter === opt.value"
                  @click="timeFilter = opt.value"
                >
                  {{ opt.label }}
                </button>
              </div>
            </div>
            <div class="chart-container">
              <DocumentUploadChart :documents="documents" :time-filter="timeFilter" />
            </div>
          </section>

          <DashboardCalendar
            :current-month-year="currentMonthYear"
            :weekdays="weekdays"
            :calendar-days="calendarDays"
            :todays-events="todaysEvents"
            :selected-date-events="selectedDateEvents"
            :is-selected-today="isSelectedToday"
            :selected-date-label="selectedDateLabel"
            :format-event-time="formatEventTime"
            @previous-month="previousMonth"
            @next-month="nextMonth"
            @select-date="selectDate"
          />
        </div>

        <RecentActivities
          :recent-activities="recentActivities"
          :get-type-color="getTypeColor"
          :get-status-color="getStatusColor"
          :get-priority-color="getPriorityColor"
        />
      </template>
    </div>

    <TomorrowEventsModal
      v-model="showTomorrowEventsModal"
      :tomorrow-events="tomorrowEvents"
      :format-event-time="formatEventTime"
    />
  </main>
</template>

<script setup>
import { computed, onMounted, onBeforeUnmount, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { APP_ICONS, UI_TIMING } from '@/constants'
import { useDashboard } from '@/modules/Dashboard'
import VButton from '@/views/components/VButton/VButton.vue'
import VIcon from '@/views/components/VIcon/VIcon.vue'
import VLoadingState from '@/views/components/VLoadingState/VLoadingState.vue'
import DashboardCalendar from '@/views/sections/Dashboard/DashboardCalendar.vue'
import DashboardHeroBanner from '@/views/sections/Dashboard/DashboardHeroBanner.vue'
import DocumentUploadChart from '@/views/sections/Dashboard/DocumentUploadChart.vue'
import RecentActivities from '@/views/sections/Dashboard/RecentActivities.vue'
import StatsGrid from '@/views/sections/Dashboard/StatsGrid.vue'
import TomorrowEventsModal from '@/views/sections/Dashboard/TomorrowEventsModal.vue'

const { t } = useI18n()

const timeFilterOptions = computed(() => [
  { value: 'daily', label: t('dashboard.daily') },
  { value: 'weekly', label: t('dashboard.weekly') },
  { value: 'monthly', label: t('dashboard.monthly') },
])

const {
  showTomorrowEventsModal,
  loading,
  hasLoaded,
  dashboardError,
  username,
  weekdays,
  currentMonthYear,
  calendarDays,
  todaysEvents,
  selectedDateEvents,
  isSelectedToday,
  selectedDateLabel,
  stats,
  recentActivities,
  documents,
  tomorrowEvents,
  timeFilter,
  formatEventTime,
  previousMonth,
  nextMonth,
  selectDate,
  getTypeColor,
  getStatusColor,
  getPriorityColor,
  refreshChartAndCalendar,
  loadDashboardData,
  initDashboard,
} = useDashboard()

let refreshTimer = null
let isUnmounted = false

const scheduleRefresh = (delay = UI_TIMING.CHART_REFRESH_MS) => {
  if (isUnmounted) return
  if (refreshTimer !== null) clearTimeout(refreshTimer)
  refreshTimer = setTimeout(() => {
    refreshTimer = null
    if (!isUnmounted) {
      refreshChartAndCalendar()
    }
  }, delay)
}

watch(timeFilter, () => scheduleRefresh(UI_TIMING.CHART_REFRESH_MS))

onMounted(async () => {
  isUnmounted = false
  await initDashboard()
  if (!isUnmounted) {
    scheduleRefresh(UI_TIMING.DASHBOARD_REVEAL_MS)
  }
})

onBeforeUnmount(() => {
  isUnmounted = true
  if (refreshTimer !== null) {
    clearTimeout(refreshTimer)
    refreshTimer = null
  }
})
</script>

<style scoped>
.main-content {
  flex: 1;
  padding: var(--page-pad-y, 1.5rem) var(--page-pad-x, 2rem);
  overflow-y: auto;
  overflow-x: hidden;
  background-color: var(--color-bg);
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
}

.home-dashboard-page {
  width: 100%;
  max-width: 100%;
  overflow-x: hidden;
  position: relative;
  box-sizing: border-box;
}

.dashboard-error-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.75rem 1rem;
  margin-bottom: var(--section-gap, 1.25rem);
  border-radius: var(--radius-md, 0.75rem);
  background: var(--color-danger-50, rgba(239, 68, 68, 0.08));
  color: var(--color-danger-600, #dc2626);
  border: 1px solid var(--color-danger-200, rgba(239, 68, 68, 0.25));
  font-size: 0.875rem;
}

.content-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.8fr) minmax(0, 1fr);
  gap: var(--grid-gap, 1.2857rem);
  margin-bottom: var(--section-gap, 1.5rem);
  width: 100%;
  max-width: 100%;
}

.activity-section {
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
  gap: 0.8571rem;
  margin-bottom: 1.1429rem;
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

.segmented-control {
  display: inline-flex;
  align-items: center;
  gap: 0.1429rem;
  padding: 0.2143rem;
  background: var(--color-slate-100);
  border: 0.0714rem solid var(--color-slate-200);
  border-radius: var(--radius-sm, 0.5714rem);
  max-width: 100%;
}

.segmented-control__item {
  border: none;
  background: transparent;
  color: var(--color-slate-600);
  font-family: inherit;
  font-size: 0.8571rem;
  font-weight: 600;
  padding: 0.3929rem 0.8571rem;
  border-radius: 0.4286rem;
  cursor: pointer;
  white-space: nowrap;
  transition:
    background-color 0.16s ease,
    color 0.16s ease,
    box-shadow 0.16s ease;
}

.segmented-control__item:hover:not(.is-active) {
  color: var(--color-slate-900);
}

.segmented-control__item.is-active {
  background: var(--color-surface);
  color: var(--color-primary-600);
  box-shadow: var(--shadow-xs);
}

.chart-container {
  width: 100%;
  min-width: 0;
}

@media (max-width: 75rem) {
  .content-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 48rem) {
  .section-header {
    flex-direction: column;
    align-items: stretch;
  }

  .segmented-control {
    width: 100%;
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

  .segmented-control__item {
    padding: 0.4286rem 0.3571rem;
    font-size: 0.8214rem;
    text-align: center;
    overflow: hidden;
    text-overflow: ellipsis;
  }
}

@media (max-width: 22.4375rem) {
  .segmented-control__item {
    padding: 0.3571rem 0.2143rem;
    font-size: 0.7857rem;
  }
}
</style>

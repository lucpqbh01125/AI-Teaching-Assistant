<template>
  <main class="main-content">
    <div class="dashboard">
      <VPageBanner
        :title="t('chart.bannerTitle')"
        :subtitle="t('chart.bannerSubtitle')"
        :icon="APP_ICONS.CHART"
        tone="indigo"
      />

      <div class="chart-kpi-strip r-grid-4">
        <VStatCard
          :label="t('chart.kpiTotalEvents')"
          :value="loading || eventsError ? '—' : eventsData.length"
          :icon="APP_ICONS.CALENDAR"
          tone="blue"
        />
        <VStatCard
          :label="t('chart.kpiUpcomingEvents')"
          :value="loading || eventsError ? '—' : upcomingEventsCount"
          :icon="APP_ICONS.TRENDING_UP"
          tone="purple"
        />
        <VStatCard
          :label="t('chart.kpiResponseRate')"
          :value="loading || responseError ? '—' : `${responseRatePercent}%`"
          :icon="APP_ICONS.MESSAGE_REPLY"
          tone="green"
          :progress="loading || responseError ? 0 : responseRatePercent"
        />
        <VStatCard
          :label="t('chart.kpiTotalDocs')"
          :value="loading || documentsError ? '—' : activeDocumentsCount"
          :icon="APP_ICONS.DOCUMENTS"
          tone="amber"
        />
      </div>

      <div class="charts-grid">
        <div class="top-row">
          <div class="chart-card chart-events">
            <div class="chart-card-header">
              <div class="chart-title-section">
                <h3 class="chart-card-title">
                  <VIcon :icon="APP_ICONS.CALENDAR" size="1.2857rem" />
                  {{ t('chart.events') }}
                </h3>
              </div>
              <div class="events-controls">
                <div class="filter-controls">
                  <VSelect
                    v-model="eventsTimeType"
                    size="sm"
                    :options="timeTypeOptions"
                    class="chart-select-sm"
                    @change="onEventsTimeTypeChange"
                  />

                  <VSelect
                    v-model="eventsSelectedPeriod"
                    size="sm"
                    :options="eventsAvailablePeriods"
                    class="chart-select-md"
                  />
                </div>
              </div>
            </div>
            <div
              class="chart-wrapper"
              :class="{ 'chart-wrapper--empty': loading || eventsError || !hasEventsChartData }"
            >
              <VLoadingState v-if="loading" :message="t('chart.loadingEvents')" />
              <VNoData
                v-else-if="eventsError"
                variant="chart"
                compact
                :title="eventsError"
                :action-label="t('common.retry')"
                :action-icon="APP_ICONS.REFRESH"
                @action="refreshData"
              />
              <Bar
                v-else-if="hasEventsChartData"
                :data="eventsChartData"
                :options="eventsChartOptionsWithHandler"
              />
              <VNoData
                v-else
                variant="chart"
                compact
                :action-label="t('calendar.addEvent')"
                :action-icon="APP_ICONS.ADD"
                :action-to="ROUTES.CALENDAR"
              />
            </div>
          </div>

          <div class="chart-card chart-response">
            <div class="chart-card-header">
              <h3 class="chart-card-title">
                <VIcon :icon="APP_ICONS.MESSAGE_REPLY" size="1.2857rem" />
                {{ t('chart.response') }}
              </h3>
            </div>
            <div
              class="chart-wrapper"
              :class="{ 'chart-wrapper--empty': loading || responseError || !hasResponseChartData }"
            >
              <VLoadingState v-if="loading" :message="t('chart.loadingResponse')" />
              <VNoData
                v-else-if="responseError"
                variant="notifications"
                compact
                :title="responseError"
                :action-label="t('common.retry')"
                :action-icon="APP_ICONS.REFRESH"
                @action="refreshData"
              />
              <Doughnut
                v-else-if="hasResponseChartData"
                :data="localizedResponseChartData"
                :options="responseChartOptions"
              />
              <VNoData v-else variant="notifications" compact />
            </div>
          </div>
        </div>

        <div class="bottom-row">
          <div class="chart-card chart-documents">
            <div class="chart-card-header">
              <h3 class="chart-card-title">
                <VIcon :icon="APP_ICONS.DOCUMENTS" size="1.2857rem" />
                {{ t('chart.documents') }}
              </h3>
              <div class="documents-controls">
                <div class="filter-controls">
                  <VSelect
                    v-model="documentsTimeType"
                    size="sm"
                    :options="timeTypeOptions"
                    class="chart-select-sm"
                    @change="onDocumentsTimeTypeChange"
                  />

                  <VSelect
                    v-model="selectedPeriod"
                    size="sm"
                    :options="availablePeriods"
                    class="chart-select-md"
                  />
                </div>
              </div>
            </div>
            <div
              class="chart-wrapper chart-wrapper--tall"
              :class="{
                'chart-wrapper--empty': loading || documentsError || !hasDocumentsChartData,
              }"
            >
              <VLoadingState v-if="loading" :message="t('chart.loadingDocuments')" />
              <VNoData
                v-else-if="documentsError"
                variant="documents"
                compact
                :title="documentsError"
                :action-label="t('common.retry')"
                :action-icon="APP_ICONS.REFRESH"
                @action="refreshData"
              />
              <Line
                v-else-if="hasDocumentsChartData"
                :data="documentsChartData"
                :options="documentsChartOptions"
              />
              <VNoData
                v-else
                variant="documents"
                compact
                :action-label="t('dashboard.heroQuickUpload')"
                :action-icon="APP_ICONS.CLOUD_UPLOAD"
                :action-to="ROUTES.DOCUMENTS"
              />
            </div>
          </div>

          <ActiveDocumentStats
            :document-stats="documentStats"
            :loading="loading"
            :error="documentsError"
            @retry="refreshData"
          />
        </div>
      </div>
    </div>
  </main>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { Bar, Doughnut, Line } from 'vue-chartjs'
import { APP_ICONS, ROUTES } from '@/constants'
import { useChartPage } from '@/modules/Chart'
import VIcon from '@/views/components/VIcon/VIcon.vue'
import VLoadingState from '@/views/components/VLoadingState/VLoadingState.vue'
import VNoData from '@/views/components/VNoData/VNoData.vue'
import VPageBanner from '@/views/components/VPageBanner/VPageBanner.vue'
import VSelect from '@/views/components/VSelect/VSelect.vue'
import VStatCard from '@/views/components/VStatCard/VStatCard.vue'
import ActiveDocumentStats from '@/views/sections/Chart/ActiveDocumentStats.vue'

const { t } = useI18n()

const {
  loading,
  eventsError,
  documentsError,
  responseError,
  eventsData,
  activeDocumentsCount,
  documentsTimeType,
  selectedPeriod,
  eventsTimeType,
  eventsSelectedPeriod,
  timeTypeOptions,
  upcomingEventsCount,
  responseRatePercent,
  availablePeriods,
  eventsAvailablePeriods,
  eventsChartData,
  localizedResponseChartData,
  documentsChartData,
  hasEventsChartData,
  hasResponseChartData,
  hasDocumentsChartData,
  documentStats,
  eventsChartOptionsWithHandler,
  documentsChartOptions,
  responseChartOptions,
  refreshData,
  onEventsTimeTypeChange,
  onDocumentsTimeTypeChange,
} = useChartPage()
</script>

<style scoped>
.main-content {
  flex: 1;
  padding: var(--page-pad-y, 1.5rem) var(--page-pad-x, 2rem);
  overflow-y: auto;
  overflow-x: hidden;
  background-color: var(--color-bg);
  width: 100%;
  box-sizing: border-box;
}

.chart-kpi-strip {
  margin-bottom: var(--section-gap, 1.5rem);
}

.charts-grid {
  display: flex;
  flex-direction: column;
  gap: var(--section-gap, 1.5rem);
  width: 100%;
  max-width: 100%;
}

.top-row {
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr);
  gap: var(--grid-gap, 1.4286rem);
}

.bottom-row {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(0, 1fr);
  gap: var(--grid-gap, 1.4286rem);
}

.chart-card {
  background: var(--color-surface);
  border-radius: var(--radius-lg, 1.1429rem);
  box-shadow: var(--shadow-xs);
  overflow: hidden;
  transition:
    transform 0.22s ease,
    box-shadow 0.22s ease;
  border: 0.0714rem solid var(--color-slate-200);
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.chart-card:hover {
  transform: translateY(-0.0714rem);
  box-shadow: var(--shadow-md);
}

.chart-card-header {
  padding: 1rem 1.2857rem;
  background: var(--color-slate-50);
  border-bottom: 0.0714rem solid var(--color-slate-200);
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-shrink: 0;
  gap: 0.8571rem;
  flex-wrap: wrap;
}

.chart-card-title {
  margin: 0;
  font-size: 1.0714rem;
  font-weight: 700;
  color: var(--color-slate-900);
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.chart-wrapper {
  flex: 1;
  padding: 1rem;
  position: relative;
  height: 20rem;
  min-width: 0;
}

.chart-wrapper--tall {
  height: 22.8571rem;
}

.chart-wrapper--empty {
  height: auto !important;
  min-height: 17.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
}

.chart-response .chart-wrapper {
  display: flex;
  align-items: center;
  justify-content: center;
}

.events-controls,
.documents-controls {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 0.5714rem;
  flex-wrap: wrap;
}

.filter-controls {
  display: flex;
  align-items: center;
  gap: 0.5714rem;
  flex-wrap: wrap;
}

.chart-select-sm {
  width: 6.4286rem;
}

.chart-select-md {
  width: 9.2857rem;
}

@media (max-width: 64rem) {
  .top-row,
  .bottom-row {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 48rem) {
  .chart-card-header {
    flex-direction: column;
    align-items: stretch;
  }

  .events-controls,
  .documents-controls {
    justify-content: flex-start;
  }

  .filter-controls {
    width: 100%;
  }

  .chart-select-sm,
  .chart-select-md {
    flex: 1 1 0;
    width: auto;
    min-width: 0;
  }

  .chart-wrapper,
  .chart-wrapper--tall {
    height: 17.8571rem;
  }

  .chart-wrapper--empty {
    min-height: 15.5rem;
  }
}

@media (max-width: 22.4375rem) {
  .chart-card-header {
    padding: 0.7857rem 0.8571rem;
  }

  .chart-wrapper,
  .chart-wrapper--tall {
    height: 15.5rem;
    padding: 0.6429rem;
  }

  .chart-wrapper--empty {
    min-height: 14rem;
  }
}
</style>

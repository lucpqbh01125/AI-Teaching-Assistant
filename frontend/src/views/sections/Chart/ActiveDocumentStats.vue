<template>
  <section class="stats-panel">
    <div class="stats-header">
      <h3 class="stats-title">{{ t('chart.activeDocument') }}</h3>
      <p class="stats-subtitle">
        {{ t('chart.averageDocument', { percent: clampedAverage }) }}
      </p>
    </div>

    <VLoadingState v-if="loading" :message="t('chart.loadingDocuments')" />

    <VNoData
      v-else-if="error"
      variant="documents"
      compact
      :title="t('errors.unexpected')"
      :description="error"
      :action-label="t('common.retry')"
      :action-icon="APP_ICONS.REFRESH"
      @action="$emit('retry')"
    />

    <VNoData
      v-else-if="!documentStats.total"
      variant="documents"
      compact
      :action-label="t('dashboard.heroQuickUpload')"
      :action-icon="APP_ICONS.CLOUD_UPLOAD"
      :action-to="ROUTES.DOCUMENTS"
    />

    <template v-else>
      <div class="gauge-wrapper">
        <svg viewBox="0 0 120 120" class="gauge-svg" aria-hidden="true">
          <circle cx="60" cy="60" r="46" class="gauge-track" />
          <circle
            cx="60"
            cy="60"
            r="46"
            class="gauge-progress"
            :stroke-dasharray="CIRCUMFERENCE"
            :stroke-dashoffset="strokeDashoffset"
          />
        </svg>
        <div class="gauge-center">
          <span class="gauge-value">{{ clampedAverage }}%</span>
          <span class="gauge-label">{{ t('chart.ready') }}</span>
        </div>
      </div>

      <div class="stats-content">
        <div class="stat-row">
          <div class="stat-row__head">
            <span class="stat-label">{{ t('chart.upload') }}</span>
            <span class="stat-value">{{ clampedUpload }}%</span>
          </div>
          <div class="stat-bar">
            <div class="stat-progress upload" :style="{ width: `${clampedUpload}%` }" />
          </div>
        </div>

        <div class="stat-row">
          <div class="stat-row__head">
            <span class="stat-label">{{ t('chart.ready') }}</span>
            <span class="stat-value">{{ clampedReady }}%</span>
          </div>
          <div class="stat-bar">
            <div class="stat-progress ready" :style="{ width: `${clampedReady}%` }" />
          </div>
        </div>

        <div class="stat-row">
          <div class="stat-row__head">
            <span class="stat-label">{{ t('chart.delete') }}</span>
            <span class="stat-value">{{ clampedDelete }}%</span>
          </div>
          <div class="stat-bar">
            <div class="stat-progress delete" :style="{ width: `${clampedDelete}%` }" />
          </div>
        </div>
      </div>
    </template>
  </section>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { APP_ICONS, ROUTES } from '@/constants'
import VLoadingState from '@/views/components/VLoadingState/VLoadingState.vue'
import VNoData from '@/views/components/VNoData/VNoData.vue'

const CIRCUMFERENCE = 2 * Math.PI * 46

const props = defineProps({
  documentStats: {
    type: Object,
    required: true,
  },
  loading: {
    type: Boolean,
    default: false,
  },
  error: {
    type: String,
    default: '',
  },
})

defineEmits(['retry'])

const { t } = useI18n()

const clampPercent = (val) => Math.max(0, Math.min(100, Number(val ?? 0) || 0))

const clampedAverage = computed(() => clampPercent(props.documentStats?.averagePercentage))
const clampedUpload = computed(() => clampPercent(props.documentStats?.uploadPercentage))
const clampedReady = computed(() => clampPercent(props.documentStats?.readyPercentage))
const clampedDelete = computed(() => clampPercent(props.documentStats?.deletePercentage))

const strokeDashoffset = computed(
  () => CIRCUMFERENCE - (clampedAverage.value / 100) * CIRCUMFERENCE,
)
</script>

<style scoped>
.stats-panel {
  background: var(--color-surface);
  border-radius: var(--radius-lg, 1.1429rem);
  box-shadow: var(--shadow-xs);
  border: 0.0714rem solid var(--color-slate-200);
  padding: var(--card-pad, 1.4286rem);
  display: flex;
  flex-direction: column;
  gap: 1.2857rem;
}

.stats-header {
  display: flex;
  flex-direction: column;
  gap: 0.2857rem;
}

.stats-title {
  font-size: 1.1429rem;
  font-weight: 700;
  color: var(--color-slate-900);
  margin: 0;
}

.stats-subtitle {
  font-size: 0.8571rem;
  color: var(--color-slate-500);
  margin: 0;
}

.gauge-wrapper {
  position: relative;
  width: 9.2857rem;
  height: 9.2857rem;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: center;
}

.gauge-svg {
  width: 100%;
  height: 100%;
  transform: rotate(-90deg);
}

.gauge-track {
  fill: none;
  stroke: var(--color-slate-100);
  stroke-width: 10;
}

.gauge-progress {
  fill: none;
  stroke: var(--color-primary-600);
  stroke-width: 10;
  stroke-linecap: round;
  transition: stroke-dashoffset 0.5s ease;
}

.gauge-center {
  position: absolute;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
}

.gauge-value {
  font-size: 1.5714rem;
  font-weight: 700;
  color: var(--color-slate-900);
  line-height: 1.1;
}

.gauge-label {
  font-size: 0.7857rem;
  font-weight: 600;
  color: var(--color-slate-500);
  text-transform: uppercase;
  letter-spacing: 0.04em;
  margin-top: 0.1429rem;
}

.stats-content {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.stat-row {
  display: flex;
  flex-direction: column;
  gap: 0.3571rem;
}

.stat-row__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5714rem;
}

.stat-label {
  font-size: 0.8929rem;
  font-weight: 600;
  color: var(--color-slate-700);
}

.stat-value {
  font-size: 0.8571rem;
  font-weight: 700;
  color: var(--color-slate-800);
}

.stat-bar {
  width: 100%;
  height: 0.5714rem;
  background: var(--color-slate-100);
  border-radius: var(--radius-pill, 71.3571rem);
  overflow: hidden;
}

.stat-progress {
  height: 100%;
  border-radius: var(--radius-pill, 71.3571rem);
  transition: width 0.35s ease;
}

.stat-progress.upload {
  background: linear-gradient(90deg, var(--color-primary-600), var(--color-primary-400));
}

.stat-progress.ready {
  background: linear-gradient(90deg, var(--color-success-700), var(--color-success-500));
}

.stat-progress.delete {
  background: linear-gradient(90deg, var(--color-danger-600), var(--color-danger-400));
}
</style>

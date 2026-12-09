<template>
  <div class="chart-container" :class="{ mobile: screenSize.isMobile }">
    <Line
      v-if="hasUploadData"
      ref="chartRef"
      :data="chartData"
      :options="chartOptions"
      :height="screenSize.isMobile ? 250 : 300"
    />
    <VNoData
      v-else
      variant="chart"
      compact
      :action-label="t('dashboard.heroQuickUpload')"
      :action-icon="APP_ICONS.CLOUD_UPLOAD"
      :action-to="ROUTES.DOCUMENTS"
    />
  </div>
</template>

<script setup>
import { computed, ref, watch, nextTick } from 'vue'
import { useI18n } from 'vue-i18n'
import { Chart as ChartJS, Filler } from 'chart.js'
import { Line } from 'vue-chartjs'
import '@/modules/Chart/chartConfig'
import { APP_ICONS, BASE_COLORS, CHART_COLORS, ROUTES } from '@/constants'
import { useResponsive } from '@/composables'
import { toLocalDateString } from '@/utils/date'
import { parseToDate } from '@/utils/timezone'
import VNoData from '@/views/components/VNoData/VNoData.vue'

ChartJS.register(Filler)

const props = defineProps({
  documents: {
    type: Array,
    default: () => [],
  },
  timeFilter: {
    type: String,
    default: 'weekly',
  },
})

const { t } = useI18n()
const { isMobile } = useResponsive()
const screenSize = computed(() => ({ isMobile: isMobile.value }))
const chartRef = ref(null)

const DAY_KEYS = ['sun', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat']
const MONTH_KEYS = [
  'jan',
  'feb',
  'mar',
  'apr',
  'may',
  'jun',
  'jul',
  'aug',
  'sep',
  'oct',
  'nov',
  'dec',
]

watch(
  () => screenSize.value.isMobile,
  async () => {
    await nextTick()
    chartRef.value?.chart?.resize()
  },
)

const chartData = computed(() => {
  const safeDocs = Array.isArray(props.documents) ? props.documents : []
  const now = new Date()
  const labels = []
  const data = []

  if (props.timeFilter === 'daily') {
    const countsByDay = new Map()
    for (const doc of safeDocs) {
      const key = toLocalDateString(doc.created_at)
      if (key) countsByDay.set(key, (countsByDay.get(key) || 0) + 1)
    }

    for (let i = 6; i >= 0; i -= 1) {
      const date = new Date(now)
      date.setDate(date.getDate() - i)
      labels.push(t(`dashboard.uploadChart.days.${DAY_KEYS[date.getDay()]}`))
      data.push(countsByDay.get(toLocalDateString(date)) || 0)
    }
  } else if (props.timeFilter === 'weekly') {
    for (let i = 3; i >= 0; i -= 1) {
      const weekEnd = new Date(now)
      weekEnd.setDate(weekEnd.getDate() - i * 7)
      const weekStart = new Date(weekEnd)
      weekStart.setDate(weekStart.getDate() - 6)

      const startStr = toLocalDateString(weekStart)
      const endStr = toLocalDateString(weekEnd)
      labels.push(t('dashboard.uploadChart.weekLabel', { num: 4 - i }))

      const count = safeDocs.filter((doc) => {
        const docStr = toLocalDateString(doc.created_at)
        return Boolean(docStr) && docStr >= startStr && docStr <= endStr
      }).length
      data.push(count)
    }
  } else {
    for (let i = 5; i >= 0; i -= 1) {
      const monthStart = new Date(now.getFullYear(), now.getMonth() - i, 1, 0, 0, 0, 0)
      const monthEnd = new Date(now.getFullYear(), now.getMonth() - i + 1, 0, 23, 59, 59, 999)
      labels.push(t(`dashboard.uploadChart.months.${MONTH_KEYS[monthStart.getMonth()]}`))

      const count = safeDocs.filter((doc) => {
        if (!doc.created_at) return false
        const docDate = parseToDate(doc.created_at)
        return Boolean(docDate) && docDate >= monthStart && docDate <= monthEnd
      }).length
      data.push(count)
    }
  }

  return {
    labels,
    datasets: [
      {
        label: t('dashboard.uploadChart.documentsUploaded'),
        data,
        borderColor: CHART_COLORS.uploadLine,
        backgroundColor: CHART_COLORS.uploadFill,
        borderWidth: 3,
        fill: true,
        tension: 0.4,
        pointBackgroundColor: CHART_COLORS.uploadLine,
        pointBorderColor: BASE_COLORS.white,
        pointBorderWidth: 2,
        pointRadius: 6,
        pointHoverRadius: 8,
        pointHoverBackgroundColor: CHART_COLORS.uploadPointHover,
        pointHoverBorderColor: BASE_COLORS.white,
        pointHoverBorderWidth: 3,
      },
    ],
  }
})

const hasUploadData = computed(() =>
  Boolean(chartData.value?.datasets?.[0]?.data?.some((value) => Number(value) > 0)),
)

const chartOptions = computed(() => ({
  responsive: true,
  maintainAspectRatio: false,
  animation: {
    duration: screenSize.value.isMobile ? 300 : 750,
    easing: 'easeInOutQuart',
  },
  plugins: {
    legend: { display: false },
    tooltip: {
      backgroundColor: CHART_COLORS.tooltipBg,
      titleColor: CHART_COLORS.tooltipText,
      bodyColor: CHART_COLORS.tooltipText,
      borderColor: CHART_COLORS.uploadLine,
      borderWidth: 1,
      cornerRadius: 8,
      displayColors: false,
      callbacks: {
        title: (context) => `${context[0].label}`,
        label: (context) => {
          const count = context.parsed.y
          return count === 1
            ? t('dashboard.uploadChart.tooltipSingle', { count })
            : t('dashboard.uploadChart.tooltipPlural', { count })
        },
      },
    },
  },
  scales: {
    x: {
      grid: { display: false },
      border: { display: false },
      ticks: {
        color: CHART_COLORS.tickText,
        font: { size: screenSize.value.isMobile ? 10 : 12, weight: '500' },
        maxRotation: screenSize.value.isMobile ? 45 : 0,
        minRotation: screenSize.value.isMobile ? 45 : 0,
      },
    },
    y: {
      beginAtZero: true,
      grid: { color: CHART_COLORS.gridLineSoft, borderDash: [5, 5] },
      border: { display: false },
      ticks: {
        color: CHART_COLORS.tickText,
        font: { size: screenSize.value.isMobile ? 10 : 12, weight: '500' },
        callback: (value) => (Number.isInteger(value) ? value : ''),
      },
    },
  },
  elements: {
    point: {
      hoverBackgroundColor: CHART_COLORS.uploadPointHover,
      radius: screenSize.value.isMobile ? 4 : 6,
      hoverRadius: screenSize.value.isMobile ? 6 : 8,
    },
  },
  interaction: { intersect: false, mode: 'index' },
}))
</script>

<style scoped>
.chart-container {
  position: relative;
  width: 100%;
  height: 21.4286rem;
  transition: height 0.3s ease;
}

.chart-container.mobile {
  height: 17.8571rem;
}

@media (max-width: 64rem) {
  .chart-container {
    height: 17.8571rem !important;
    padding: 0.5rem;
  }
}

@media (max-width: 48rem) {
  .chart-container {
    height: 15.7143rem !important;
    padding: 0.25rem;
  }
}

@media (max-width: 30rem) {
  .chart-container {
    height: 14.2857rem !important;
    padding: 0.125rem;
  }
}
</style>

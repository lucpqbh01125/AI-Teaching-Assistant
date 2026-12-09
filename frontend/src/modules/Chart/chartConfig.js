import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
} from 'chart.js'
import { CHART_COLORS } from '@/constants'
import { getAppIntlLocale, translate } from '@/plugins/i18n'

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
)

const DAY_KEYS = ['sun', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat']

function safePercentage(value, total) {
  if (!total || total <= 0) return 0
  return Math.round((value / total) * 100)
}

function parseLocalIsoDate(label) {
  if (typeof label === 'string') {
    const match = label.match(/^(\d{4})-(\d{2})-(\d{2})$/)
    if (match) {
      return new Date(Number(match[1]), Number(match[2]) - 1, Number(match[3]))
    }
  }
  return new Date(label)
}

export const eventsChartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  aspectRatio: 4,
  interaction: {
    mode: 'index',
    intersect: false,
  },
  plugins: {
    legend: {
      position: 'top',
      labels: {
        usePointStyle: true,
        padding: 15,
        font: { size: 11 },
        generateLabels(chart) {
          return chart.data.datasets.map((dataset, i) => ({
            text: dataset.label,
            fillStyle: dataset.backgroundColor,
            strokeStyle: dataset.backgroundColor,
            lineWidth: 0,
            pointStyle: 'rect',
            hidden: dataset.hidden,
            datasetIndex: i,
          }))
        },
      },
      onClick(_e, legendItem) {
        const index = legendItem.datasetIndex
        const chart = this.chart
        const meta = chart.getDatasetMeta(index)
        meta.hidden = meta.hidden === null ? !chart.data.datasets[index].hidden : null
        chart.update()
      },
    },
    tooltip: {
      backgroundColor: CHART_COLORS.tooltipBg,
      titleColor: CHART_COLORS.tooltipText,
      bodyColor: CHART_COLORS.tooltipText,
      borderColor: CHART_COLORS.tooltipBorder,
      borderWidth: 1,
      callbacks: {
        title(context) {
          const date = parseLocalIsoDate(context[0].label)
          if (Number.isNaN(date.getTime())) return context[0].label
          return date.toLocaleDateString(getAppIntlLocale(), {
            weekday: 'long',
            year: 'numeric',
            month: 'long',
            day: 'numeric',
          })
        },
        label(context) {
          return `${context.dataset.label}: ${translate('chart.datasets.eventsUnit', {
            count: context.parsed.y,
          })}`
        },
      },
    },
  },
  scales: {
    x: {
      stacked: true,
      grid: { display: false },
      ticks: {
        color: CHART_COLORS.tickText,
        callback(value) {
          const rawLabel = this.getLabelForValue(value)
          const date = parseLocalIsoDate(rawLabel)
          if (Number.isNaN(date.getTime())) return rawLabel
          const dayLabel = translate(`dashboard.uploadChart.days.${DAY_KEYS[date.getDay()]}`)
          return `${dayLabel} ${date.getDate()}`
        },
        maxRotation: 45,
        minRotation: 0,
      },
    },
    y: {
      stacked: true,
      beginAtZero: true,
      grid: { color: CHART_COLORS.gridLineSoft },
      border: { display: false },
      ticks: {
        color: CHART_COLORS.tickText,
        stepSize: 1,
        callback(value) {
          return translate('chart.datasets.eventsUnit', { count: value })
        },
      },
    },
  },
}

export const responseChartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: 'right',
      align: 'center',
      labels: {
        usePointStyle: true,
        padding: 20,
        font: { size: 12 },
        generateLabels(chart) {
          const data = chart.data
          if (!data.labels?.length || !data.datasets?.length) return []
          const dataset = data.datasets[0]
          const total = dataset.data.reduce((sum, val) => sum + val, 0)
          return data.labels.map((label, i) => ({
            text: `${label} ${safePercentage(dataset.data[i], total)}%`,
            fillStyle: dataset.backgroundColor[i],
            strokeStyle: dataset.backgroundColor[i],
            lineWidth: 0,
            pointStyle: 'circle',
          }))
        },
      },
    },
    tooltip: {
      backgroundColor: CHART_COLORS.tooltipBg,
      titleColor: CHART_COLORS.tooltipText,
      bodyColor: CHART_COLORS.tooltipText,
      borderColor: CHART_COLORS.tooltipBorder,
      borderWidth: 1,
      callbacks: {
        label(context) {
          const total = context.dataset.data.reduce((sum, val) => sum + val, 0)
          const percentage = safePercentage(context.parsed, total)
          return `${context.label}: ${context.parsed} (${percentage}%)`
        },
      },
    },
  },
  cutout: '50%',
  radius: '90%',
  elements: {
    arc: {
      borderWidth: 3,
      borderColor: CHART_COLORS.arcBorder,
    },
  },
}

export const documentsChartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: 'top',
      labels: {
        usePointStyle: true,
        padding: 15,
        font: { size: 12 },
        generateLabels(chart) {
          return chart.data.datasets.map((dataset) => ({
            text: dataset.label,
            fillStyle: dataset.borderColor,
            strokeStyle: dataset.borderColor,
            lineWidth: 0,
            pointStyle: 'circle',
          }))
        },
      },
    },
    tooltip: {
      mode: 'index',
      intersect: false,
      backgroundColor: CHART_COLORS.tooltipBg,
      titleColor: CHART_COLORS.tooltipText,
      bodyColor: CHART_COLORS.tooltipText,
      borderColor: CHART_COLORS.tooltipBorder,
      borderWidth: 1,
    },
  },
  scales: {
    x: {
      grid: { display: false },
      border: { display: false },
      ticks: { color: CHART_COLORS.tickText, font: { size: 11 } },
    },
    y: {
      beginAtZero: true,
      border: { display: false },
      ticks: { color: CHART_COLORS.tickText, stepSize: 1, font: { size: 11 } },
      grid: { color: CHART_COLORS.gridLineSoft },
    },
  },
  interaction: {
    mode: 'nearest',
    axis: 'x',
    intersect: false,
  },
}

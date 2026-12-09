import {
  getDocumentCounts,
  getEventsSelectedPeriodDates,
  getSelectedPeriodDates,
} from './chartUtils'
import { NotificationApi } from '@/api'
import { CHART_COLORS } from '@/constants'
import { getAppIntlLocale, translate } from '@/plugins/i18n'
import { toLocalDateString } from '@/utils/date'
import { createInvalidResponseError, parseStrictNonNegativeNumber } from '@/utils/list'
import { parseToDate } from '@/utils/timezone'

const DAY_KEYS = ['sun', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat']

function countCalendarDaysInclusive(startDate, endDate) {
  const startUtc = Date.UTC(startDate.getFullYear(), startDate.getMonth(), startDate.getDate())
  const endUtc = Date.UTC(endDate.getFullYear(), endDate.getMonth(), endDate.getDate())
  return Math.max(1, Math.round((endUtc - startUtc) / (1000 * 60 * 60 * 24)) + 1)
}

function iteratePeriodDays(startDate, totalDays) {
  const days = []
  for (let i = 0; i < totalDays; i += 1) {
    const d = new Date(startDate)
    d.setDate(startDate.getDate() + i)
    days.push(d)
  }
  return days
}

export function generateEventsChartData(
  eventsData,
  eventsTimeType,
  availablePeriods,
  selectedPeriod,
  visibleDatasets,
) {
  const safeEvents = Array.isArray(eventsData) ? eventsData : []
  const now = new Date()
  const { startDate, endDate } = getEventsSelectedPeriodDates(
    availablePeriods,
    selectedPeriod,
    eventsTimeType,
  )

  const totalDays = eventsTimeType === 'week' ? 7 : countCalendarDaysInclusive(startDate, endDate)

  const buckets = new Map()
  for (const event of safeEvents) {
    const dayKey = toLocalDateString(event.start_time)
    if (!dayKey) continue
    if (!buckets.has(dayKey)) buckets.set(dayKey, { occurred: 0, upcoming: 0 })
    const eventDate = parseToDate(event.start_time)
    if (eventDate && eventDate < now) {
      buckets.get(dayKey).occurred += 1
    } else {
      buckets.get(dayKey).upcoming += 1
    }
  }

  const labels = []
  const occurredData = []
  const upcomingData = []

  for (const day of iteratePeriodDays(startDate, totalDays)) {
    const dayStr = toLocalDateString(day)
    labels.push(dayStr)
    const entry = buckets.get(dayStr) || { occurred: 0, upcoming: 0 }
    occurredData.push(entry.occurred)
    upcomingData.push(entry.upcoming)
  }

  return {
    labels,
    datasets: [
      {
        label: translate('chart.datasets.actualResults'),
        data: occurredData,
        backgroundColor: CHART_COLORS.eventsOccurred,
        borderColor: CHART_COLORS.eventsOccurred,
        borderWidth: 1,
        hidden: !visibleDatasets.occurred,
      },
      {
        label: translate('chart.datasets.predictedResults'),
        data: upcomingData,
        backgroundColor: CHART_COLORS.eventsUpcoming,
        borderColor: CHART_COLORS.eventsUpcoming,
        borderWidth: 1,
        hidden: !visibleDatasets.upcoming,
      },
    ],
  }
}

function buildResponseDataset(counts) {
  return {
    labels: [
      translate('chart.datasets.responded'),
      translate('chart.datasets.pending'),
      translate('chart.datasets.read'),
    ],
    datasets: [
      {
        data: counts,
        backgroundColor: [...CHART_COLORS.responseSeries],
        borderWidth: 2,
        hoverBackgroundColor: [...CHART_COLORS.responseSeriesHover],
        spacing: 8,
        hoverOffset: 15,
      },
    ],
  }
}

export async function generateResponseChartData({ signal } = {}) {
  const stats = await NotificationApi.getStats({ signal, silentError: true })
  if (!stats || typeof stats !== 'object' || Array.isArray(stats)) {
    throw createInvalidResponseError('Invalid notification stats response')
  }
  const responded = parseStrictNonNegativeNumber(stats.responded_count ?? 0)
  const pending = parseStrictNonNegativeNumber(stats.pending_respond_count ?? 0)
  const read = parseStrictNonNegativeNumber(stats.event_read_count ?? 0)
  if (responded === null || pending === null || read === null) {
    throw createInvalidResponseError('Invalid numeric count in notification stats')
  }
  return buildResponseDataset([responded, pending, read])
}

export function generateDocumentsChartData(
  documentsData,
  documentsTimeType,
  availablePeriods,
  selectedPeriod,
) {
  const safeDocs = Array.isArray(documentsData) ? documentsData : []
  const { startDate, endDate } = getSelectedPeriodDates(
    availablePeriods,
    selectedPeriod,
    documentsTimeType,
  )

  const totalDays =
    documentsTimeType === 'week' ? 7 : countCalendarDaysInclusive(startDate, endDate)

  const docsByDay = new Map()
  for (const doc of safeDocs) {
    const dayKey = toLocalDateString(doc.created_at)
    if (!dayKey) continue
    if (!docsByDay.has(dayKey)) docsByDay.set(dayKey, [])
    docsByDay.get(dayKey).push(doc)
  }

  const labels = []
  const uploadData = []
  const readyData = []
  const deleteData = []
  const intlLocale = getAppIntlLocale()

  for (const currentDay of iteratePeriodDays(startDate, totalDays)) {
    const label =
      documentsTimeType === 'week'
        ? `${translate(`dashboard.uploadChart.days.${DAY_KEYS[currentDay.getDay()]}`)} ${currentDay.getDate()}`
        : currentDay.toLocaleDateString(intlLocale, { month: 'short', day: 'numeric' })
    labels.push(label)

    const counts = getDocumentCounts(docsByDay.get(toLocalDateString(currentDay)) || [])
    uploadData.push(counts.uploaded)
    readyData.push(counts.ready)
    deleteData.push(counts.deleted)
  }

  const pointRadius = documentsTimeType === 'week' ? 4 : 2
  const pointHoverRadius = documentsTimeType === 'week' ? 6 : 4

  return {
    labels,
    datasets: [
      {
        label: translate('chart.datasets.uploaded'),
        data: uploadData,
        borderColor: CHART_COLORS.documentsUploaded,
        tension: 0,
        fill: false,
        pointRadius,
        pointHoverRadius,
        borderWidth: 3,
      },
      {
        label: translate('chart.datasets.ready'),
        data: readyData,
        borderColor: CHART_COLORS.documentsReady,
        tension: 0,
        fill: false,
        pointRadius,
        pointHoverRadius,
        borderWidth: 3,
      },
      {
        label: translate('chart.datasets.deleted'),
        data: deleteData,
        borderColor: CHART_COLORS.documentsDeleted,
        tension: 0,
        fill: false,
        pointRadius,
        pointHoverRadius,
        borderWidth: 3,
      },
    ],
  }
}

export function calculateDocumentStats(documentsData, availablePeriods, selectedPeriod, timeType) {
  const safeDocs = Array.isArray(documentsData) ? documentsData : []
  if (safeDocs.length === 0) {
    return {
      total: 0,
      uploadPercentage: 0,
      readyPercentage: 0,
      deletePercentage: 0,
      averagePercentage: 0,
    }
  }

  const { startDate, endDate } = getSelectedPeriodDates(availablePeriods, selectedPeriod, timeType)
  const filteredDocs = safeDocs.filter((doc) => {
    const docDate = parseToDate(doc.created_at)
    return Boolean(docDate) && docDate >= startDate && docDate <= endDate
  })

  if (filteredDocs.length === 0) {
    return {
      total: 0,
      uploadPercentage: 0,
      readyPercentage: 0,
      deletePercentage: 0,
      averagePercentage: 0,
    }
  }

  const counts = getDocumentCounts(filteredDocs)
  const totalCount = filteredDocs.length
  const activeCount = counts.uploaded + counts.ready
  const uploadPercentage = Math.round((counts.uploaded / totalCount) * 100)
  const readyPercentage = activeCount > 0 ? Math.round((counts.ready / activeCount) * 100) : 0
  const deletePercentage = Math.round((counts.deleted / totalCount) * 100)
  const averagePercentage = readyPercentage

  return {
    total: totalCount,
    uploadPercentage,
    readyPercentage,
    deletePercentage,
    averagePercentage,
  }
}

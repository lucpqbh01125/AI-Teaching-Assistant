import { DELETED_DOCUMENT_STATUSES, DOCUMENT_STATUS } from '@/constants'
import { getAppIntlLocale, translate } from '@/plugins/i18n'

export function getDocumentCounts(docs) {
  const safeDocs = Array.isArray(docs) ? docs : []
  return {
    uploaded: safeDocs.filter((doc) => doc.status === DOCUMENT_STATUS.UPLOADED).length,
    ready: safeDocs.filter(
      (doc) =>
        doc.status === DOCUMENT_STATUS.READY ||
        doc.status === DOCUMENT_STATUS.COMPLETED ||
        doc.status === DOCUMENT_STATUS.PROCESSED
    ).length,
    deleted: safeDocs.filter(
      (doc) => DELETED_DOCUMENT_STATUSES.includes(doc.status) || doc.is_deleted === true
    ).length,
  }
}

function getWeekStartDate(referenceDate, weekOffset, weekStartsOn = 0) {
  const start = new Date(referenceDate)
  const day = start.getDay()
  const diffToStart = weekStartsOn === 1 ? (day === 0 ? 6 : day - 1) : day
  start.setDate(start.getDate() - diffToStart - weekOffset * 7)
  start.setHours(0, 0, 0, 0)
  return start
}

function buildPeriods(timeType, weekStartsOn = 0) {
  const today = new Date()
  const intlLocale = getAppIntlLocale()

  if (timeType === 'week') {
    const weeks = []
    for (let i = 0; i < 8; i += 1) {
      const weekStart = getWeekStartDate(today, i, weekStartsOn)
      const weekEnd = new Date(weekStart)
      weekEnd.setDate(weekStart.getDate() + 6)
      weekEnd.setHours(23, 59, 59, 999)

      const month = weekStart.toLocaleDateString(intlLocale, { month: 'short' })
      weeks.push({
        value: `week-${i}`,
        label:
          i === 0
            ? translate('chart.thisWeek')
            : i === 1
              ? translate('chart.lastWeek')
              : `${month} ${weekStart.getDate()}-${weekEnd.getDate()}`,
        startDate: weekStart,
        endDate: weekEnd,
      })
    }
    return weeks
  }

  const months = []
  for (let i = 0; i < 12; i += 1) {
    const monthStart = new Date(today.getFullYear(), today.getMonth() - i, 1, 0, 0, 0, 0)
    const monthEnd = new Date(today.getFullYear(), today.getMonth() - i + 1, 0, 23, 59, 59, 999)
    const monthName = monthStart.toLocaleDateString(intlLocale, {
      month: 'long',
      year: 'numeric',
    })

    months.push({
      value: `month-${i}`,
      label:
        i === 0
          ? translate('chart.thisMonth')
          : i === 1
            ? translate('chart.lastMonth')
            : monthName,
      startDate: monthStart,
      endDate: monthEnd,
    })
  }
  return months
}

function resolvePeriodDates(availablePeriods, selectedPeriod, timeType, weekStartsOn = 0) {
  const period = Array.isArray(availablePeriods)
    ? availablePeriods.find((p) => p.value === selectedPeriod)
    : null
  if (period) {
    return { startDate: period.startDate, endDate: period.endDate }
  }

  const today = new Date()
  if (timeType === 'week') {
    const startDate = getWeekStartDate(today, 0, weekStartsOn)
    const endDate = new Date(startDate)
    endDate.setDate(startDate.getDate() + 6)
    endDate.setHours(23, 59, 59, 999)
    return { startDate, endDate }
  }

  return {
    startDate: new Date(today.getFullYear(), today.getMonth(), 1, 0, 0, 0, 0),
    endDate: new Date(today.getFullYear(), today.getMonth() + 1, 0, 23, 59, 59, 999),
  }
}

export const generatePeriods = (timeType) => buildPeriods(timeType, 0)
export const generateEventsPeriods = (timeType) => buildPeriods(timeType, 1)

export const getSelectedPeriodDates = (availablePeriods, selectedPeriod, timeType) =>
  resolvePeriodDates(availablePeriods, selectedPeriod, timeType, 0)

export const getEventsSelectedPeriodDates = (availablePeriods, selectedPeriod, timeType) =>
  resolvePeriodDates(availablePeriods, selectedPeriod, timeType, 1)

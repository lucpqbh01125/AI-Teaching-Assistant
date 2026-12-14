import { computed, ref } from 'vue'
import { DashboardApi, DocumentApi, NotificationApi } from '@/api'
import { useNowTick } from '@/composables/useNowTick'
import {
  ACTIVE_DOCUMENT_STATUSES,
  ACTIVITY_PRIORITY,
  ACTIVITY_STATUS,
  DOCUMENT_STATUS,
  DOCUMENT_UI_LIMITS,
} from '@/constants'
import { getAppIntlLocale, translate } from '@/plugins/i18n'
import { formatTimeAgo, toLocalDateString } from '@/utils/date'
import { isCanceledError } from '@/utils/error'
import {
  buildListParams,
  createInvalidResponseError,
  normalizeListResponse,
  parseStrictNonNegativeNumber,
} from '@/utils/list'
import { logger } from '@/utils/logger'
import { parseToDate } from '@/utils/timezone'

function createDefaultStats() {
  return {
    documents: 0,
    questionsAnswered: 0,
    announcements: 0,
    readCount: 0,
    scheduledToday: 0,
    announcementMessage: translate('dashboard.stats.noUpcomingEvents'),
    documentGrowth: 0,
    thisWeekDocs: 0,
    lastWeekDocs: 0,
  }
}

function buildAnnouncementMessage(tomorrowList) {
  if (tomorrowList.length === 0) {
    return translate('dashboard.stats.noEventsTomorrow')
  }
  if (tomorrowList.length === 1) {
    const event = tomorrowList[0]
    const parsedStart = parseToDate(event.start)
    const time = parsedStart
      ? parsedStart.toLocaleTimeString(getAppIntlLocale(), {
          hour: '2-digit',
          minute: '2-digit',
          hour12: false,
        })
      : '—'
    return translate('dashboard.stats.tomorrowSingleEvent', {
      title: event.title,
      time,
    })
  }
  return translate('dashboard.stats.tomorrowMultipleEvents', {
    count: tomorrowList.length,
  })
}

export function useStats() {
  const { nowTick } = useNowTick()
  const rawStats = ref(createDefaultStats())
  const recentActivitiesRaw = ref([])
  const documents = ref([])
  const notificationCount = ref(0)
  const tomorrowEvents = ref([])
  const statsError = ref(null)

  const stats = computed(() => ({
    ...rawStats.value,
    announcementMessage: buildAnnouncementMessage(tomorrowEvents.value),
  }))

  const recentActivities = computed(() => {
    const now = nowTick.value
    return recentActivitiesRaw.value.map((item) => ({
      ...item,
      timeAgo: formatTimeAgo(item.created_at, now),
    }))
  })

  const fetchStats = async (events = [], { signal } = {}) => {
    const safeEvents = Array.isArray(events) ? events : []
    statsError.value = null

    try {
      const [docsRes, apiStatsRes, notifStatsRes] = await Promise.allSettled([
        DocumentApi.getList(buildListParams({ folder_id: 'all' }), { signal, silentError: true }),
        DashboardApi.getOverview({ signal, silentError: true }),
        NotificationApi.getStats({ signal, silentError: true }),
      ])

      if (signal?.aborted) {
        return
      }

      let firstError = null
      let rawItems = []
      if (docsRes.status === 'fulfilled') {
        try {
          rawItems = normalizeListResponse(docsRes.value).items
        } catch (err) {
          firstError = firstError || err
        }
      } else if (!isCanceledError(docsRes.reason)) {
        firstError = firstError || docsRes.reason
      }

      let apiStats = null
      if (apiStatsRes.status === 'fulfilled') {
        if (
          apiStatsRes.value &&
          typeof apiStatsRes.value === 'object' &&
          !Array.isArray(apiStatsRes.value)
        ) {
          apiStats = apiStatsRes.value
        } else {
          firstError =
            firstError || createInvalidResponseError('Invalid dashboard overview payload')
        }
      } else if (!isCanceledError(apiStatsRes.reason)) {
        firstError = firstError || apiStatsRes.reason
      }

      let notifStats = null
      if (notifStatsRes.status === 'fulfilled') {
        if (
          notifStatsRes.value &&
          typeof notifStatsRes.value === 'object' &&
          !Array.isArray(notifStatsRes.value)
        ) {
          notifStats = notifStatsRes.value
        } else {
          firstError =
            firstError || createInvalidResponseError('Invalid notification stats payload')
        }
      } else if (!isCanceledError(notifStatsRes.reason)) {
        firstError = firstError || notifStatsRes.reason
      }

      if (firstError) {
        statsError.value = firstError
        logger.error('useStats', 'Failed to fetch one or more dashboard stats blocks', firstError)
      }

      const activeDocuments = rawItems.filter((doc) =>
        ACTIVE_DOCUMENT_STATUSES.includes(doc.status),
      )
      documents.value = activeDocuments

      const now = Date.now()
      const msPerDay = 1000 * 60 * 60 * 24
      const thisWeekDocs = activeDocuments.filter((doc) => {
        const created = parseToDate(doc.created_at)
        if (!created) return false
        const diffDays = (now - created.getTime()) / msPerDay
        return diffDays >= 0 && diffDays <= 7
      })
      const lastWeekDocs = activeDocuments.filter((doc) => {
        const created = parseToDate(doc.created_at)
        if (!created) return false
        const diffDays = (now - created.getTime()) / msPerDay
        return diffDays > 7 && diffDays <= 14
      })

      const documentGrowth =
        lastWeekDocs.length === 0
          ? thisWeekDocs.length > 0
            ? 100
            : 0
          : Math.round(((thisWeekDocs.length - lastWeekDocs.length) / lastWeekDocs.length) * 100)

      notificationCount.value = thisWeekDocs.length

      const today = new Date()
      const todayStr = toLocalDateString(today)
      const tomorrow = new Date(today)
      tomorrow.setDate(today.getDate() + 1)
      const tomorrowStr = toLocalDateString(tomorrow)

      const tomorrowList = safeEvents.filter((e) => toLocalDateString(e.start) === tomorrowStr)
      tomorrowEvents.value = tomorrowList

      const localTodayCount = safeEvents.filter(
        (e) => toLocalDateString(e.start) === todayStr,
      ).length
      const respondCount = parseStrictNonNegativeNumber(notifStats?.responded_count) ?? 0
      const eventReadCount = parseStrictNonNegativeNumber(notifStats?.event_read_count) ?? 0
      const apiDocuments = parseStrictNonNegativeNumber(apiStats?.documents)
      const apiEventsToday = parseStrictNonNegativeNumber(apiStats?.events_today)
      const apiThisWeek = parseStrictNonNegativeNumber(apiStats?.documents_this_week)
      const apiLastWeek = parseStrictNonNegativeNumber(apiStats?.documents_last_week)

      rawStats.value = {
        documents: apiDocuments ?? activeDocuments.length,
        questionsAnswered: respondCount,
        announcements: tomorrowList.length,
        readCount: eventReadCount,
        scheduledToday: apiEventsToday ?? localTodayCount,
        announcementMessage: buildAnnouncementMessage(tomorrowList),
        documentGrowth: Number.isFinite(apiStats?.document_growth)
          ? Math.round(apiStats.document_growth)
          : documentGrowth,
        thisWeekDocs: apiThisWeek ?? thisWeekDocs.length,
        lastWeekDocs: apiLastWeek ?? lastWeekDocs.length,
      }

      recentActivitiesRaw.value = [...activeDocuments]
        .sort(
          (a, b) =>
            (parseToDate(b.created_at)?.getTime() || 0) -
            (parseToDate(a.created_at)?.getTime() || 0),
        )
        .slice(0, DOCUMENT_UI_LIMITS.MAX_RECENT_ACTIVITIES)
        .map((doc) => {
          const name = doc.original_name || doc.filename || translate('common.untitled')
          const ext = name.includes('.') ? name.split('.').pop().toUpperCase() : 'FILE'
          return {
            id: doc.id,
            title: name,
            type: ext,
            status:
              doc.status === DOCUMENT_STATUS.READY ? ACTIVITY_STATUS.READY : ACTIVITY_STATUS.UPLOAD,
            priority: ACTIVITY_PRIORITY.MEDIUM,
            created_at: doc.created_at,
          }
        })
    } catch (error) {
      if (isCanceledError(error)) {
        return
      }
      logger.error('useStats', 'Failed to fetch dashboard stats', error)
      statsError.value = error
    }
  }

  const applyCalendarEvents = (events = []) => {
    const safeEvents = Array.isArray(events) ? events : []
    const today = new Date()
    const todayStr = toLocalDateString(today)
    const tomorrow = new Date(today)
    tomorrow.setDate(today.getDate() + 1)
    const tomorrowStr = toLocalDateString(tomorrow)

    const tomorrowList = safeEvents.filter(
      (eventItem) => toLocalDateString(eventItem.start) === tomorrowStr,
    )
    tomorrowEvents.value = tomorrowList
    const localTodayCount = safeEvents.filter(
      (eventItem) => toLocalDateString(eventItem.start) === todayStr,
    ).length

    rawStats.value = {
      ...rawStats.value,
      announcements: tomorrowList.length,
      announcementMessage: buildAnnouncementMessage(tomorrowList),
      scheduledToday: rawStats.value.scheduledToday ?? localTodayCount,
    }
  }

  return {
    stats,
    recentActivities,
    documents,
    notificationCount,
    tomorrowEvents,
    statsError,
    fetchStats,
    applyCalendarEvents,
    getTimeAgo: formatTimeAgo,
  }
}

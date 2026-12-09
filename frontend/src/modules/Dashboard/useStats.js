import { computed, ref } from 'vue'
import { DashboardApi, DocumentApi, NotificationApi } from '@/api'
import {
  ACTIVITY_PRIORITY,
  ACTIVITY_STATUS,
  DOCUMENT_STATUS,
  DOCUMENT_UI_LIMITS,
} from '@/constants'
import { getAppIntlLocale, translate } from '@/plugins/i18n'
import { formatTimeAgo, toLocalDateString } from '@/utils/date'
import { isCanceledError } from '@/utils/error'
import { buildListParams, normalizeListResponse } from '@/utils/list'
import { logger } from '@/utils/logger'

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
    const time = new Date(event.start).toLocaleTimeString(getAppIntlLocale(), {
      hour: '2-digit',
      minute: '2-digit',
      hour12: false,
    })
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
  const rawStats = ref(createDefaultStats())
  const recentActivitiesRaw = ref([])
  const documents = ref([])
  const notificationCount = ref(0)
  const tomorrowEvents = ref([])

  const stats = computed(() => ({
    ...rawStats.value,
    announcementMessage: buildAnnouncementMessage(tomorrowEvents.value),
  }))

  const recentActivities = computed(() =>
    recentActivitiesRaw.value.map((item) => ({
      ...item,
      timeAgo: formatTimeAgo(item.created_at),
    }))
  )

  const fetchStats = async (events = [], { signal } = {}) => {
    const safeEvents = Array.isArray(events) ? events : []

    try {
      const [docsRes, apiStatsRes, notifStatsRes] = await Promise.allSettled([
        DocumentApi.getList(buildListParams({ folder_id: 'all' }), { signal, silentError: true }),
        DashboardApi.getOverview({ signal, silentError: true }),
        NotificationApi.getStats({ signal, silentError: true }),
      ])

      const rawItems =
        docsRes.status === 'fulfilled' ? normalizeListResponse(docsRes.value).items : []

      const activeDocuments = rawItems.filter(
        (doc) =>
          doc.status === DOCUMENT_STATUS.UPLOADED || doc.status === DOCUMENT_STATUS.READY
      )
      documents.value = activeDocuments

      const now = Date.now()
      const msPerDay = 1000 * 60 * 60 * 24
      const thisWeekDocs = activeDocuments.filter((doc) => {
        const diffDays = (now - new Date(doc.created_at).getTime()) / msPerDay
        return diffDays >= 0 && diffDays <= 7
      })
      const lastWeekDocs = activeDocuments.filter((doc) => {
        const diffDays = (now - new Date(doc.created_at).getTime()) / msPerDay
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
        (e) => toLocalDateString(e.start) === todayStr
      ).length
      const apiStats = apiStatsRes.status === 'fulfilled' ? apiStatsRes.value : null
      const notifStats = notifStatsRes.status === 'fulfilled' ? notifStatsRes.value : null
      const respondCount = notifStats?.responded_count ?? 0
      const eventReadCount = notifStats?.event_read_count ?? 0

      rawStats.value = {
        documents: apiStats?.documents ?? activeDocuments.length,
        questionsAnswered: respondCount,
        announcements: tomorrowList.length,
        readCount: eventReadCount,
        scheduledToday: apiStats?.events_today ?? localTodayCount,
        announcementMessage: buildAnnouncementMessage(tomorrowList),
        documentGrowth:
          typeof apiStats?.document_growth === 'number'
            ? Math.round(apiStats.document_growth)
            : documentGrowth,
        thisWeekDocs: apiStats?.documents_this_week ?? thisWeekDocs.length,
        lastWeekDocs: apiStats?.documents_last_week ?? lastWeekDocs.length,
      }

      recentActivitiesRaw.value = [...activeDocuments]
        .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
        .slice(0, DOCUMENT_UI_LIMITS.MAX_RECENT_ACTIVITIES)
        .map((doc) => {
          const name = doc.original_name || doc.filename || translate('common.untitled')
          const ext = name.includes('.') ? name.split('.').pop().toUpperCase() : 'FILE'
          return {
            id: doc.id,
            title: name,
            type: ext,
            status:
              doc.status === DOCUMENT_STATUS.READY
                ? ACTIVITY_STATUS.READY
                : ACTIVITY_STATUS.UPLOAD,
            priority: ACTIVITY_PRIORITY.MEDIUM,
            created_at: doc.created_at,
          }
        })
    } catch (error) {
      if (!isCanceledError(error)) {
        logger.error('useStats', 'Failed to fetch dashboard stats', error)
      }
      documents.value = []
      tomorrowEvents.value = []
      rawStats.value = createDefaultStats()
      recentActivitiesRaw.value = []
      notificationCount.value = 0
    }
  }

  return {
    stats,
    recentActivities,
    documents,
    notificationCount,
    tomorrowEvents,
    fetchStats,
    getTimeAgo: formatTimeAgo,
  }
}

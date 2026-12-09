import { computed, ref, onBeforeUnmount } from 'vue'
import { useAbortController, useAuth, useUI } from '@/composables'
import { UI_TIMING } from '@/constants'
import { translate } from '@/plugins/i18n'
import { extractApiErrorMessage } from '@/utils/error'
import { useCalendar } from './useCalendar'
import { useStats } from './useStats'
import { useEvents } from './useEvents'
import { useColors } from './useColors'

export function useDashboard() {
  const showTomorrowEventsModal = ref(false)
  const loading = ref(false)
  const hasLoaded = ref(false)
  let revealTimerId = null
  let isUnmounted = false
  const { newSignal, abort } = useAbortController({ autoCleanup: false })

  const { username, loadUserProfile, logoutWithConfirm } = useAuth()

  const {
    events,
    weekdays,
    currentMonthYear,
    calendarDays,
    todaysEvents,
    selectedDateEvents,
    isSelectedToday,
    selectedDateLabel,
    formatEventTime,
    previousMonth,
    nextMonth,
    selectDate,
  } = useCalendar()

  const {
    stats,
    recentActivities,
    documents,
    notificationCount,
    tomorrowEvents,
    statsError,
    fetchStats,
    applyCalendarEvents,
  } = useStats()

  const { eventsError, fetchCalendarEvents } = useEvents()
  const { getTypeColor, getStatusColor, getPriorityColor } = useColors()
  const { showDropdown, timeFilter, toggleDropdown, setVisible, refreshChartAndCalendar } = useUI()

  const dashboardError = computed(() => {
    const err = statsError.value || eventsError.value
    if (!err) return ''
    return extractApiErrorMessage(err, translate('errors.loadFailed'))
  })

  const loadDashboardData = async () => {
    const signal = newSignal()
    loading.value = true
    try {
      const [, eventsOutcome] = await Promise.allSettled([
        loadUserProfile(),
        fetchCalendarEvents({ signal }),
        fetchStats([], { signal }),
      ])
      if (signal.aborted || isUnmounted) return
      const calendarEvents = eventsOutcome.status === 'fulfilled' ? eventsOutcome.value : []
      const safeEvents = Array.isArray(calendarEvents) ? calendarEvents : []
      events.value = safeEvents
      applyCalendarEvents(safeEvents)
    } finally {
      if (!signal.aborted && !isUnmounted) {
        loading.value = false
        hasLoaded.value = true
      }
    }
  }

  const handleLogout = async (event) => {
    event?.preventDefault?.()
    showDropdown.value = false
    await logoutWithConfirm()
  }

  const initDashboard = async () => {
    await loadDashboardData()
    if (isUnmounted) return
    if (revealTimerId !== null) {
      clearTimeout(revealTimerId)
    }
    revealTimerId = setTimeout(() => {
      revealTimerId = null
      if (!isUnmounted) {
        setVisible(true)
      }
    }, UI_TIMING.DASHBOARD_REVEAL_MS)
  }

  onBeforeUnmount(() => {
    isUnmounted = true
    abort()
    if (revealTimerId !== null) {
      clearTimeout(revealTimerId)
      revealTimerId = null
    }
  })

  return {
    showTomorrowEventsModal,
    loading,
    hasLoaded,
    dashboardError,
    username,
    events,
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
    notificationCount,
    tomorrowEvents,
    showDropdown,
    timeFilter,
    formatEventTime,
    previousMonth,
    nextMonth,
    selectDate,
    getTypeColor,
    getStatusColor,
    getPriorityColor,
    toggleDropdown,
    refreshChartAndCalendar,
    handleLogout,
    loadDashboardData,
    initDashboard,
  }
}

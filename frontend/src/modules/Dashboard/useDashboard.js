import { ref, onBeforeUnmount } from 'vue'
import { useAuth, useUI } from '@/composables'
import { UI_TIMING } from '@/constants'
import { useCalendar } from './useCalendar'
import { useStats } from './useStats'
import { useEvents } from './useEvents'
import { useColors } from './useColors'

export function useDashboard() {
  const showTomorrowEventsModal = ref(false)
  let revealTimerId = null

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
    fetchStats,
  } = useStats()

  const { fetchCalendarEvents } = useEvents()
  const { getTypeColor, getStatusColor, getPriorityColor } = useColors()
  const { showDropdown, timeFilter, toggleDropdown, setVisible } = useUI()

  const loadDashboardData = async () => {
    const [, calendarEvents] = await Promise.all([
      loadUserProfile(),
      fetchCalendarEvents(),
    ])
    const safeEvents = Array.isArray(calendarEvents) ? calendarEvents : []
    events.value = safeEvents
    await fetchStats(safeEvents)
  }

  const handleLogout = async (event) => {
    event?.preventDefault?.()
    showDropdown.value = false
    await logoutWithConfirm()
  }

  const initDashboard = async () => {
    await loadDashboardData()
    revealTimerId = setTimeout(() => {
      revealTimerId = null
      setVisible(true)
    }, UI_TIMING.DASHBOARD_REVEAL_MS)
  }

  onBeforeUnmount(() => {
    if (revealTimerId !== null) {
      clearTimeout(revealTimerId)
      revealTimerId = null
    }
  })

  return {
    showTomorrowEventsModal,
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
    handleLogout,
    loadDashboardData,
    initDashboard,
  }
}

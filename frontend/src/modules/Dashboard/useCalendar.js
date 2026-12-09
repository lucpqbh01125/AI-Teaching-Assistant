import { ref, computed } from 'vue'
import { getAppIntlLocale, translate } from '@/plugins/i18n'
import { toLocalDateString } from '@/utils/date'
import { parseToDate } from '@/utils/timezone'

const WEEKDAY_KEYS = Object.freeze(['sun', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat'])

export function useCalendar() {
  const currentDate = ref(new Date())
  const events = ref([])
  const selectedDate = ref(new Date())

  const weekdays = computed(() =>
    WEEKDAY_KEYS.map((key) => translate(`dashboard.calendar.weekdays.${key}`)),
  )

  const currentMonthYear = computed(() =>
    currentDate.value.toLocaleDateString(getAppIntlLocale(), {
      month: 'long',
      year: 'numeric',
    }),
  )

  const getEventsForDate = (date) => {
    const targetDateStr = toLocalDateString(date)
    if (!targetDateStr) return []
    return events.value.filter((event) => toLocalDateString(event.start) === targetDateStr)
  }

  const selectedDateStr = computed(() => toLocalDateString(selectedDate.value))
  const isSelectedToday = computed(() => selectedDateStr.value === toLocalDateString(new Date()))
  const selectedDateLabel = computed(() =>
    selectedDate.value.toLocaleDateString(getAppIntlLocale(), {
      month: 'short',
      day: 'numeric',
    }),
  )

  const calendarDays = computed(() => {
    const year = currentDate.value.getFullYear()
    const month = currentDate.value.getMonth()

    const firstDay = new Date(year, month, 1)
    const lastDay = new Date(year, month + 1, 0)
    const daysInMonth = lastDay.getDate()
    const startingDayOfWeek = firstDay.getDay()
    const todayStr = toLocalDateString(new Date())
    const activeDateStr = selectedDateStr.value

    const days = []

    const prevMonthLastDate = new Date(year, month, 0).getDate()
    for (let i = startingDayOfWeek - 1; i >= 0; i--) {
      const day = prevMonthLastDate - i
      const date = new Date(year, month - 1, day)
      const dateStr = toLocalDateString(date)
      days.push({
        day,
        date: dateStr,
        isCurrentMonth: false,
        isToday: dateStr === todayStr,
        isSelected: dateStr === activeDateStr,
        events: getEventsForDate(date),
      })
    }

    for (let day = 1; day <= daysInMonth; day++) {
      const date = new Date(year, month, day)
      const dateStr = toLocalDateString(date)
      days.push({
        day,
        date: dateStr,
        isCurrentMonth: true,
        isToday: dateStr === todayStr,
        isSelected: dateStr === activeDateStr,
        events: getEventsForDate(date),
      })
    }

    const totalCells = Math.ceil(days.length / 7) * 7
    const remainingCells = totalCells - days.length
    for (let day = 1; day <= remainingCells; day++) {
      const date = new Date(year, month + 1, day)
      const dateStr = toLocalDateString(date)
      days.push({
        day,
        date: dateStr,
        isCurrentMonth: false,
        isToday: dateStr === todayStr,
        isSelected: dateStr === activeDateStr,
        events: getEventsForDate(date),
      })
    }

    return days
  })

  const todaysEvents = computed(() => getEventsForDate(new Date()))
  const selectedDateEvents = computed(() => getEventsForDate(selectedDate.value))

  const formatEventTime = (datetime) => {
    if (!datetime) return ''
    const date = parseToDate(datetime)
    if (!date) return ''
    return date.toLocaleTimeString(getAppIntlLocale(), {
      hour: 'numeric',
      minute: '2-digit',
      hour12: getAppIntlLocale() === 'en-US',
    })
  }

  const previousMonth = () => {
    currentDate.value = new Date(
      currentDate.value.getFullYear(),
      currentDate.value.getMonth() - 1,
      1,
    )
  }

  const nextMonth = () => {
    currentDate.value = new Date(
      currentDate.value.getFullYear(),
      currentDate.value.getMonth() + 1,
      1,
    )
  }

  const selectDate = (dateCell) => {
    if (!dateCell?.date) return
    const [y, m, d] = dateCell.date.split('-').map(Number)
    if (y && m && d) {
      selectedDate.value = new Date(y, m - 1, d)
    }
  }

  return {
    currentDate,
    events,
    selectedDate,
    isSelectedToday,
    selectedDateLabel,
    selectedDateEvents,
    weekdays,
    currentMonthYear,
    calendarDays,
    todaysEvents,
    getEventsForDate,
    formatEventTime,
    previousMonth,
    nextMonth,
    selectDate,
  }
}

import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { useI18n } from 'vue-i18n'
import {
  createCalendar,
  viewDay,
  viewWeek,
  viewMonthAgenda,
  viewMonthGrid,
} from '@schedule-x/calendar'
import { CalendarApi } from '@/api'
import { useAbortController, useEventColors } from '@/composables'
import {
  APP_DOM_EVENTS,
  DEFAULT_REMINDER_MINUTES,
  EVENT_TYPE_OPTIONS,
  PAGINATION,
  normalizeEventTypeOption,
} from '@/constants'
import { getAppIntlLocale } from '@/plugins/i18n'
import ToastService from '@/services/toast.service'
import { toLocalDateString } from '@/utils/date'
import { extractApiErrorMessage, isCanceledError } from '@/utils/error'
import { normalizeListResponse } from '@/utils/list'
import { logger } from '@/utils/logger'
import {
  addHours,
  getCurrentDatetimeLocal,
  parseToDate,
  toDatetimeLocal,
  toDisplayDatetime,
} from '@/utils/timezone'
import {
  buildCalendarEventPayload,
  mapBackendCalendarErrors,
  validateCalendarEvent,
} from './eventValidator'

/**
 * Single-responsibility page composable for Calendar workspace.
 */
export function useCalendarPage() {
  const { t } = useI18n()

  const {
    getColorByType,
    applyEventColors,
    applyEventColorsWithObserver,
    injectDynamicCSS,
    disconnectColorObserver,
  } = useEventColors()

  const events = ref([])
  const loading = ref(false)
  const fetchError = ref('')
  const selectedTypeFilter = ref('all')
  const showDialog = ref(false)
  const editEvent = ref(null)
  const validationErrors = ref({})
  const submitting = ref(false)
  const deleting = ref(false)
  let isUnmounted = false

  const filteredEvents = computed(() =>
    selectedTypeFilter.value === 'all'
      ? events.value
      : events.value.filter(
          (event) =>
            String(event.type || '').toLowerCase() ===
            String(selectedTypeFilter.value || '').toLowerCase(),
        ),
  )

  const visibleEventsCount = computed(() => filteredEvents.value.length)

  const activeTimers = new Set()
  const boundDateElements = new Set()
  const { newSignal: newLoadSignal, abort: abortLoad } = useAbortController({ autoCleanup: false })

  const scheduleTimer = (fn, delay) => {
    if (isUnmounted) return
    const id = setTimeout(() => {
      activeTimers.delete(id)
      if (!isUnmounted) {
        fn()
      }
    }, delay)
    activeTimers.add(id)
  }

  const clearAllTimers = () => {
    activeTimers.forEach((id) => clearTimeout(id))
    activeTimers.clear()
  }

  const detachDateClickListeners = () => {
    boundDateElements.forEach((el) => {
      el.removeEventListener('click', handleDateElementClick)
    })
    boundDateElements.clear()
  }

  const syncCalendarEvents = () => {
    calendarApp.events.set(filteredEvents.value)
    scheduleTimer(() => applyEventColorsWithObserver(filteredEvents.value), 100)
  }

  const calendarApp = createCalendar({
    locale: getAppIntlLocale(),
    selectedDate: toLocalDateString(new Date()),
    views: [viewMonthGrid, viewMonthAgenda, viewWeek, viewDay],
    defaultView: viewMonthAgenda.name,
    events: [],
    callbacks: {
      onEventClick: handleEventClick,
      onClickDate: (date) => handleCreate(date),
      onClickDateTime: (dateTime) => handleCreate(dateTime),
      onViewChange: handleViewChange,
      onRender: handleCalendarRender,
    },
    config: {
      eventDisplay: {
        colorSource: 'event.color',
      },
    },
  })

  function handleEventClick(event) {
    validationErrors.value = {}
    editEvent.value = {
      ...event,
      startTime: toDatetimeLocal(event.start),
      endTime: toDatetimeLocal(event.end),
    }
    showDialog.value = true
  }

  function handleViewChange() {
    scheduleTimer(() => {
      injectDynamicCSS()
      applyEventColorsWithObserver(filteredEvents.value)
      setupDateClickListeners()
    }, 150)
  }

  function handleCalendarRender() {
    scheduleTimer(() => {
      applyEventColors(filteredEvents.value)
      setupDateClickListeners()
    }, 100)
  }

  function setupDateClickListeners() {
    detachDateClickListeners()
    const dateElements = document.querySelectorAll(
      '.sx-vue-calendar-month-grid-day, .sx-vue-calendar-week-day, .sx-vue-calendar-day-view-hour-slot',
    )
    dateElements.forEach((el) => {
      el.addEventListener('click', handleDateElementClick)
      boundDateElements.add(el)
    })
  }

  function handleDateElementClick(event) {
    if (event.target.closest('.sx-vue-calendar-event')) return

    const dateEl = event.currentTarget
    const dateAttr =
      dateEl.getAttribute('data-date') ||
      dateEl.getAttribute('data-day') ||
      dateEl.closest('[data-date]')?.getAttribute('data-date')

    if (dateAttr) {
      handleCreate(dateAttr)
      return
    }

    const dateText = dateEl.textContent?.trim()
    if (dateText && /^\d{1,2}$/.test(dateText)) {
      const activeRawDate = calendarApp?.calendarControls?.getDate?.()
      const referenceDate = parseToDate(activeRawDate) || new Date()
      const targetDate = new Date(
        referenceDate.getFullYear(),
        referenceDate.getMonth(),
        Number.parseInt(dateText, 10),
      )
      handleCreate(toLocalDateString(targetDate))
      return
    }

    handleCreate()
  }

  const loadEvents = async () => {
    const signal = newLoadSignal()
    loading.value = true
    fetchError.value = ''

    try {
      const raw = await CalendarApi.getList(
        { limit: PAGINATION.EVENT_LIMIT },
        { signal, silentError: true },
      )
      if (signal.aborted || isUnmounted) return
      const safeRaw = normalizeListResponse(raw).items

      events.value = safeRaw.map((e) => {
        const type = normalizeEventTypeOption(e.event_type, EVENT_TYPE_OPTIONS[0])
        return {
          id: e.id,
          title: e.title,
          start: toDisplayDatetime(e.start_time),
          end: toDisplayDatetime(e.end_time),
          description: e.description || '',
          location: e.location || '',
          type,
          isAllDay: Boolean(e.is_all_day),
          remind: e.reminder_minutes ?? DEFAULT_REMINDER_MINUTES,
          color: e.color || getColorByType(type),
        }
      })

      syncCalendarEvents()
    } catch (error) {
      if (!isCanceledError(error) && !isUnmounted) {
        logger.error('useCalendarPage', 'Failed to load events', error)
        fetchError.value = extractApiErrorMessage(error, t('calendar.messages.loadFailed'))
      }
    } finally {
      if (!signal.aborted && !isUnmounted) {
        loading.value = false
      }
    }
  }

  const handleCreate = (selectedDate = null) => {
    validationErrors.value = {}

    let startTimeLocal
    if (selectedDate && typeof selectedDate === 'string') {
      const hasExplicitTime = selectedDate.includes('T') || /\d{2}:\d{2}/.test(selectedDate)
      const baseDate = parseToDate(selectedDate) || new Date()
      if (!hasExplicitTime) {
        const now = new Date()
        baseDate.setHours(now.getHours(), now.getMinutes(), 0, 0)
      }
      startTimeLocal = toDatetimeLocal(baseDate)
    } else {
      startTimeLocal = getCurrentDatetimeLocal()
    }

    editEvent.value = {
      title: '',
      type: EVENT_TYPE_OPTIONS[0],
      startTime: startTimeLocal,
      endTime: addHours(startTimeLocal, 1),
      description: '',
      location: '',
      color: getColorByType(EVENT_TYPE_OPTIONS[0]),
      remind: DEFAULT_REMINDER_MINUTES,
    }
    showDialog.value = true
  }

  const clearValidation = (field) => {
    if (field && validationErrors.value[field]) {
      const next = { ...validationErrors.value }
      delete next[field]
      validationErrors.value = next
    } else if (!field) {
      validationErrors.value = {}
    }
  }

  const saveEvent = async (eventData) => {
    if (submitting.value || deleting.value) return
    validationErrors.value = {}
    const { errors, startTime, endTime } = validateCalendarEvent(eventData, t)

    if (Object.keys(errors).length > 0) {
      validationErrors.value = errors
      return
    }

    const payload = buildCalendarEventPayload(eventData, { startTime, endTime })
    submitting.value = true

    try {
      let savedEventId = eventData.id
      if (eventData.id) {
        await CalendarApi.update(eventData.id, payload, { silentError: true })
        if (isUnmounted) return
        ToastService.success(t('calendar.messages.updated'))
      } else {
        const created = await CalendarApi.create(payload, { silentError: true })
        if (isUnmounted) return
        savedEventId = created?.id ?? null
        ToastService.success(t('calendar.messages.created'))
      }

      showDialog.value = false
      validationErrors.value = {}
      await loadEvents()
      if (isUnmounted) return

      window.dispatchEvent(
        new CustomEvent(APP_DOM_EVENTS.EVENTS_UPDATED, {
          detail: { action: eventData.id ? 'update' : 'create', eventId: savedEventId },
        }),
      )
    } catch (error) {
      if (!isCanceledError(error) && !isUnmounted) {
        logger.error('useCalendarPage', 'Failed to save event', error)
        const mapped = mapBackendCalendarErrors(error)
        if (mapped) {
          validationErrors.value = mapped
          return
        }
        validationErrors.value = {
          general: extractApiErrorMessage(error, t('calendar.messages.saveFailed')),
        }
      }
    } finally {
      if (!isUnmounted) {
        submitting.value = false
      }
    }
  }

  const handleDelete = async (eventId) => {
    if (!eventId || deleting.value || submitting.value) return
    deleting.value = true
    try {
      await CalendarApi.delete(eventId, { silentError: true })
      if (isUnmounted) return
      showDialog.value = false
      validationErrors.value = {}
      ToastService.success(t('calendar.messages.deleted'))
      await loadEvents()
      if (isUnmounted) return

      window.dispatchEvent(
        new CustomEvent(APP_DOM_EVENTS.EVENTS_UPDATED, {
          detail: { action: 'delete', eventId },
        }),
      )
    } catch (error) {
      if (!isCanceledError(error) && !isUnmounted) {
        logger.error('useCalendarPage', 'Failed to delete event', error)
        const message = extractApiErrorMessage(error, t('calendar.messages.deleteFailed'))
        validationErrors.value = { general: message }
      }
    } finally {
      if (!isUnmounted) {
        deleting.value = false
      }
    }
  }

  watch(selectedTypeFilter, syncCalendarEvents)

  onMounted(async () => {
    isUnmounted = false
    injectDynamicCSS()
    await loadEvents()
    if (!isUnmounted) {
      scheduleTimer(setupDateClickListeners, 250)
    }
  })

  onBeforeUnmount(() => {
    isUnmounted = true
    clearAllTimers()
    detachDateClickListeners()
    disconnectColorObserver()
    abortLoad()
  })

  return {
    calendarApp,
    loading,
    fetchError,
    selectedTypeFilter,
    visibleEventsCount,
    showDialog,
    editEvent,
    validationErrors,
    submitting,
    deleting,
    getColorByType,
    loadEvents,
    handleCreate,
    saveEvent,
    handleDelete,
    clearValidation,
  }
}

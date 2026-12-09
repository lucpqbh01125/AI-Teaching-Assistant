import { DEFAULT_REMINDER_MINUTES, EVENT_TYPE_OPTIONS, MAX_REMINDER_MINUTES } from '@/constants'
import { toBackendDatetime } from '@/utils/timezone'

const BACKEND_FIELD_MAP = Object.freeze({
  title: 'title',
  description: 'description',
  start_time: 'startTime',
  end_time: 'endTime',
  event_type: 'type',
  location: 'location',
  reminder_minutes: 'remind',
})

export function validateCalendarEvent(eventData, t) {
  const errors = {}

  if (!eventData?.title?.trim()) {
    errors.title = t('calendar.validation.titleRequired')
  }

  const startTime = toBackendDatetime(eventData?.start)
  const endTime = toBackendDatetime(eventData?.end)

  if (!startTime || !endTime || new Date(startTime) >= new Date(endTime)) {
    errors.endTime = t('calendar.validation.endAfterStart')
  }
  const nowMinute = new Date()
  nowMinute.setSeconds(0, 0)
  if (!eventData?.id && startTime && new Date(startTime) < nowMinute) {
    errors.startTime = t('calendar.validation.startInPast')
  }

  if (
    eventData?.remind !== undefined &&
    eventData?.remind !== null &&
    String(eventData.remind).trim() !== ''
  ) {
    const parsedRemind = Number(eventData.remind)
    if (
      !Number.isInteger(parsedRemind) ||
      parsedRemind < 0 ||
      parsedRemind > MAX_REMINDER_MINUTES
    ) {
      errors.remind = t('calendar.validation.reminderRange', { max: MAX_REMINDER_MINUTES })
    }
  }

  return { errors, startTime, endTime }
}

export function buildCalendarEventPayload(eventData, { startTime, endTime }) {
  const parsedRemind = Number.parseInt(eventData.remind, 10)
  return {
    title: eventData.title.trim(),
    event_type: String(eventData.type || EVENT_TYPE_OPTIONS[0]).toLowerCase(),
    start_time: startTime,
    end_time: endTime,
    description: eventData.description?.trim() || null,
    location: eventData.location?.trim() || null,
    is_all_day: Boolean(eventData.isAllDay),
    color: eventData.color || null,
    reminder_minutes: Number.isNaN(parsedRemind) ? DEFAULT_REMINDER_MINUTES : parsedRemind,
  }
}

export function mapBackendCalendarErrors(error) {
  if (error?.response?.status !== 422 || !Array.isArray(error.response.data?.detail)) {
    return null
  }
  const mapped = {}
  error.response.data.detail.forEach((err) => {
    const field = err.loc?.[err.loc.length - 1]
    if (field) {
      mapped[BACKEND_FIELD_MAP[field] || field] = err.msg
    }
  })
  return mapped
}

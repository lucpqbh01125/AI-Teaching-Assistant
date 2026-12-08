import { DEFAULT_REMINDER_MINUTES, EVENT_TYPE_OPTIONS } from '@/constants'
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
  if (!eventData?.description?.trim()) {
    errors.description = t('calendar.validation.descriptionRequired')
  }

  const startTime = toBackendDatetime(eventData?.start)
  const endTime = toBackendDatetime(eventData?.end)

  if (!startTime || !endTime || new Date(startTime) >= new Date(endTime)) {
    errors.endTime = t('calendar.validation.endAfterStart')
  }
  if (!eventData?.id && startTime && new Date(startTime) < new Date()) {
    errors.startTime = t('calendar.validation.startInPast')
  }

  return { errors, startTime, endTime }
}

export function buildCalendarEventPayload(eventData, { startTime, endTime }) {
  const parsedRemind = Number.parseInt(eventData.remind, 10)
  return {
    title: eventData.title.trim(),
    event_type: eventData.type || EVENT_TYPE_OPTIONS[0],
    start_time: startTime,
    end_time: endTime,
    description: eventData.description.trim(),
    location: eventData.location?.trim() || '',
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

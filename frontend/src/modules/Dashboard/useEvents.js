import { CalendarApi } from '@/api'
import { DEFAULT_EVENT_TYPE_COLORS } from '@/constants'
import { isCanceledError } from '@/utils/error'
import { normalizeListResponse } from '@/utils/list'
import { logger } from '@/utils/logger'

export function useEvents() {
  const fetchCalendarEvents = async ({ signal } = {}) => {
    try {
      const res = await CalendarApi.getList({}, { signal, silentError: true })
      const { items } = normalizeListResponse(res)
      return items.map((e) => ({
        id: e.id,
        title: e.title,
        start: e.start_time,
        end: e.end_time,
        description: e.description,
        location: e.location,
        type: e.event_type || Object.keys(DEFAULT_EVENT_TYPE_COLORS)[0],
      }))
    } catch (error) {
      if (!isCanceledError(error)) {
        logger.error('useEvents', 'Failed to fetch events', error)
      }
      return []
    }
  }

  return {
    fetchCalendarEvents,
  }
}

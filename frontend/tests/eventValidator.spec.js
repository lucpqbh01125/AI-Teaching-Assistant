import { describe, expect, it } from 'vitest'
import { buildCalendarEventPayload, validateCalendarEvent } from '@/modules/Calendar/eventValidator'
import { getCurrentDatetimeLocal } from '@/utils/timezone'

const fakeT = (key) => key

describe('Calendar event validator & payload builder', () => {
  it('allows optional description and accepts valid future time range', () => {
    const start = new Date(Date.now() + 3600_000)
    const end = new Date(Date.now() + 7200_000)
    const { errors } = validateCalendarEvent(
      {
        title: 'Algorithms Lecture',
        description: '',
        start: start.toISOString(),
        end: end.toISOString(),
      },
      fakeT,
    )
    expect(errors).toEqual({})
  })

  it('rejects missing title and end time before start time', () => {
    const start = new Date(Date.now() + 7200_000)
    const end = new Date(Date.now() + 3600_000)
    const { errors } = validateCalendarEvent(
      {
        title: '   ',
        start: start.toISOString(),
        end: end.toISOString(),
      },
      fakeT,
    )
    expect(errors.title).toBe('calendar.validation.titleRequired')
    expect(errors.endTime).toBe('calendar.validation.endAfterStart')
  })

  it('normalizes event_type to lowercase and preserves is_all_day and color', () => {
    const payload = buildCalendarEventPayload(
      {
        title: '  Midterm Exam  ',
        type: 'Exam',
        description: '',
        location: 'Room B204',
        isAllDay: true,
        color: '#0f766e',
        remind: '30',
      },
      { startTime: '2026-12-20T08:00:00Z', endTime: '2026-12-20T10:00:00Z' },
    )
    expect(payload).toEqual({
      title: 'Midterm Exam',
      event_type: 'exam',
      start_time: '2026-12-20T08:00:00Z',
      end_time: '2026-12-20T10:00:00Z',
      description: null,
      location: 'Room B204',
      is_all_day: true,
      color: '#0f766e',
      reminder_minutes: 30,
    })
  })

  it('accepts current-minute start time and rejects out-of-range reminder_minutes', () => {
    const startLocal = getCurrentDatetimeLocal()
    const endDate = new Date(Date.now() + 3600_000)

    const validNow = validateCalendarEvent(
      {
        title: 'Starting Right Now',
        start: startLocal,
        end: endDate.toISOString(),
        remind: 15,
      },
      fakeT,
    )
    expect(validNow.errors).toEqual({})

    const negRemind = validateCalendarEvent(
      {
        title: 'Bad Remind',
        start: startLocal,
        end: endDate.toISOString(),
        remind: -5,
      },
      fakeT,
    )
    expect(negRemind.errors.remind).toBe('calendar.validation.reminderRange')

    const tooLargeRemind = validateCalendarEvent(
      {
        title: 'Huge Remind',
        start: startLocal,
        end: endDate.toISOString(),
        remind: 9999,
      },
      fakeT,
    )
    expect(tooLargeRemind.errors.remind).toBe('calendar.validation.reminderRange')
  })
})

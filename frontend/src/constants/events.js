import { EVENT_COLORS } from '@/assets/base/colors'

export const DEFAULT_REMINDER_MINUTES = 15
export const MAX_REMINDER_MINUTES = 1440

export const EVENT_TYPE_OPTIONS = Object.freeze([
  'Meeting',
  'Presentation',
  'Exam',
  'Report',
  'Activity',
  'Workshop',
  'Other',
])

export function normalizeEventTypeOption(rawType, fallback = EVENT_TYPE_OPTIONS[0]) {
  if (!rawType || typeof rawType !== 'string') return fallback
  const lower = rawType.trim().toLowerCase()
  const matched = EVENT_TYPE_OPTIONS.find((opt) => opt.toLowerCase() === lower)
  return matched || fallback
}

export const DEFAULT_EVENT_TYPE_COLORS = EVENT_COLORS.byType

export const DEFAULT_EVENT_COLOR = EVENT_COLORS.default

export const PRESET_EVENT_COLORS = EVENT_COLORS.presets

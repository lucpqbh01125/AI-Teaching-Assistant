import {
  NOTIFICATION_EVENT_STATUS,
  NOTIFICATION_GENERAL_STATUS,
  NOTIFICATION_RESPOND_STATUS,
  NOTIFICATION_TYPE,
} from '@/constants'
import { parseToDate } from '@/utils/timezone'

export function resolveNotificationStatus(raw) {
  if (!raw) return 'unread'
  const type = raw.notification_type || raw.type
  if (type === NOTIFICATION_TYPE.EVENT) return raw.event_status || NOTIFICATION_EVENT_STATUS.UNREAD
  if (type === NOTIFICATION_TYPE.RESPOND) {
    return raw.respond_status || NOTIFICATION_RESPOND_STATUS.PENDING_RESPONSE
  }
  if (type === NOTIFICATION_TYPE.GENERAL) {
    return raw.general_status || NOTIFICATION_GENERAL_STATUS.PENDING
  }
  return raw.status || 'unread'
}

export function isNotificationUnread(item) {
  if (!item) return false
  if (typeof item.isRead === 'boolean') return !item.isRead

  const type = item.notification_type || item.type
  if (type === NOTIFICATION_TYPE.EVENT) {
    return item.event_status === NOTIFICATION_EVENT_STATUS.UNREAD
  }
  if (type === NOTIFICATION_TYPE.RESPOND) {
    return item.respond_status === NOTIFICATION_RESPOND_STATUS.PENDING_RESPONSE
  }
  if (type === NOTIFICATION_TYPE.GENERAL) {
    return (
      item.general_status === NOTIFICATION_GENERAL_STATUS.PENDING ||
      item.general_status === NOTIFICATION_GENERAL_STATUS.SENT
    )
  }
  return false
}

export function buildMarkReadPayload(item) {
  const type = item?.notification_type || item?.type
  if (type === NOTIFICATION_TYPE.EVENT) {
    return { event_status: NOTIFICATION_EVENT_STATUS.READ }
  }
  if (type === NOTIFICATION_TYPE.RESPOND) {
    return { respond_status: NOTIFICATION_RESPOND_STATUS.RESPONDED }
  }
  if (type === NOTIFICATION_TYPE.GENERAL) {
    return { general_status: NOTIFICATION_GENERAL_STATUS.READ }
  }
  return null
}

/**
 * Normalize raw backend NotificationResponse into a consistent UI/Store model
 * (Foxgo-FE-Student pattern while keeping raw status fields for backward compatibility).
 */
export function normalizeNotification(raw) {
  if (!raw || typeof raw !== 'object') return null

  const type = raw.notification_type || raw.type || NOTIFICATION_TYPE.GENERAL
  const status = resolveNotificationStatus(raw)
  const unread = isNotificationUnread({ ...raw, notification_type: type })

  return {
    id: raw.id,
    type,
    notification_type: type,
    title: raw.title || '',
    message: raw.message || '',
    status,
    isRead: !unread,
    eventId: raw.event_id ?? null,
    event_id: raw.event_id ?? null,
    scheduledAt: parseToDate(raw.scheduled_at),
    scheduled_at: raw.scheduled_at ?? null,
    event_status: raw.event_status ?? null,
    respond_status: raw.respond_status ?? null,
    general_status: raw.general_status ?? null,
    createdAt: parseToDate(raw.created_at) || new Date(),
    created_at: raw.created_at ?? null,
    updatedAt: parseToDate(raw.updated_at),
  }
}

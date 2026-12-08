import { APP_ICONS, NOTIFICATION_COLORS, NOTIFICATION_TYPE } from '@/constants'

/**
 * Extensible notification visual metadata registry (OCP).
 * Add new notification types here without touching UI components.
 */
export const NOTIFICATION_META_MAP = Object.freeze({
  [NOTIFICATION_TYPE.EVENT]: Object.freeze({
    icon: APP_ICONS.EVENT_REMINDER,
    color: NOTIFICATION_COLORS.event,
    readColor: NOTIFICATION_COLORS.eventRead,
  }),
  [NOTIFICATION_TYPE.RESPOND]: Object.freeze({
    icon: APP_ICONS.MESSAGE_REPLY,
    color: NOTIFICATION_COLORS.respond,
  }),
  [NOTIFICATION_TYPE.GENERAL]: Object.freeze({
    icon: APP_ICONS.ANNOUNCEMENT,
    color: NOTIFICATION_COLORS.general,
  }),
})

export function getNotificationIcon(type) {
  return NOTIFICATION_META_MAP[type]?.icon || APP_ICONS.BELL
}

export function getNotificationColor(type, status) {
  const meta = NOTIFICATION_META_MAP[type]
  if (!meta) return NOTIFICATION_COLORS.fallback
  if (status === 'read' && meta.readColor) return meta.readColor
  return meta.color
}

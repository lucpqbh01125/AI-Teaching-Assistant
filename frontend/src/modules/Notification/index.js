import { NOTIFICATION_TYPE } from '@/constants'
import eventHandler from './handlers/eventHandler'
import respondHandler from './handlers/respondHandler'
import { registerHandler } from './handlers/registry'

export { NotificationModalType } from './constants/notificationModal'
export { registerHandler, getHandler, clearHandlers } from './handlers/registry'
export {
  buildMarkReadPayload,
  isNotificationUnread,
  normalizeNotification,
  resolveNotificationStatus,
} from './normalizer'
export {
  SyncEvent,
  useMultiTabSync,
  useNotificationAudio,
  useNotificationManager,
  useNotificationPoller,
  useNotifications,
  useSystemNotification,
  useTabAttention,
} from './composables'

export function setupNotificationHandlers() {
  registerHandler(NOTIFICATION_TYPE.EVENT, eventHandler)
  registerHandler(NOTIFICATION_TYPE.RESPOND, respondHandler)
}

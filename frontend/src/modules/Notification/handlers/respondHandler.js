import { NotificationModalType } from '@/modules/Notification/constants/notificationModal'
import { useNotificationStore } from '@/stores'

export default {
  handle(notification) {
    const store = useNotificationStore()
    store.openModal(NotificationModalType.RESPOND, notification)
  },
}

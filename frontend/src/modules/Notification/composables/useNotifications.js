import { storeToRefs } from 'pinia'
import { useNotificationStore } from '@/stores/modules/notification'
import { isNotificationUnread } from '@/modules/Notification'
import { formatTimeAgo } from '@/utils/date'

export { isNotificationUnread }

/**
 * Thin composable facade over useNotificationStore for components needing
 * reactive notification state, pagination, and click handling.
 */
export function useNotifications() {
  const store = useNotificationStore()
  const {
    notifications,
    unreadCount,
    isLoading,
    isLoadingMore,
    isMarkingAll,
    hasMore,
    error,
    updatingIds,
  } = storeToRefs(store)

  return {
    notifications,
    unreadCount,
    loading: isLoading,
    isLoadingMore,
    isMarkingAll,
    hasMore,
    error,
    updatingIds,
    isNotificationUnread,
    loadNotifications: store.fetchInitial,
    loadMore: store.loadMore,
    markAsRead: (notification) => store.markAsRead(notification?.id ?? notification),
    handleClick: store.handleClick,
    formatTimeAgo,
  }
}

import { defineStore } from 'pinia'
import { reactive, ref } from 'vue'

import NotificationApi from '@/api/Notification'
import { useListQuery } from '@/composables/useListQuery'
import { PAGINATION } from '@/constants'
import { NotificationModalType } from '@/modules/Notification/constants/notificationModal'
import { getHandler } from '@/modules/Notification/handlers/registry'
import {
  buildMarkReadPayload,
  normalizeNotification,
  resolveNotificationStatus,
} from '@/modules/Notification/normalizer'
import { isCanceledError } from '@/utils/error'
import { logger } from '@/utils/logger'

export const useNotificationStore = defineStore('notification', () => {
  const unreadCount = ref(0)
  const updatingIds = ref(new Set())

  const modal = reactive({
    type: null,
    visible: false,
    notification: null,
  })

  const notificationList = useListQuery({
    fetcher: (params, options) => NotificationApi.getList(params, options),
    limit: PAGINATION.NOTIFICATION_LIMIT,
    itemsKey: 'notifications',
    mapItem: normalizeNotification,
    onError: (error) => {
      logger.error('notificationStore', 'Failed to fetch notifications', error)
    },
  })

  const notifications = notificationList.items
  const isLoading = notificationList.loading
  const isLoadingMore = notificationList.loadingMore
  const totalItems = notificationList.total
  const hasMore = notificationList.hasMore

  async function fetchUnreadCount() {
    try {
      const stats = await NotificationApi.getStats({ silentError: true })
      const count = Number(stats?.unread_count ?? 0)
      unreadCount.value = count
      return count
    } catch (error) {
      if (!isCanceledError(error)) {
        logger.warn('notificationStore', 'Failed to refresh unread count')
      }
      return unreadCount.value
    }
  }

  async function fetchInitial() {
    await Promise.all([notificationList.fetch(), fetchUnreadCount()])
  }

  async function loadMore() {
    await notificationList.loadMore()
  }

  async function markAsRead(id) {
    const item = notifications.value.find((notification) => notification.id === id)
    if (!item || item.isRead || updatingIds.value.has(id)) {
      return
    }

    const payload = buildMarkReadPayload(item)
    if (!payload) return

    const snapshot = {
      isRead: item.isRead,
      status: item.status,
      event_status: item.event_status,
      respond_status: item.respond_status,
      general_status: item.general_status,
    }

    item.isRead = true
    Object.assign(item, payload)
    item.status = resolveNotificationStatus(item)
    unreadCount.value = Math.max(0, unreadCount.value - 1)

    const nextUpdating = new Set(updatingIds.value)
    nextUpdating.add(id)
    updatingIds.value = nextUpdating

    try {
      const updated = await NotificationApi.update(item.id, payload, { silentError: true })
      if (updated && typeof updated === 'object') {
        Object.assign(item, normalizeNotification({ ...item, ...updated }))
      }
    } catch (error) {
      if (!isCanceledError(error)) {
        Object.assign(item, snapshot)
        unreadCount.value += 1
        logger.error('notificationStore', 'Failed to mark notification as read', error)
      }
    } finally {
      const cleaned = new Set(updatingIds.value)
      cleaned.delete(id)
      updatingIds.value = cleaned
    }
  }

  async function handleClick(notification) {
    if (!notification) return
    await markAsRead(notification.id)

    const handler = getHandler(notification.type || notification.notification_type)
    if (handler) {
      await handler.handle(notification)
      return
    }

    openModal(NotificationModalType.ANNOUNCEMENT, notification)
  }

  function openModal(type, notification) {
    modal.type = type
    modal.notification = notification
    modal.visible = true
  }

  function closeModal() {
    modal.visible = false
    modal.type = null
    modal.notification = null
  }

  async function markAllAsRead() {
    try {
      await NotificationApi.markAllRead({ silentError: true })
      notifications.value.forEach((item) => {
        item.isRead = true
      })
      unreadCount.value = 0
    } catch (error) {
      if (!isCanceledError(error)) {
        logger.error('notificationStore', 'Failed to mark all notifications as read', error)
      }
    }
  }

  async function deleteNotification(id) {
    try {
      await NotificationApi.delete(id, { silentError: true })
      const target = notifications.value.find((n) => n.id === id)
      notifications.value = notifications.value.filter((n) => n.id !== id)
      if (target && !target.isRead) {
        unreadCount.value = Math.max(0, unreadCount.value - 1)
      }
    } catch (error) {
      if (!isCanceledError(error)) {
        logger.error('notificationStore', 'Failed to delete notification', error)
      }
    }
  }

  function reset() {
    notificationList.reset()
    unreadCount.value = 0
    updatingIds.value = new Set()
    closeModal()
  }

  return {
    notifications,
    unreadCount,
    isLoading,
    isLoadingMore,
    totalItems,
    hasMore,
    updatingIds,
    modal,
    fetchUnreadCount,
    fetchInitial,
    loadMore,
    markAsRead,
    markAllAsRead,
    deleteNotification,
    handleClick,
    openModal,
    closeModal,
    reset,
  }
})

export default useNotificationStore

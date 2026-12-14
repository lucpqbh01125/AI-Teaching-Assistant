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
import { translate } from '@/plugins/i18n'
import ToastService from '@/services/toast.service'
import { extractApiErrorMessage, isCanceledError } from '@/utils/error'
import { createInvalidResponseError, parseStrictNonNegativeInteger } from '@/utils/list'
import { logger } from '@/utils/logger'
import { SyncEvent, useMultiTabSync } from '@/modules/Notification/composables/useMultiTabSync'

export const useNotificationStore = defineStore('notification', () => {
  const unreadCount = ref(0)
  const updatingIds = ref(new Set())
  const deletingIds = ref(new Set())
  const isMarkingAll = ref(false)

  // Optimistic mutation vs refetch race tracking (Rule 1.2)
  let mutationSeq = 0
  let sessionEpoch = 0
  let unreadRequestId = 0
  let unreadAbortController = null
  const pendingMarkReadMap = new Map() // String(id) -> { payload, seq }
  const completedReadSeqMap = new Map() // String(id) -> seq
  const tabSync = useMultiTabSync()
  let tabSyncInitialized = false

  function broadcastSync(event, payload) {
    if (!tabSyncInitialized) {
      tabSync.init()
      tabSyncInitialized = true
    }
    tabSync.broadcast(event, payload)
  }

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
  const error = notificationList.error

  function applyOptimisticOverlay(fetchStartedAtSeq) {
    let overlayReadAdjustments = 0
    notifications.value = notifications.value.map((item) => {
      const idKey = String(item.id)
      const pending = pendingMarkReadMap.get(idKey)
      const completedSeq = completedReadSeqMap.get(idKey)
      const shouldOverlay =
        Boolean(pending) || (completedSeq !== undefined && completedSeq > fetchStartedAtSeq)

      if (!shouldOverlay || item.isRead) {
        return item
      }
      overlayReadAdjustments += 1
      const overlayPayload = pending?.payload || buildMarkReadPayload(item)
      const merged = {
        ...item,
        ...overlayPayload,
        isRead: true,
      }
      merged.status = resolveNotificationStatus(merged)
      return merged
    })
    return overlayReadAdjustments
  }

  async function fetchUnreadCount() {
    const fetchStartedAtSeq = mutationSeq
    const currentEpoch = sessionEpoch
    const requestId = ++unreadRequestId

    if (unreadAbortController) {
      unreadAbortController.abort()
    }
    unreadAbortController = typeof AbortController !== 'undefined' ? new AbortController() : null

    try {
      const stats = await NotificationApi.getStats({
        silentError: true,
        signal: unreadAbortController?.signal,
      })
      if (currentEpoch !== sessionEpoch || requestId !== unreadRequestId) {
        return unreadCount.value
      }
      if (!stats || typeof stats !== 'object' || Array.isArray(stats)) {
        throw createInvalidResponseError('Invalid notification stats payload')
      }
      const count = parseStrictNonNegativeInteger(stats.unread_count)
      if (count === null) {
        throw createInvalidResponseError('Invalid unread_count in notification stats')
      }

      // Subtract pending/just-completed optimistic reads that started after or during this GET
      let optimisticDelta = pendingMarkReadMap.size
      for (const seq of completedReadSeqMap.values()) {
        if (seq > fetchStartedAtSeq) {
          optimisticDelta += 1
        }
      }
      const reconciled = Math.max(0, count - optimisticDelta)
      unreadCount.value = reconciled
      return reconciled
    } catch (err) {
      if (!isCanceledError(err) && currentEpoch === sessionEpoch) {
        logger.warn('notificationStore', 'Failed to refresh unread count', err)
      }
      return unreadCount.value
    }
  }

  async function fetchInitial() {
    const fetchStartedAtSeq = mutationSeq
    const [listResult] = await Promise.all([notificationList.fetch(), fetchUnreadCount()])
    if (listResult) {
      applyOptimisticOverlay(fetchStartedAtSeq)
    }
  }

  async function loadMore() {
    const fetchStartedAtSeq = mutationSeq
    const result = await notificationList.loadMore()
    if (result) {
      applyOptimisticOverlay(fetchStartedAtSeq)
    }
  }

  async function markAsRead(id) {
    if (id === null || id === undefined) return
    const idKey = String(id)
    const item = notifications.value.find((notification) => String(notification.id) === idKey)
    if (!item || item.isRead || updatingIds.value.has(idKey) || pendingMarkReadMap.has(idKey)) {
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

    const currentEpoch = sessionEpoch
    const seq = ++mutationSeq
    pendingMarkReadMap.set(idKey, { payload, seq })

    item.isRead = true
    Object.assign(item, payload)
    item.status = resolveNotificationStatus(item)

    const didDecrement = unreadCount.value > 0
    if (didDecrement) {
      unreadCount.value = Math.max(0, unreadCount.value - 1)
    }

    const nextUpdating = new Set(updatingIds.value)
    nextUpdating.add(idKey)
    updatingIds.value = nextUpdating

    try {
      const updated = await NotificationApi.update(id, payload, { silentError: true })
      if (currentEpoch !== sessionEpoch) return
      pendingMarkReadMap.delete(idKey)
      completedReadSeqMap.set(idKey, ++mutationSeq)

      // Reconcile against LIVE reactive item by normalized id (not stale closure reference)
      const liveItem = notifications.value.find((n) => String(n.id) === idKey)
      if (liveItem && updated && typeof updated === 'object') {
        Object.assign(liveItem, normalizeNotification({ ...liveItem, ...updated }))
      }
      broadcastSync(SyncEvent.NOTIFICATION_READ, { id: item.id, unreadCount: unreadCount.value })
    } catch (err) {
      if (currentEpoch !== sessionEpoch) return
      pendingMarkReadMap.delete(idKey)
      if (!isCanceledError(err)) {
        // Do not roll back if server already confirmed read (e.g. concurrent markAllAsRead)
        if (!completedReadSeqMap.has(idKey)) {
          const liveItem = notifications.value.find((n) => String(n.id) === idKey)
          if (liveItem) {
            Object.assign(liveItem, snapshot)
          }
          if (didDecrement) {
            unreadCount.value += 1
          }
        }
        logger.error('notificationStore', 'Failed to mark notification as read', err)
        ToastService.error(extractApiErrorMessage(err, translate('errors.unexpected')))
      }
    } finally {
      if (currentEpoch === sessionEpoch) {
        const cleaned = new Set(updatingIds.value)
        cleaned.delete(idKey)
        updatingIds.value = cleaned
      }
    }
  }

  function applyRemoteMarkRead(id, remoteUnreadCount = undefined) {
    if (id === null || id === undefined) return
    const idKey = String(id)
    const liveItem = notifications.value.find((n) => String(n.id) === idKey)
    if (liveItem && !liveItem.isRead) {
      const payload = buildMarkReadPayload(liveItem)
      if (payload) {
        Object.assign(liveItem, payload)
      }
      liveItem.isRead = true
      liveItem.status = resolveNotificationStatus(liveItem)
    }
    completedReadSeqMap.set(idKey, ++mutationSeq)
    pendingMarkReadMap.delete(idKey)

    const parsedCount = parseStrictNonNegativeInteger(remoteUnreadCount)
    if (parsedCount !== null) {
      unreadCount.value = parsedCount
    } else if (liveItem) {
      unreadCount.value = Math.max(0, unreadCount.value - 1)
    }
  }

  function applyRemoteMarkAllRead() {
    const seq = ++mutationSeq
    notifications.value.forEach((item) => {
      const payload = buildMarkReadPayload(item)
      if (payload) {
        Object.assign(item, payload)
      }
      item.isRead = true
      item.status = resolveNotificationStatus(item)
      completedReadSeqMap.set(String(item.id), seq)
    })
    pendingMarkReadMap.clear()
    unreadCount.value = 0
  }

  async function handleClick(notification) {
    if (!notification || notification.id === null || notification.id === undefined) return
    // Non-blocking optimistic mark-as-read so UI modal/navigation opens immediately (Rule 1.2)
    void markAsRead(notification.id)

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
    if (isMarkingAll.value) return
    const currentEpoch = sessionEpoch
    isMarkingAll.value = true
    try {
      await NotificationApi.markAllRead({ silentError: true })
      if (currentEpoch !== sessionEpoch) return
      applyRemoteMarkAllRead()
      broadcastSync(SyncEvent.MARK_ALL_READ, {})
    } catch (err) {
      if (currentEpoch !== sessionEpoch) return
      if (!isCanceledError(err)) {
        logger.error('notificationStore', 'Failed to mark all notifications as read', err)
        ToastService.error(extractApiErrorMessage(err, translate('errors.unexpected')))
      }
    } finally {
      if (currentEpoch === sessionEpoch) {
        isMarkingAll.value = false
      }
    }
  }

  async function deleteNotification(id) {
    if (id === null || id === undefined) return
    const idKey = String(id)
    if (deletingIds.value.has(idKey)) return

    const currentEpoch = sessionEpoch
    const nextDeleting = new Set(deletingIds.value)
    nextDeleting.add(idKey)
    deletingIds.value = nextDeleting

    try {
      await NotificationApi.delete(id, { silentError: true })
      if (currentEpoch !== sessionEpoch) return
      const target = notifications.value.find((n) => String(n.id) === idKey)
      notifications.value = notifications.value.filter((n) => String(n.id) !== idKey)
      totalItems.value = Math.max(0, totalItems.value - 1)
      pendingMarkReadMap.delete(idKey)
      completedReadSeqMap.delete(idKey)
      if (target && !target.isRead) {
        unreadCount.value = Math.max(0, unreadCount.value - 1)
      }
      if (modal.visible && String(modal.notification?.id) === idKey) {
        closeModal()
      }
    } catch (err) {
      if (currentEpoch !== sessionEpoch) return
      if (!isCanceledError(err)) {
        logger.error('notificationStore', 'Failed to delete notification', err)
        ToastService.error(extractApiErrorMessage(err, translate('errors.unexpected')))
      }
    } finally {
      if (currentEpoch === sessionEpoch) {
        const cleaned = new Set(deletingIds.value)
        cleaned.delete(idKey)
        deletingIds.value = cleaned
      }
    }
  }

  function reset() {
    sessionEpoch += 1
    unreadRequestId += 1
    if (unreadAbortController) {
      unreadAbortController.abort()
      unreadAbortController = null
    }
    notificationList.reset()
    unreadCount.value = 0
    updatingIds.value = new Set()
    deletingIds.value = new Set()
    isMarkingAll.value = false
    pendingMarkReadMap.clear()
    completedReadSeqMap.clear()
    mutationSeq = 0
    closeModal()
  }

  return {
    notifications,
    unreadCount,
    isLoading,
    isLoadingMore,
    isMarkingAll,
    totalItems,
    hasMore,
    error,
    updatingIds,
    deletingIds,
    modal,
    fetchUnreadCount,
    fetchInitial,
    loadMore,
    markAsRead,
    markAllAsRead,
    applyRemoteMarkRead,
    applyRemoteMarkAllRead,
    deleteNotification,
    handleClick,
    openModal,
    closeModal,
    reset,
  }
})

export default useNotificationStore

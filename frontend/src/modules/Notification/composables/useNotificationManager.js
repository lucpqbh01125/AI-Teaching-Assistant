import { onBeforeUnmount, onMounted, watch } from 'vue'

import NotificationApi from '@/api/Notification'
import { useAbortController } from '@/composables'
import { PAGINATION } from '@/constants'
import { normalizeNotification } from '@/modules/Notification/normalizer'
import { translate } from '@/plugins/i18n'
import { useNotificationStore } from '@/stores'
import { isCanceledError } from '@/utils/error'
import { buildListParams, normalizeListResponse, parseStrictNonNegativeNumber } from '@/utils/list'
import { logger } from '@/utils/logger'

import { SyncEvent, useMultiTabSync } from './useMultiTabSync'
import { useNotificationAudio } from './useNotificationAudio'
import { useSystemNotification } from './useSystemNotification'
import { useTabAttention } from './useTabAttention'

// Module-level deduplication across remounts
const dispatchedIds = new Set()
let isInitialized = false

export function useNotificationManager() {
  const store = useNotificationStore()
  const tabAttention = useTabAttention()
  const systemNoti = useSystemNotification()
  const audio = useNotificationAudio()
  const sync = useMultiTabSync()
  const { newSignal, abort } = useAbortController()

  let skipFirst = true
  let isSyncingFromBroadcast = false
  let isUnmounted = false
  let ownsSingleton = false
  let stopWatch = null

  async function fetchLatest(limit) {
    const signal = newSignal()
    try {
      const params = buildListParams({ skip: PAGINATION.DEFAULT_SKIP, limit })
      const res = await NotificationApi.getList(params, { signal, silentError: true })
      if (signal.aborted || isUnmounted) return []
      const { items } = normalizeListResponse(res, 'notifications')
      return items.map(normalizeNotification).filter(Boolean)
    } catch (error) {
      if (!isCanceledError(error)) {
        logger.warn('useNotificationManager', 'Failed to fetch latest notifications', error)
      }
      return []
    }
  }

  async function dispatch(notification) {
    if (isUnmounted || !notification?.id || dispatchedIds.has(notification.id)) {
      return
    }
    dispatchedIds.add(notification.id)

    const title = notification.title || translate('app.name')
    const body = notification.message || ''

    tabAttention.addMessage(body || title)
    await audio.play()
    if (isUnmounted) return
    await systemNoti.show({
      title,
      body,
      tag: `${notification.type || 'notification'}-${notification.id}`,
      notification,
    })
  }

  async function onCountIncreased(newCount, oldCount) {
    if (isUnmounted) return
    tabAttention.update(newCount)

    const delta = Math.max(1, Math.min(newCount - oldCount, 5))
    const latest = await fetchLatest(delta)
    if (isUnmounted) return

    let dispatched = false
    for (const item of latest) {
      if (!item.isRead) {
        await dispatch(item)
        if (isUnmounted) return
        dispatched = true
      }
    }

    if (!dispatched) {
      tabAttention.addMessage(translate('errors.newNotificationsCount', { count: newCount }))
    }

    sync.broadcast(SyncEvent.UNREAD_COUNT, { count: newCount })
  }

  function handleVisibilityChange() {
    if (typeof document !== 'undefined' && !document.hidden) {
      tabAttention.stopFlash()
    }
  }

  function setup() {
    if (isInitialized) {
      return null
    }
    isInitialized = true
    ownsSingleton = true

    sync.init()

    sync.on(SyncEvent.UNREAD_COUNT, (payload) => {
      const parsedCount = parseStrictNonNegativeNumber(payload?.count)
      if (parsedCount === null) return
      isSyncingFromBroadcast = true
      store.unreadCount = parsedCount
      tabAttention.update(parsedCount)
      Promise.resolve().then(() => {
        isSyncingFromBroadcast = false
      })
    })

    sync.on(SyncEvent.NOTIFICATION_READ, (payload) => {
      if (payload?.id === null || payload?.id === undefined) return
      isSyncingFromBroadcast = true
      store.applyRemoteMarkRead(payload.id, payload.unreadCount)
      tabAttention.update(store.unreadCount)
      Promise.resolve().then(() => {
        isSyncingFromBroadcast = false
      })
    })

    sync.on(SyncEvent.MARK_ALL_READ, () => {
      isSyncingFromBroadcast = true
      store.applyRemoteMarkAllRead()
      tabAttention.stopFlash()
      Promise.resolve().then(() => {
        isSyncingFromBroadcast = false
      })
    })

    document.addEventListener('visibilitychange', handleVisibilityChange)
    window.addEventListener('focus', tabAttention.stopFlash)

    return watch(
      () => store.unreadCount,
      async (newCount, oldCount) => {
        if (skipFirst) {
          skipFirst = false
          tabAttention.update(newCount)
          return
        }
        if (isSyncingFromBroadcast) {
          tabAttention.update(newCount)
          return
        }
        if (newCount > oldCount) {
          await onCountIncreased(newCount, oldCount)
        } else {
          tabAttention.update(newCount)
        }
      },
    )
  }

  onMounted(() => {
    isUnmounted = false
    stopWatch = setup()
  })

  onBeforeUnmount(() => {
    isUnmounted = true
    abort()
    stopWatch?.()
    stopWatch = null
    if (!ownsSingleton) return
    document.removeEventListener('visibilitychange', handleVisibilityChange)
    window.removeEventListener('focus', tabAttention.stopFlash)
    tabAttention.destroy()
    systemNoti.destroy()
    audio.destroy()
    sync.destroy()
    ownsSingleton = false
    isInitialized = false
    dispatchedIds.clear()
  })

  return {
    requestPermission: systemNoti.requestPermission,
    dispatch,
  }
}

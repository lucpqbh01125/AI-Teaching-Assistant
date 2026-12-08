import { onBeforeUnmount, onMounted, watch } from 'vue'

import NotificationApi from '@/api/Notification'
import { PAGINATION } from '@/constants'
import { normalizeNotification } from '@/modules/Notification/normalizer'
import { useNotificationStore } from '@/stores'
import { buildListParams, normalizeListResponse } from '@/utils/list'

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

  let skipFirst = true
  let stopWatch = null

  async function fetchLatest(limit) {
    try {
      const params = buildListParams({ skip: PAGINATION.DEFAULT_SKIP, limit })
      const res = await NotificationApi.getList(params, { silentError: true })
      const { items } = normalizeListResponse(res, 'notifications')
      return items.map(normalizeNotification).filter(Boolean)
    } catch {
      return []
    }
  }

  async function dispatch(notification) {
    if (!notification?.id || dispatchedIds.has(notification.id)) {
      return
    }
    dispatchedIds.add(notification.id)

    const title = notification.title || 'AI Teaching Assistant'
    const body = notification.message || ''

    tabAttention.addMessage(body || title)
    await audio.play()
    await systemNoti.show({
      title,
      body,
      tag: `${notification.type || 'notification'}-${notification.id}`,
      notification,
    })
  }

  async function onCountIncreased(newCount, oldCount) {
    tabAttention.update(newCount)

    const delta = Math.max(1, Math.min(newCount - oldCount, 5))
    const latest = await fetchLatest(delta)
    let dispatched = false

    for (const item of latest) {
      if (!item.isRead) {
        await dispatch(item)
        dispatched = true
      }
    }

    if (!dispatched) {
      tabAttention.addMessage(`You have ${newCount} new notifications`)
    }

    sync.broadcast(SyncEvent.UNREAD_COUNT, { count: newCount })
  }

  function setup() {
    if (isInitialized) {
      return null
    }
    isInitialized = true

    sync.init()

    sync.on(SyncEvent.UNREAD_COUNT, ({ count }) => {
      store.unreadCount = count
      tabAttention.update(count)
    })

    sync.on(SyncEvent.MARK_ALL_READ, () => {
      store.unreadCount = 0
      tabAttention.stopFlash()
    })

    document.addEventListener('visibilitychange', tabAttention.stopFlash)
    window.addEventListener('focus', tabAttention.stopFlash)

    return watch(
      () => store.unreadCount,
      async (newCount, oldCount) => {
        if (skipFirst) {
          skipFirst = false
          tabAttention.update(newCount)
          return
        }
        if (newCount > oldCount) {
          await onCountIncreased(newCount, oldCount)
        } else {
          tabAttention.update(newCount)
        }
      }
    )
  }

  onMounted(() => {
    stopWatch = setup()
  })

  onBeforeUnmount(() => {
    stopWatch?.()
    stopWatch = null
    document.removeEventListener('visibilitychange', tabAttention.stopFlash)
    window.removeEventListener('focus', tabAttention.stopFlash)
    tabAttention.destroy()
    systemNoti.destroy()
    audio.destroy()
    sync.destroy()
    isInitialized = false
    dispatchedIds.clear()
  })

  return {
    requestPermission: systemNoti.requestPermission,
    dispatch,
  }
}

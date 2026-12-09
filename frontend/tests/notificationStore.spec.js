import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import NotificationApi from '@/api/Notification'
import { useListQuery } from '@/composables/useListQuery'
import ToastService from '@/services/toast.service'
import { useNotificationStore } from '@/stores/modules/notification'

function deferred() {
  let resolve
  let reject
  const promise = new Promise((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}

describe('Rule 1.2 & 1.3: Notification optimistic mutation race condition & rollback', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.restoreAllMocks()
  })

  it('stale GET refetch does not overwrite an in-flight optimistic markAsRead', async () => {
    const store = useNotificationStore()
    const putDeferred = deferred()
    const getListDeferred = deferred()
    const getStatsDeferred = deferred()

    vi.spyOn(NotificationApi, 'update').mockReturnValue(putDeferred.promise)
    vi.spyOn(NotificationApi, 'getList').mockReturnValue(getListDeferred.promise)
    vi.spyOn(NotificationApi, 'getStats').mockReturnValue(getStatsDeferred.promise)

    store.notifications = [
      {
        id: 101,
        type: 'event',
        notification_type: 'event',
        title: 'Lecture Soon',
        message: 'Starts in 15m',
        event_status: 'unread',
        status: 'unread',
        isRead: false,
      },
    ]
    store.unreadCount = 1

    // Start optimistic PUT
    const markPromise = store.markAsRead(101)
    expect(store.notifications[0].isRead).toBe(true)
    expect(store.unreadCount).toBe(0)

    // Concurrent stale GET arrives while PUT is still in flight
    const fetchPromise = store.fetchInitial()
    getListDeferred.resolve({
      total: 1,
      notifications: [
        {
          id: 101,
          notification_type: 'event',
          title: 'Lecture Soon',
          message: 'Starts in 15m',
          event_status: 'unread',
        },
      ],
    })
    getStatsDeferred.resolve({ unread_count: 1 })
    await fetchPromise

    // Optimistic state MUST survive stale GET!
    expect(store.notifications[0].isRead).toBe(true)
    expect(store.unreadCount).toBe(0)

    putDeferred.resolve({
      id: 101,
      notification_type: 'event',
      event_status: 'read',
    })
    await markPromise

    expect(store.notifications[0].isRead).toBe(true)
    expect(store.unreadCount).toBe(0)
  })

  it('failed markAsRead rolls back live item and unreadCount and shows error toast (no silent error)', async () => {
    const store = useNotificationStore()
    const toastSpy = vi.spyOn(ToastService, 'error').mockImplementation(() => {})
    vi.spyOn(NotificationApi, 'update').mockRejectedValue(new Error('Server 500'))

    store.notifications = [
      {
        id: 202,
        type: 'event',
        notification_type: 'event',
        title: 'Reminder',
        message: 'Check syllabus',
        event_status: 'unread',
        status: 'unread',
        isRead: false,
      },
    ]
    store.unreadCount = 1

    await store.markAsRead(202)

    expect(store.notifications[0].isRead).toBe(false)
    expect(store.unreadCount).toBe(1)
    expect(toastSpy).toHaveBeenCalledTimes(1)
  })

  it('deleteNotification closes active modal if the open notification was deleted', async () => {
    const store = useNotificationStore()
    vi.spyOn(NotificationApi, 'delete').mockResolvedValue({ message: 'Deleted' })

    const item = {
      id: 303,
      type: 'general',
      notification_type: 'general',
      title: 'Notice',
      message: 'Body',
      general_status: 'pending',
      status: 'pending',
      isRead: false,
    }
    store.notifications = [item]
    store.totalItems = 1
    store.unreadCount = 1
    store.openModal('announcement', item)
    expect(store.modal.visible).toBe(true)

    await store.deleteNotification(303)

    expect(store.notifications).toHaveLength(0)
    expect(store.totalItems).toBe(0)
    expect(store.unreadCount).toBe(0)
    expect(store.modal.visible).toBe(false)
  })
})

describe('useListQuery loadMore preemption regression (H9)', () => {
  it('resets loadingMore when fetch() interrupts an in-flight loadMore()', async () => {
    const loadMoreDeferred = deferred()
    let callCount = 0

    const list = useListQuery({
      limit: 2,
      fetcher: (params) => {
        callCount += 1
        if (callCount === 1) {
          return Promise.resolve({ items: [{ id: 1 }, { id: 2 }], total: 4 })
        }
        if (params.skip === 2) {
          return loadMoreDeferred.promise
        }
        return Promise.resolve({ items: [{ id: 10 }], total: 1 })
      },
    })

    await list.fetch()
    expect(list.hasMore.value).toBe(true)

    // Start loadMore, then interrupt with a fresh fetch()
    const loadMorePromise = list.loadMore()
    expect(list.loadingMore.value).toBe(true)

    await list.fetch()
    expect(list.loadingMore.value).toBe(false)
    expect(list.items.value).toEqual([{ id: 10 }])

    loadMoreDeferred.resolve({ items: [{ id: 3 }, { id: 4 }], total: 4 })
    await loadMorePromise

    expect(list.loadingMore.value).toBe(false)
    expect(list.items.value).toEqual([{ id: 10 }])
  })

  it('M2: isEmpty remains false until initial fetch completes (no empty-state flash)', async () => {
    const list = useListQuery({
      fetcher: () => Promise.resolve({ items: [], total: 0 }),
    })
    expect(list.hasLoaded.value).toBe(false)
    expect(list.isEmpty.value).toBe(false)

    await list.fetch()
    expect(list.hasLoaded.value).toBe(true)
    expect(list.isEmpty.value).toBe(true)
  })
})

describe('H2: Notification sessionEpoch guard across logout/reset', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.restoreAllMocks()
  })

  it('ignores in-flight markAsRead failure after store.reset() on logout', async () => {
    const store = useNotificationStore()
    const putDeferred = deferred()
    const toastSpy = vi.spyOn(ToastService, 'error').mockImplementation(() => {})
    vi.spyOn(NotificationApi, 'update').mockReturnValue(putDeferred.promise)

    store.notifications = [
      {
        id: 404,
        type: 'event',
        notification_type: 'event',
        title: 'Soon',
        message: 'Body',
        event_status: 'unread',
        status: 'unread',
        isRead: false,
      },
    ]
    store.unreadCount = 1

    const markPromise = store.markAsRead(404)
    store.reset()
    putDeferred.reject(new Error('Network aborted on logout'))
    await markPromise

    expect(store.unreadCount).toBe(0)
    expect(toastSpy).not.toHaveBeenCalled()
  })
})

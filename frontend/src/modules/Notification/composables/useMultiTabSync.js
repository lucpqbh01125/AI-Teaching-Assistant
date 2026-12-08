const CHANNEL_NAME = 'ai_teaching_assistant_noti_sync'

export const SyncEvent = Object.freeze({
  UNREAD_COUNT: 'UNREAD_COUNT',
  MARK_ALL_READ: 'MARK_ALL_READ',
  NOTIFICATION_READ: 'NOTIFICATION_READ',
})

export function useMultiTabSync() {
  let channel = null
  const handlers = new Map()

  function init() {
    if (typeof window === 'undefined' || !('BroadcastChannel' in window)) {
      return
    }
    if (channel) {
      return
    }
    channel = new BroadcastChannel(CHANNEL_NAME)
    channel.onmessage = ({ data }) => {
      handlers.get(data?.type)?.(data?.payload ?? null)
    }
  }

  function broadcast(type, payload = null) {
    channel?.postMessage({ type, payload })
  }

  function on(type, fn) {
    handlers.set(type, fn)
    return () => handlers.delete(type)
  }

  function destroy() {
    channel?.close()
    channel = null
    handlers.clear()
  }

  return { init, broadcast, on, destroy }
}

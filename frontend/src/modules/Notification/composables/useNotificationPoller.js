import { onBeforeUnmount, onMounted } from 'vue'
import { useAuthStore, useNotificationStore } from '@/stores'

const POLL_INTERVAL_MS = 15_000

export function useNotificationPoller() {
  const authStore = useAuthStore()
  const notificationStore = useNotificationStore()
  let timer = null

  function poll() {
    if (!authStore.isAuthenticated) {
      return
    }
    notificationStore.fetchUnreadCount()
  }

  function start() {
    if (timer !== null) {
      return
    }
    poll()
    timer = setInterval(poll, POLL_INTERVAL_MS)
  }

  function stop() {
    if (timer !== null) {
      clearInterval(timer)
      timer = null
    }
  }

  onMounted(start)
  onBeforeUnmount(stop)

  return { start, stop }
}

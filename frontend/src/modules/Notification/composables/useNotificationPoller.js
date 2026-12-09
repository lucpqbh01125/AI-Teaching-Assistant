import { onBeforeUnmount, onMounted } from 'vue'
import { useAuthStore, useNotificationStore } from '@/stores'

const POLL_INTERVAL_MS = 15_000

export function useNotificationPoller() {
  const authStore = useAuthStore()
  const notificationStore = useNotificationStore()
  let timer = null
  let isPolling = false
  let isUnmounted = false

  async function poll() {
    if (isUnmounted || isPolling || !authStore.isAuthenticated) {
      return
    }
    if (typeof document !== 'undefined' && document.hidden) {
      return
    }
    isPolling = true
    try {
      await notificationStore.fetchUnreadCount()
    } finally {
      isPolling = false
    }
  }

  function startTimer() {
    if (timer !== null) {
      return
    }
    timer = setInterval(poll, POLL_INTERVAL_MS)
  }

  function stopTimer() {
    if (timer !== null) {
      clearInterval(timer)
      timer = null
    }
  }

  function handleVisibilityChange() {
    if (typeof document === 'undefined') return
    if (document.hidden) {
      stopTimer()
    } else {
      void poll()
      startTimer()
    }
  }

  function start() {
    isUnmounted = false
    if (typeof document === 'undefined' || !document.hidden) {
      void poll()
      startTimer()
    }
    if (typeof document !== 'undefined') {
      document.addEventListener('visibilitychange', handleVisibilityChange)
    }
  }

  function stop() {
    isUnmounted = true
    stopTimer()
    if (typeof document !== 'undefined') {
      document.removeEventListener('visibilitychange', handleVisibilityChange)
    }
  }

  onMounted(start)
  onBeforeUnmount(stop)

  return { start, stop }
}

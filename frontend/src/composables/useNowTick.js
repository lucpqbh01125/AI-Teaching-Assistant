import { onBeforeUnmount, onMounted, ref } from 'vue'

/**
 * Reactive clock ref (`Date.now()`) updated periodically and when tab becomes visible.
 * Ensures relative timestamps (`formatTimeAgo`) stay fresh without timer/listener leaks.
 */
export function useNowTick(intervalMs = 60_000) {
  const nowTick = ref(Date.now())
  let timerId = null

  function tick() {
    nowTick.value = Date.now()
  }

  function startTimer() {
    if (timerId !== null) return
    timerId = setInterval(tick, intervalMs)
  }

  function stopTimer() {
    if (timerId !== null) {
      clearInterval(timerId)
      timerId = null
    }
  }

  function handleVisibilityChange() {
    if (typeof document === 'undefined') return
    if (document.hidden) {
      stopTimer()
    } else {
      tick()
      startTimer()
    }
  }

  onMounted(() => {
    if (typeof document === 'undefined' || !document.hidden) {
      startTimer()
    }
    if (typeof document !== 'undefined') {
      document.addEventListener('visibilitychange', handleVisibilityChange)
    }
  })

  onBeforeUnmount(() => {
    stopTimer()
    if (typeof document !== 'undefined') {
      document.removeEventListener('visibilitychange', handleVisibilityChange)
    }
  })

  return { nowTick, tick }
}

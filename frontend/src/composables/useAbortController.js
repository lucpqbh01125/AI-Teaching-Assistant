import { onBeforeUnmount } from 'vue'

/**
 * Race-safe AbortController lifecycle helper (Foxgo senior pattern).
 * Automatically aborts in-flight requests on replacement or component unmount.
 */
export function useAbortController({ autoCleanup = true } = {}) {
  let controller = null

  function abort() {
    if (controller) {
      controller.abort()
      controller = null
    }
  }

  function newSignal() {
    abort()
    controller = new AbortController()
    return controller.signal
  }

  if (autoCleanup) {
    onBeforeUnmount(abort)
  }

  return {
    newSignal,
    abort,
  }
}

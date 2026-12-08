/**
 * Recovers gracefully when a post-deploy client attempts to load an outdated
 * hashed JS chunk (Vite preload error, Vue Router dynamic import error, or
 * Safari MIME type mismatch on HTML 404 fallback). Uses sessionStorage to
 * guarantee at most one automatic reload per navigation path.
 */

const RELOAD_FLAG_KEY = 'app_stale_chunk_reloaded'

function isChunkLoadError(error) {
  const message = String(error?.message || error || '').toLowerCase()
  return (
    message.includes('failed to fetch dynamically imported module') ||
    message.includes('importing a module script failed') ||
    message.includes('loading chunk') ||
    message.includes('expected a javascript-or-wasm module script') ||
    message.includes('text/html')
  )
}

function reloadOnceForStaleChunk(targetPath) {
  if (typeof window === 'undefined') return
  try {
    const key = `${RELOAD_FLAG_KEY}:${targetPath || window.location.pathname}`
    if (window.sessionStorage.getItem(key)) {
      return
    }
    window.sessionStorage.setItem(key, '1')
    window.location.reload()
  } catch {
    window.location.reload()
  }
}

export function installStaleChunkReload(router) {
  if (typeof window === 'undefined') return

  window.addEventListener('vite:preloadError', (event) => {
    event.preventDefault()
    reloadOnceForStaleChunk(window.location.pathname)
  })

  window.addEventListener('unhandledrejection', (event) => {
    if (isChunkLoadError(event.reason)) {
      event.preventDefault()
      reloadOnceForStaleChunk(window.location.pathname)
    }
  })

  if (router?.onError) {
    router.onError((error, to) => {
      if (isChunkLoadError(error)) {
        reloadOnceForStaleChunk(to?.fullPath || window.location.pathname)
      }
    })
  }
}

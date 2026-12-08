import { computed, onBeforeUnmount, onMounted, reactive } from 'vue'
import { applyViewportDataset, resolveViewportProfile } from '@/modules/Responsive'

function readPositiveDimension(primary, fallback, defaultValue) {
  if (Number.isFinite(primary) && primary > 0) return primary
  if (Number.isFinite(fallback) && fallback > 0) return fallback
  return defaultValue
}

function readViewportSize() {
  if (typeof window === 'undefined') {
    return { width: 1280, height: 800 }
  }
  const width = readPositiveDimension(window.visualViewport?.width, window.innerWidth, 1280)
  const height = readPositiveDimension(window.visualViewport?.height, window.innerHeight, 800)
  return { width, height }
}

const initialSize = readViewportSize()
const viewportState = reactive(resolveViewportProfile(initialSize.width, initialSize.height))

let activeSubscribers = 0
let rafHandle = null

function syncViewportNow() {
  const { width, height } = readViewportSize()
  const nextProfile = resolveViewportProfile(width, height)
  Object.assign(viewportState, nextProfile)
  applyViewportDataset(nextProfile)
}

function scheduleViewportSync() {
  if (typeof window === 'undefined') return
  if (rafHandle !== null) return
  rafHandle = window.requestAnimationFrame(() => {
    rafHandle = null
    syncViewportNow()
  })
}

function bindGlobalListeners() {
  if (typeof window === 'undefined') return
  syncViewportNow()
  window.addEventListener('resize', scheduleViewportSync, { passive: true })
  window.addEventListener('orientationchange', scheduleViewportSync, { passive: true })
  window.visualViewport?.addEventListener('resize', scheduleViewportSync, { passive: true })
}

function unbindGlobalListeners() {
  if (typeof window === 'undefined') return
  if (rafHandle !== null) {
    window.cancelAnimationFrame(rafHandle)
    rafHandle = null
  }
  window.removeEventListener('resize', scheduleViewportSync)
  window.removeEventListener('orientationchange', scheduleViewportSync)
  window.visualViewport?.removeEventListener('resize', scheduleViewportSync)
}

/**
 * Shared Device Responsive Composable (iPhone 5 320px -> iPhone 18 Pro Max 440px+ -> Desktop):
 * Tracks CSS Viewport via requestAnimationFrame + visualViewport, syncs
 * `data-bp`, `data-vh`, `data-device`, `data-orientation`, `data-density` on `<html>`.
 */
export function useResponsive() {
  onMounted(() => {
    if (activeSubscribers === 0) bindGlobalListeners()
    activeSubscribers += 1
  })

  onBeforeUnmount(() => {
    activeSubscribers = Math.max(0, activeSubscribers - 1)
    if (activeSubscribers === 0) unbindGlobalListeners()
  })

  return {
    viewport: viewportState,
    width: computed(() => viewportState.width),
    height: computed(() => viewportState.height),
    tier: computed(() => viewportState.tier),
    heightTier: computed(() => viewportState.heightTier),
    orientation: computed(() => viewportState.orientation),
    density: computed(() => viewportState.density),
    gridColumns: computed(() => viewportState.gridColumns),
    isIphone5: computed(() => viewportState.isIphone5),
    isUltraCompact: computed(() => viewportState.isUltraCompact),
    isMobile: computed(() => viewportState.isMobile),
    isTablet: computed(() => viewportState.isTablet),
    isDesktop: computed(() => viewportState.isDesktop),
    isWideDesktop: computed(() => viewportState.isWideDesktop),
    isCompactWidth: computed(() => viewportState.isCompactWidth),
    isLargePhone: computed(() => viewportState.isLargePhone),
    isProMax: computed(() => viewportState.isProMax),
    isShortHeight: computed(() => viewportState.isShortHeight),
    isLandscapeMobile: computed(() => viewportState.isLandscapeMobile),
    matchedGroup: computed(() => viewportState.matchedGroup),
  }
}

export default useResponsive

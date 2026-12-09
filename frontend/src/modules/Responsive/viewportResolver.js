import {
  BASE_ROOT_FONT_SIZE_PX,
  IPHONE_VIEWPORT_GROUPS,
  RESPONSIVE_BREAKPOINTS,
  VIEWPORT_HEIGHT_TIERS,
  VIEWPORT_TIERS,
} from '@/constants/responsive'

export function getRootFontSizePx() {
  if (typeof window === 'undefined' || typeof document === 'undefined') {
    return BASE_ROOT_FONT_SIZE_PX
  }
  const computed = Number.parseFloat(window.getComputedStyle(document.documentElement).fontSize)
  return Number.isFinite(computed) && computed > 0 ? computed : BASE_ROOT_FONT_SIZE_PX
}

export function pxToRem(px, rootFontSizePx = getRootFontSizePx()) {
  const numericPx = Number(px)
  const safePx = Number.isFinite(numericPx) ? numericPx : 0
  const numericRoot = Number(rootFontSizePx)
  const safeRoot =
    Number.isFinite(numericRoot) && numericRoot > 0 ? numericRoot : BASE_ROOT_FONT_SIZE_PX
  return `${Number((safePx / safeRoot).toFixed(4))}rem`
}

export function resolveViewportHeightTier(height) {
  const safeHeight = Math.max(0, Number(height) || 0)
  if (safeHeight <= RESPONSIVE_BREAKPOINTS.landscapeShortMaxHeightPx) {
    return VIEWPORT_HEIGHT_TIERS.LANDSCAPE_SHORT
  }
  if (safeHeight <= RESPONSIVE_BREAKPOINTS.iphone5MaxHeightPx) {
    return VIEWPORT_HEIGHT_TIERS.ULTRA_SHORT
  }
  if (safeHeight <= RESPONSIVE_BREAKPOINTS.shortViewportMaxHeightPx) {
    return VIEWPORT_HEIGHT_TIERS.SHORT
  }
  if (safeHeight >= RESPONSIVE_BREAKPOINTS.tallViewportMinHeightPx) {
    return VIEWPORT_HEIGHT_TIERS.TALL
  }
  return VIEWPORT_HEIGHT_TIERS.STANDARD
}

export function resolveViewportTier(width, height = 800) {
  const safeWidth = Math.max(0, Number(width) || 0)
  const safeHeight = Math.max(0, Number(height) || 0)

  if (
    safeWidth < RESPONSIVE_BREAKPOINTS.desktopMinPx &&
    safeHeight <= RESPONSIVE_BREAKPOINTS.landscapeShortMaxHeightPx &&
    safeWidth > safeHeight
  ) {
    return VIEWPORT_TIERS.LANDSCAPE_MOBILE
  }
  if (safeWidth >= RESPONSIVE_BREAKPOINTS.wideDesktopMinPx) return VIEWPORT_TIERS.WIDE_DESKTOP
  if (safeWidth >= RESPONSIVE_BREAKPOINTS.desktopMinPx) return VIEWPORT_TIERS.DESKTOP
  if (safeWidth >= RESPONSIVE_BREAKPOINTS.tabletMinPx) return VIEWPORT_TIERS.TABLET
  if (safeWidth >= RESPONSIVE_BREAKPOINTS.ultraProMaxMinPx) return VIEWPORT_TIERS.PHABLET
  if (safeWidth >= RESPONSIVE_BREAKPOINTS.proMaxMinPx) return VIEWPORT_TIERS.PRO_MAX
  if (safeWidth >= RESPONSIVE_BREAKPOINTS.maxMinPx) return VIEWPORT_TIERS.MAX
  if (safeWidth >= RESPONSIVE_BREAKPOINTS.largeMinPx) return VIEWPORT_TIERS.LARGE
  if (safeWidth >= RESPONSIVE_BREAKPOINTS.proMinPx) return VIEWPORT_TIERS.PRO
  if (safeWidth >= RESPONSIVE_BREAKPOINTS.standardMinPx) return VIEWPORT_TIERS.STANDARD
  if (safeWidth >= RESPONSIVE_BREAKPOINTS.smallMinPx) return VIEWPORT_TIERS.SMALL
  if (safeWidth >= RESPONSIVE_BREAKPOINTS.compactMinPx) return VIEWPORT_TIERS.COMPACT
  if (safeWidth > RESPONSIVE_BREAKPOINTS.iphone5MaxPx) return VIEWPORT_TIERS.ULTRA_COMPACT
  return VIEWPORT_TIERS.IPHONE_5
}

export function matchIphoneViewportGroup(width, height) {
  const safeWidth = Math.round(Number(width) || 0)
  const safeHeight = Math.round(Number(height) || 0)
  if (safeWidth >= RESPONSIVE_BREAKPOINTS.tabletMinPx || safeWidth > safeHeight) {
    return null
  }

  const exact = IPHONE_VIEWPORT_GROUPS.find(
    (group) => group.width === safeWidth && group.height === safeHeight,
  )
  if (exact) return exact

  let closest = null
  let smallestScore = Number.POSITIVE_INFINITY
  for (const group of IPHONE_VIEWPORT_GROUPS) {
    const score = Math.abs(group.width - safeWidth) * 3 + Math.abs(group.height - safeHeight)
    if (score < smallestScore) {
      smallestScore = score
      closest = group
    }
  }
  return closest
}

export function resolveGridColumns(tier) {
  switch (tier) {
    case VIEWPORT_TIERS.IPHONE_5:
    case VIEWPORT_TIERS.ULTRA_COMPACT:
      return 1
    case VIEWPORT_TIERS.COMPACT:
    case VIEWPORT_TIERS.SMALL:
    case VIEWPORT_TIERS.STANDARD:
    case VIEWPORT_TIERS.PRO:
    case VIEWPORT_TIERS.LARGE:
    case VIEWPORT_TIERS.MAX:
    case VIEWPORT_TIERS.PRO_MAX:
    case VIEWPORT_TIERS.PHABLET:
    case VIEWPORT_TIERS.TABLET:
      return 2
    default:
      return 4
  }
}

export function resolveViewportProfile(width, height) {
  const safeWidth = Math.max(0, Math.round(Number(width) || 0))
  const safeHeight = Math.max(0, Math.round(Number(height) || 0))
  const tier = resolveViewportTier(safeWidth, safeHeight)
  const heightTier = resolveViewportHeightTier(safeHeight)
  const isLandscapeMobile = tier === VIEWPORT_TIERS.LANDSCAPE_MOBILE
  const isDesktop = safeWidth >= RESPONSIVE_BREAKPOINTS.desktopMinPx && !isLandscapeMobile
  const isTablet =
    safeWidth >= RESPONSIVE_BREAKPOINTS.tabletMinPx &&
    safeWidth < RESPONSIVE_BREAKPOINTS.desktopMinPx &&
    !isLandscapeMobile
  const isMobile = !isDesktop && !isTablet
  const orientation = safeWidth > safeHeight ? 'landscape' : 'portrait'
  const isIphone5 = tier === VIEWPORT_TIERS.IPHONE_5
  const isUltraCompact = isIphone5 || tier === VIEWPORT_TIERS.ULTRA_COMPACT
  const isProMax =
    tier === VIEWPORT_TIERS.MAX ||
    tier === VIEWPORT_TIERS.PRO_MAX ||
    tier === VIEWPORT_TIERS.PHABLET

  return {
    width: safeWidth,
    height: safeHeight,
    tier,
    heightTier,
    orientation,
    isMobile,
    isTablet,
    isDesktop,
    isWideDesktop: tier === VIEWPORT_TIERS.WIDE_DESKTOP,
    isIphone5,
    isUltraCompact,
    isCompactWidth:
      isUltraCompact || tier === VIEWPORT_TIERS.COMPACT || tier === VIEWPORT_TIERS.SMALL,
    isLargePhone: tier === VIEWPORT_TIERS.LARGE || isProMax,
    isProMax,
    isShortHeight:
      heightTier === VIEWPORT_HEIGHT_TIERS.ULTRA_SHORT ||
      heightTier === VIEWPORT_HEIGHT_TIERS.SHORT ||
      heightTier === VIEWPORT_HEIGHT_TIERS.LANDSCAPE_SHORT,
    isLandscapeMobile,
    gridColumns: resolveGridColumns(tier),
    density: isUltraCompact ? 'compact' : isMobile ? 'comfortable' : 'regular',
    matchedGroup: matchIphoneViewportGroup(safeWidth, safeHeight),
  }
}

export function applyViewportDataset(profile) {
  if (typeof document === 'undefined' || !profile) return
  const root = document.documentElement
  root.dataset.bp = profile.tier
  root.dataset.vh = profile.heightTier
  root.dataset.orientation = profile.orientation
  root.dataset.density = profile.density
  root.dataset.device = profile.isDesktop
    ? 'desktop'
    : profile.isTablet
      ? 'tablet'
      : profile.isLandscapeMobile
        ? 'landscape-mobile'
        : 'mobile'
}

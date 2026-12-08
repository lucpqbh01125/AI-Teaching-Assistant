/**
 * Responsive Breakpoints & Full iPhone / Phone / Tablet / Desktop Viewport Catalog
 * Covers every device from iPhone 5 (320x568) through iPhone 18 Pro Max (440x956+)
 * and up to Wide Desktop (1440px+).
 *
 * Synced 1-to-1 with `src/assets/base/responsive.css` and `src/modules/Responsive/`.
 */

export const BASE_ROOT_FONT_SIZE_PX = 14
export const BROWSER_DEFAULT_FONT_SIZE_PX = 16

export const RESPONSIVE_BREAKPOINTS = Object.freeze({
  // --- Phone width tiers (CSS px; @media rem = px / 16) ---
  iphone5MaxPx: 320, // <= 320px — iPhone 5 / 5s / 5c / SE (1st gen) / Fold cover (280-320)
  ultraCompactMaxPx: 359, // 321-359px — Ultra-compact phones
  compactMinPx: 360, // 360x780 — iPhone 12 mini / compact Android
  smallMinPx: 375, // 375x667 (6/7/8/SE2/SE3) & 375x812 (X/XS/11 Pro/13 mini)
  standardMinPx: 390, // 390x844 — iPhone 12/13/14/16e/17e
  standardNewMinPx: 393, // 393x852 — iPhone 14 Pro/15/15 Pro/16
  proMinPx: 402, // 402x874 — iPhone 16 Pro/17/17 Pro/18 Pro
  largeMinPx: 414, // 414x736 (Plus) & 414x896 (XR/11/XS Max/11 Pro Max)
  airMinPx: 420, // 420x912 — iPhone Air
  maxMinPx: 428, // 428x926 — iPhone 12/13 Pro Max / 14 Plus
  maxNewMinPx: 430, // 430x932 — iPhone 14/15 Pro Max / 15/16 Plus
  proMaxMinPx: 440, // 440x956 — iPhone 16/17/18 Pro Max
  ultraProMaxMinPx: 460, // 460-767px — Large Pro Max / Phablets / Unfolded mini
  phabletMaxPx: 767,

  // --- Tablet & Desktop breakpoints ---
  tabletMinPx: 768, // 768-1023px — iPad Mini / Air / Split screen
  desktopMinPx: 1024, // 1024-1439px — Laptop / Desktop
  wideDesktopMinPx: 1440, // >= 1440px — Wide / 2K / 4K Desktop

  // --- Viewport height tiers ---
  landscapeShortMaxHeightPx: 500, // <= 500px — Phone landscape
  iphone5MaxHeightPx: 568, // <= 568px — iPhone 5 / SE1 height
  shortViewportMaxHeightPx: 744, // 569-744px — iPhone 6/7/8 (667), Plus (736)
  tallViewportMinHeightPx: 900, // >= 900px — iPhone Air / Max / 16-18 Pro Max (912-988+)
})

export const VIEWPORT_TIERS = Object.freeze({
  IPHONE_5: 'iphone-5', // <= 320px
  ULTRA_COMPACT: 'ultra-compact', // 321-359px
  COMPACT: 'compact', // 360-374px
  SMALL: 'small', // 375-389px
  STANDARD: 'standard', // 390-401px
  PRO: 'pro', // 402-413px
  LARGE: 'large', // 414-427px
  MAX: 'max', // 428-439px
  PRO_MAX: 'pro-max', // 440-479px (16/17/18 Pro Max)
  PHABLET: 'phablet', // 480-767px
  LANDSCAPE_MOBILE: 'landscape-mobile',
  TABLET: 'tablet', // 768-1023px
  DESKTOP: 'desktop', // 1024-1439px
  WIDE_DESKTOP: 'wide-desktop', // >= 1440px
})

export const VIEWPORT_HEIGHT_TIERS = Object.freeze({
  LANDSCAPE_SHORT: 'landscape-short', // <= 500px
  ULTRA_SHORT: 'ultra-short', // 501-568px (iPhone 5)
  SHORT: 'short', // 569-744px (iPhone 6/7/8/Plus)
  STANDARD: 'standard', // 745-899px
  TALL: 'tall', // >= 900px (Pro Max / Air)
})

export const IPHONE_VIEWPORT_GROUPS = Object.freeze([
  Object.freeze({
    id: 'iphone-5-320',
    label: 'iPhone 5 / SE (1st)',
    width: 320,
    height: 568,
    tier: VIEWPORT_TIERS.IPHONE_5,
    heightTier: VIEWPORT_HEIGHT_TIERS.ULTRA_SHORT,
    models: Object.freeze(['iPhone 5', 'iPhone 5s', 'iPhone 5c', 'iPhone SE (1st gen)']),
  }),
  Object.freeze({
    id: 'iphone-mini-360',
    label: 'iPhone 12 mini',
    width: 360,
    height: 780,
    tier: VIEWPORT_TIERS.COMPACT,
    heightTier: VIEWPORT_HEIGHT_TIERS.STANDARD,
    models: Object.freeze(['iPhone 12 mini']),
  }),
  Object.freeze({
    id: 'iphone-classic-375',
    label: 'iPhone 6/7/8/SE',
    width: 375,
    height: 667,
    tier: VIEWPORT_TIERS.SMALL,
    heightTier: VIEWPORT_HEIGHT_TIERS.SHORT,
    models: Object.freeze(['iPhone 6', 'iPhone 7', 'iPhone 8', 'iPhone SE (2nd/3rd)']),
  }),
  Object.freeze({
    id: 'iphone-notch-375',
    label: 'iPhone X / 13 mini',
    width: 375,
    height: 812,
    tier: VIEWPORT_TIERS.SMALL,
    heightTier: VIEWPORT_HEIGHT_TIERS.STANDARD,
    models: Object.freeze(['iPhone X', 'iPhone XS', 'iPhone 11 Pro', 'iPhone 13 mini']),
  }),
  Object.freeze({
    id: 'iphone-standard-390',
    label: 'iPhone 12/13/14',
    width: 390,
    height: 844,
    tier: VIEWPORT_TIERS.STANDARD,
    heightTier: VIEWPORT_HEIGHT_TIERS.STANDARD,
    models: Object.freeze(['iPhone 12', 'iPhone 13', 'iPhone 14', 'iPhone 16e', 'iPhone 17e']),
  }),
  Object.freeze({
    id: 'iphone-standard-new-393',
    label: 'iPhone 14 Pro / 15 / 16',
    width: 393,
    height: 852,
    tier: VIEWPORT_TIERS.STANDARD,
    heightTier: VIEWPORT_HEIGHT_TIERS.STANDARD,
    models: Object.freeze(['iPhone 14 Pro', 'iPhone 15', 'iPhone 15 Pro', 'iPhone 16']),
  }),
  Object.freeze({
    id: 'iphone-pro-402',
    label: 'iPhone 16/17/18 Pro',
    width: 402,
    height: 874,
    tier: VIEWPORT_TIERS.PRO,
    heightTier: VIEWPORT_HEIGHT_TIERS.STANDARD,
    models: Object.freeze(['iPhone 16 Pro', 'iPhone 17', 'iPhone 17 Pro', 'iPhone 18 Pro']),
  }),
  Object.freeze({
    id: 'iphone-plus-414',
    label: 'iPhone Plus',
    width: 414,
    height: 736,
    tier: VIEWPORT_TIERS.LARGE,
    heightTier: VIEWPORT_HEIGHT_TIERS.SHORT,
    models: Object.freeze(['iPhone 6 Plus', 'iPhone 7 Plus', 'iPhone 8 Plus']),
  }),
  Object.freeze({
    id: 'iphone-large-414',
    label: 'iPhone XR / 11 / XS Max',
    width: 414,
    height: 896,
    tier: VIEWPORT_TIERS.LARGE,
    heightTier: VIEWPORT_HEIGHT_TIERS.STANDARD,
    models: Object.freeze(['iPhone XR', 'iPhone 11', 'iPhone XS Max', 'iPhone 11 Pro Max']),
  }),
  Object.freeze({
    id: 'iphone-air-420',
    label: 'iPhone Air',
    width: 420,
    height: 912,
    tier: VIEWPORT_TIERS.LARGE,
    heightTier: VIEWPORT_HEIGHT_TIERS.TALL,
    models: Object.freeze(['iPhone Air']),
  }),
  Object.freeze({
    id: 'iphone-max-428',
    label: 'iPhone 12/13 Pro Max',
    width: 428,
    height: 926,
    tier: VIEWPORT_TIERS.MAX,
    heightTier: VIEWPORT_HEIGHT_TIERS.TALL,
    models: Object.freeze(['iPhone 12 Pro Max', 'iPhone 13 Pro Max', 'iPhone 14 Plus']),
  }),
  Object.freeze({
    id: 'iphone-max-new-430',
    label: 'iPhone 14/15 Pro Max',
    width: 430,
    height: 932,
    tier: VIEWPORT_TIERS.MAX,
    heightTier: VIEWPORT_HEIGHT_TIERS.TALL,
    models: Object.freeze(['iPhone 14 Pro Max', 'iPhone 15 Pro Max', 'iPhone 15/16 Plus']),
  }),
  Object.freeze({
    id: 'iphone-pro-max-440',
    label: 'iPhone 16/17/18 Pro Max',
    width: 440,
    height: 956,
    tier: VIEWPORT_TIERS.PRO_MAX,
    heightTier: VIEWPORT_HEIGHT_TIERS.TALL,
    models: Object.freeze(['iPhone 16 Pro Max', 'iPhone 17 Pro Max', 'iPhone 18 Pro Max']),
  }),
])

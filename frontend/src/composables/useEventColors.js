import { ref, reactive, computed, getCurrentInstance, onBeforeUnmount } from 'vue'
import {
  BASE_COLORS,
  DEFAULT_EVENT_COLOR,
  DEFAULT_EVENT_TYPE_COLORS,
  HEX_COLOR_REGEX,
  PRESET_EVENT_COLORS,
  STORAGE_KEYS,
} from '@/constants'
import { translate } from '@/plugins/i18n'
import { StorageService } from '@/services/storage.service'

function isValidHexColor(color) {
  return typeof color === 'string' && HEX_COLOR_REGEX.test(color.trim())
}

function sanitizeTypeClass(type) {
  return String(type || 'other')
    .toLowerCase()
    .trim()
    .replace(/[^a-z0-9-_]/g, '-')
}

function loadCustomColorsFromStorage() {
  const parsed = StorageService.getJson(STORAGE_KEYS.CUSTOM_EVENT_COLORS, null)
  if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) return {}

  const validated = {}
  for (const [key, color] of Object.entries(parsed)) {
    if (typeof key === 'string' && isValidHexColor(color)) {
      validated[key.toLowerCase().trim()] = color.trim()
    }
  }
  return validated
}

// Module-level singleton state so color updates stay synchronized across components
const typeColorMap = reactive({ ...DEFAULT_EVENT_TYPE_COLORS })
const customEventColors = reactive(loadCustomColorsFromStorage())
const availableColors = ref([...PRESET_EVENT_COLORS])

let activeObserver = null
let activeRetryTimer = null
let isApplyingStyles = false

function saveCustomColors(colors) {
  StorageService.setJson(STORAGE_KEYS.CUSTOM_EVENT_COLORS, colors)
}

function generateConsistentColor(eventType) {
  const palette = availableColors.value
  let hash = 0
  for (let i = 0; i < eventType.length; i += 1) {
    hash = (hash << 5) - hash + eventType.charCodeAt(i)
    hash &= hash
  }
  return palette[Math.abs(hash) % palette.length] || DEFAULT_EVENT_COLOR
}

export function useEventColors() {
  const getColorByType = (type) => {
    if (!type || typeof type !== 'string') return DEFAULT_EVENT_COLOR
    const normalized = type.toLowerCase().trim()
    if (!normalized) return DEFAULT_EVENT_COLOR

    if (customEventColors[normalized]) return customEventColors[normalized]
    if (typeColorMap[normalized]) return typeColorMap[normalized]

    // Pure deterministic fallback (no reactive/localStorage mutation during computed reads)
    return generateConsistentColor(normalized)
  }

  const isCustomEventType = (type) => {
    if (!type) return false
    return !typeColorMap[String(type).toLowerCase().trim()]
  }

  const setCustomColor = (type, color) => {
    if (!type || !isValidHexColor(color)) return false
    const normalized = String(type).toLowerCase().trim()
    customEventColors[normalized] = color.trim()
    saveCustomColors(customEventColors)
    injectDynamicCSS()
    return true
  }

  const removeCustomColor = (type) => {
    if (!type) return false
    const normalized = String(type).toLowerCase().trim()
    if (!customEventColors[normalized]) return false
    delete customEventColors[normalized]
    saveCustomColors(customEventColors)
    injectDynamicCSS()
    return true
  }

  const getAllUsedColors = computed(() => ({
    fixed: { ...typeColorMap },
    custom: { ...customEventColors },
  }))

  const validateHexColor = (value) => {
    if (!value) return true
    return isValidHexColor(value) || translate('calendar.validation.invalidHexColor')
  }

  const injectDynamicCSS = () => {
    const existing = document.getElementById('dynamic-event-colors')
    const merged = { ...typeColorMap, ...customEventColors }

    let cssRules = `
      .sx__event,
      .sx__month-grid-event,
      .sx__week-event,
      .sx__day-event {
        --sx-color-primary: inherit !important;
        --sx-color-primary-container: inherit !important;
        --sx-color-on-primary-container: inherit !important;
      }
    `

    for (const [type, color] of Object.entries(merged)) {
      if (!isValidHexColor(color)) continue
      const safeClass = sanitizeTypeClass(type)
      cssRules += `
        .sx__event.event-type-${safeClass},
        .sx__month-grid-event.event-type-${safeClass},
        .sx__week-event.event-type-${safeClass},
        .sx__day-event.event-type-${safeClass} {
          background-color: ${color} !important;
          border-color: ${color} !important;
          border-inline-start-color: ${color} !important;
          color: ${BASE_COLORS.white} !important;
          --sx-color-primary: ${color} !important;
          --sx-color-primary-container: ${color} !important;
          --sx-color-on-primary-container: ${BASE_COLORS.white} !important;
        }
      `
    }

    const styleEl = existing || document.createElement('style')
    styleEl.id = 'dynamic-event-colors'
    styleEl.textContent = cssRules
    if (!existing) {
      document.head.appendChild(styleEl)
    }
  }

  const applyEventColors = (events = []) => {
    if (!Array.isArray(events) || events.length === 0) return
    if (isApplyingStyles) return

    isApplyingStyles = true
    try {
      injectDynamicCSS()

      const eventElements = document.querySelectorAll(
        '.sx__event, .sx__month-grid-event, .sx__week-event, .sx__day-event, [data-event-id]',
      )
      if (eventElements.length === 0) return

      const byId = new Map(events.map((eventItem) => [String(eventItem.id), eventItem]))
      const byTitle = new Map(
        events.map((eventItem) => [String(eventItem.title || '').trim(), eventItem]),
      )

      eventElements.forEach((eventEl) => {
        const eventId = eventEl.getAttribute('data-event-id')
        let event = eventId ? byId.get(String(eventId)) : null

        if (!event) {
          const titleEl = eventEl.querySelector(
            '.sx__month-grid-event-title, .sx__week-event-title, .sx__day-event-title, .sx-event-title, .event-title',
          )
          const rawTitle = (titleEl?.textContent || eventEl.textContent || '')
            .trim()
            .replace(/^\d{1,2}:\d{2}\s*(AM|PM)?\s*/i, '')
          if (rawTitle) {
            event = byTitle.get(rawTitle) || null
          }
        }

        if (!event?.type) return

        const color = getColorByType(event.type)
        const safeClass = `event-type-${sanitizeTypeClass(event.type)}`
        if (
          eventEl.getAttribute('data-event-color') === color &&
          eventEl.classList.contains(safeClass)
        ) {
          return
        }

        eventEl.setAttribute('data-event-type', sanitizeTypeClass(event.type))
        eventEl.setAttribute('data-event-color', color)
        eventEl.style.setProperty('--sx-color-primary', color, 'important')
        eventEl.style.setProperty('--sx-color-primary-container', color, 'important')
        eventEl.style.setProperty('--sx-color-on-primary-container', BASE_COLORS.white, 'important')
        eventEl.style.setProperty('background-color', color, 'important')
        eventEl.style.setProperty('border-color', color, 'important')
        eventEl.style.setProperty('border-inline-start-color', color, 'important')
        eventEl.style.setProperty('color', BASE_COLORS.white, 'important')
        Array.from(eventEl.classList).forEach((className) => {
          if (className.startsWith('event-type-') && className !== safeClass) {
            eventEl.classList.remove(className)
          }
        })
        eventEl.classList.add(safeClass)
      })
    } finally {
      isApplyingStyles = false
    }
  }

  const disconnectColorObserver = () => {
    if (activeRetryTimer !== null) {
      clearTimeout(activeRetryTimer)
      activeRetryTimer = null
    }
    if (activeObserver) {
      activeObserver.disconnect()
      activeObserver = null
    }
  }

  /**
   * Observe only DOM node additions (never style/class attribute mutations) to prevent infinite loops.
   */
  const setupColorObserver = (events = []) => {
    disconnectColorObserver()
    if (!Array.isArray(events) || events.length === 0) return

    const container = document.querySelector(
      '.sx-vue-calendar-wrapper, .sx__calendar, .calendar-main',
    )
    if (!container) return

    activeObserver = new MutationObserver((mutations) => {
      if (isApplyingStyles) return
      const hasAddedEventNodes = mutations.some(
        (mutation) =>
          mutation.type === 'childList' &&
          Array.from(mutation.addedNodes).some(
            (node) =>
              node.nodeType === Node.ELEMENT_NODE &&
              (node.matches?.(
                '.sx__event, .sx__month-grid-event, .sx__week-event, .sx__day-event',
              ) ||
                node.querySelector?.(
                  '.sx__event, .sx__month-grid-event, .sx__week-event, .sx__day-event',
                )),
          ),
      )
      if (hasAddedEventNodes) {
        if (activeRetryTimer !== null) clearTimeout(activeRetryTimer)
        activeRetryTimer = setTimeout(() => {
          activeRetryTimer = null
          applyEventColors(events)
        }, 50)
      }
    })

    activeObserver.observe(container, {
      childList: true,
      subtree: true,
    })
  }

  const applyEventColorsWithObserver = (events = []) => {
    applyEventColors(events)
    setupColorObserver(events)
  }

  if (getCurrentInstance()) {
    onBeforeUnmount(disconnectColorObserver)
  }

  return {
    typeColorMap,
    customEventColors,
    availableColors,
    getAllUsedColors,
    getColorByType,
    isCustomEventType,
    setCustomColor,
    removeCustomColor,
    generateConsistentColor,
    validateHexColor,
    injectDynamicCSS,
    applyEventColors,
    applyEventColorsWithObserver,
    setupColorObserver,
    disconnectColorObserver,
  }
}

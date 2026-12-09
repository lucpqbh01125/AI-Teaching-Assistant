import { translate } from '@/plugins/i18n'

const FLASH_INTERVAL_MS = 1400

function getAppName() {
  return translate('app.name') || 'AI Teaching Assistant'
}

export function useTabAttention() {
  let interval = null
  let messages = []
  let msgIndex = 0
  let showBase = false
  let currentCount = 0

  function baseTitle() {
    const appName = getAppName()
    return currentCount > 0 ? `(${currentCount}) ${appName}` : appName
  }

  function tick() {
    if (document.visibilityState === 'visible') {
      stopFlash()
      return
    }
    if (showBase) {
      document.title = baseTitle()
      showBase = false
    } else {
      msgIndex = (msgIndex + 1) % messages.length
      document.title = messages[msgIndex]
      showBase = true
    }
  }

  function startFlash() {
    if (interval || !messages.length || document.visibilityState !== 'hidden') {
      return
    }
    document.title = messages[0]
    showBase = true
    interval = setInterval(tick, FLASH_INTERVAL_MS)
  }

  function addMessage(text) {
    if (!text) return
    if (!messages.includes(text)) {
      messages.push(text)
    }
    if (document.visibilityState !== 'hidden') {
      return
    }
    if (interval) {
      document.title = text
    } else {
      startFlash()
    }
  }

  function stopFlash() {
    if (interval !== null) {
      clearInterval(interval)
      interval = null
    }
    messages = []
    msgIndex = 0
    showBase = false
    document.title = baseTitle()
  }

  function update(count) {
    currentCount = Number(count) || 0
    if (currentCount <= 0) {
      stopFlash()
    } else if (!interval) {
      document.title = baseTitle()
    }
  }

  function destroy() {
    if (interval !== null) {
      clearInterval(interval)
      interval = null
    }
    currentCount = 0
    messages = []
    document.title = getAppName()
  }

  return { addMessage, update, stopFlash, destroy }
}

import { getHandler } from '@/modules/Notification/handlers/registry'

const NOTIFICATION_ICON = '/favicon.ico'

export function useSystemNotification() {
  const active = new Map()

  function isSupported() {
    return typeof window !== 'undefined' && 'Notification' in window
  }

  function getPermission() {
    return isSupported() ? Notification.permission : 'unsupported'
  }

  async function requestPermission() {
    if (!isSupported()) {
      return 'unsupported'
    }
    if (Notification.permission !== 'default') {
      return Notification.permission
    }
    try {
      return await Notification.requestPermission()
    } catch {
      return 'denied'
    }
  }

  function canShow() {
    return isSupported() && Notification.permission === 'granted'
  }

  async function show({ title, body, tag, notification }) {
    if (getPermission() === 'default') {
      await requestPermission()
    }
    if (!canShow()) {
      return
    }

    if (tag && active.has(tag)) {
      active.get(tag).close()
    }

    let instance
    try {
      instance = new Notification(title, {
        body,
        icon: NOTIFICATION_ICON,
        tag: tag ?? undefined,
        requireInteraction: false,
        silent: true,
      })
    } catch {
      return
    }

    instance.onclick = () => {
      instance.close()
      try {
        window.focus()
      } catch {
        // Ignore browser focus restrictions
      }
      if (notification) {
        getHandler(notification.type || notification.notification_type)?.handle(notification)
      }
    }

    instance.onclose = () => {
      if (tag && active.get(tag) === instance) {
        active.delete(tag)
      }
    }

    instance.onerror = () => {
      if (tag) {
        active.delete(tag)
      }
    }

    if (tag) {
      active.set(tag, instance)
    }
  }

  function destroy() {
    active.forEach((instance) => instance.close())
    active.clear()
  }

  return { isSupported, getPermission, requestPermission, canShow, show, destroy }
}

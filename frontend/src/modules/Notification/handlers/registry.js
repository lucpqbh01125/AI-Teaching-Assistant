/** @type {Map<string, { handle: (notification: object) => void | Promise<void> }>} */
const registry = new Map()

export function registerHandler(type, handler) {
  if (!type || typeof handler?.handle !== 'function') {
    return
  }
  registry.set(type, handler)
}

export function getHandler(type) {
  return registry.get(type) ?? null
}

export function clearHandlers() {
  registry.clear()
}

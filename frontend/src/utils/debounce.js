/**
 * Create a debounced function with an explicit `.cancel()` method for unmount cleanup.
 */
export function createDebounce(fn, delay = 300) {
  let timeoutId = null

  const debounced = (...args) => {
    if (timeoutId !== null) {
      clearTimeout(timeoutId)
    }
    timeoutId = setTimeout(() => {
      timeoutId = null
      fn(...args)
    }, delay)
  }

  debounced.cancel = () => {
    if (timeoutId !== null) {
      clearTimeout(timeoutId)
      timeoutId = null
    }
  }

  return debounced
}

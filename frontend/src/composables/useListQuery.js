import { computed, ref } from 'vue'
import { PAGINATION } from '@/constants'
import { isCanceledError } from '@/utils/error'
import { buildListParams, normalizeListResponse } from '@/utils/list'
import { useAbortController } from './useAbortController'

/**
 * Senior paginated & race-safe list state composable.
 * Handles AbortController cancellation, normalized responses, pagination,
 * loadMore deduplication, and consistent loading/error state.
 */
export function useListQuery({
  fetcher,
  limit = PAGINATION.DEFAULT_LIMIT,
  itemsKey = 'items',
  mapItem = null,
  getKey = (item) => item?.id,
  onError = null,
  autoCleanup = false,
}) {
  const items = ref([])
  const total = ref(0)
  const loading = ref(false)
  const loadingMore = ref(false)
  const hasLoaded = ref(false)
  const error = ref(null)

  const { newSignal, abort: abortFetch } = useAbortController({ autoCleanup })
  const { newSignal: newLoadMoreSignal, abort: abortLoadMore } = useAbortController({
    autoCleanup,
  })
  let requestSeq = 0

  const hasMore = computed(() => items.value.length < total.value)
  const isEmpty = computed(
    () => hasLoaded.value && !loading.value && !error.value && items.value.length === 0,
  )

  const transformItems = (rawItems) => {
    if (typeof mapItem !== 'function') return rawItems
    return rawItems.map(mapItem).filter(Boolean)
  }

  function abort() {
    abortFetch()
    abortLoadMore()
  }

  async function fetch(params = {}) {
    const currentSeq = ++requestSeq
    abortLoadMore()
    loadingMore.value = false
    const signal = newSignal()
    loading.value = true
    error.value = null

    try {
      const queryParams = buildListParams(params, {
        skip: PAGINATION.DEFAULT_SKIP,
        limit,
      })
      const raw = await fetcher(queryParams, { signal, silentError: true })
      if (signal.aborted || currentSeq !== requestSeq) {
        return null
      }
      const normalized = normalizeListResponse(raw, itemsKey)

      items.value = transformItems(normalized.items)
      total.value = normalized.total
      hasLoaded.value = true
      return { items: items.value, total: total.value, raw }
    } catch (err) {
      if (!isCanceledError(err) && currentSeq === requestSeq) {
        error.value = err
        hasLoaded.value = true
        onError?.(err)
      }
      return null
    } finally {
      if (currentSeq === requestSeq) {
        loading.value = false
      }
    }
  }

  async function loadMore(params = {}) {
    if (loadingMore.value || loading.value || !hasMore.value) {
      return null
    }

    const currentSeq = requestSeq
    const signal = newLoadMoreSignal()
    loadingMore.value = true
    error.value = null

    try {
      const queryParams = buildListParams(params, {
        skip: items.value.length,
        limit,
      })
      const raw = await fetcher(queryParams, { signal, silentError: true })
      if (signal.aborted || currentSeq !== requestSeq) {
        return null
      }
      const normalized = normalizeListResponse(raw, itemsKey)
      const nextItems = transformItems(normalized.items)

      const existingKeys = new Set(items.value.map(getKey))
      const uniqueNext = nextItems.filter((item) => !existingKeys.has(getKey(item)))

      items.value = [...items.value, ...uniqueNext]
      total.value = normalized.total
      return { items: uniqueNext, total: total.value, raw }
    } catch (err) {
      if (!isCanceledError(err) && currentSeq === requestSeq) {
        error.value = err
        onError?.(err)
      }
      return null
    } finally {
      if (currentSeq === requestSeq) {
        loadingMore.value = false
      }
    }
  }

  function reset() {
    requestSeq += 1
    abort()
    items.value = []
    total.value = 0
    loading.value = false
    loadingMore.value = false
    hasLoaded.value = false
    error.value = null
  }

  return {
    items,
    total,
    loading,
    loadingMore,
    hasLoaded,
    error,
    hasMore,
    isEmpty,
    fetch,
    loadMore,
    abort,
    reset,
  }
}

import { createDebounce } from '@/utils/debounce'

export class ChartEventHandler {
  constructor(refreshCallback) {
    this.debouncedRefresh = createDebounce(refreshCallback, 1000)
    this.handleRefreshEvent = this.handleRefreshEvent.bind(this)
  }

  handleRefreshEvent() {
    this.debouncedRefresh()
  }

  registerEventListeners() {
    window.addEventListener('document-deleted', this.handleRefreshEvent)
    window.addEventListener('document-restored', this.handleRefreshEvent)
    window.addEventListener('events-updated', this.handleRefreshEvent)
  }

  unregisterEventListeners() {
    this.debouncedRefresh.cancel()
    window.removeEventListener('document-deleted', this.handleRefreshEvent)
    window.removeEventListener('document-restored', this.handleRefreshEvent)
    window.removeEventListener('events-updated', this.handleRefreshEvent)
  }
}

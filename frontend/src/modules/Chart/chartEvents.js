import { APP_DOM_EVENTS } from '@/constants'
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
    window.addEventListener(APP_DOM_EVENTS.DOCUMENT_DELETED, this.handleRefreshEvent)
    window.addEventListener(APP_DOM_EVENTS.DOCUMENT_RESTORED, this.handleRefreshEvent)
    window.addEventListener(APP_DOM_EVENTS.EVENTS_UPDATED, this.handleRefreshEvent)
  }

  unregisterEventListeners() {
    this.debouncedRefresh.cancel()
    window.removeEventListener(APP_DOM_EVENTS.DOCUMENT_DELETED, this.handleRefreshEvent)
    window.removeEventListener(APP_DOM_EVENTS.DOCUMENT_RESTORED, this.handleRefreshEvent)
    window.removeEventListener(APP_DOM_EVENTS.EVENTS_UPDATED, this.handleRefreshEvent)
  }
}

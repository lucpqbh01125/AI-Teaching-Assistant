export const NOTIFICATION_TYPE = Object.freeze({
  EVENT: 'event',
  RESPOND: 'respond',
  GENERAL: 'general',
})

export const NOTIFICATION_EVENT_STATUS = Object.freeze({
  UNREAD: 'unread',
  READ: 'read',
})

export const NOTIFICATION_RESPOND_STATUS = Object.freeze({
  PENDING_RESPONSE: 'pending_response',
  RESPONDED: 'responded',
})

export const NOTIFICATION_GENERAL_STATUS = Object.freeze({
  PENDING: 'pending',
  SENT: 'sent',
  READ: 'read',
})

export const NOTIFICATION_PREVIEW_LIMIT = 5
export const NOTIFICATION_FETCH_LIMIT = 50

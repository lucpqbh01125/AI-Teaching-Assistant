import { http } from '@/http'
import { API_ENDPOINTS } from '@/constants'

export default {
  getList(params = {}, options = {}) {
    return http({
      url: API_ENDPOINTS.NOTIFICATIONS.BASE,
      method: 'GET',
      params,
      ...options,
    })
  },

  getStats(options = {}) {
    return http({
      url: API_ENDPOINTS.NOTIFICATIONS.STATS,
      method: 'GET',
      ...options,
    })
  },

  update(id, data, options = {}) {
    return http({
      url: API_ENDPOINTS.NOTIFICATIONS.BY_ID(id),
      method: 'PUT',
      data,
      ...options,
    })
  },

  markAllRead(options = {}) {
    return http({
      url: API_ENDPOINTS.NOTIFICATIONS.MARK_ALL_READ,
      method: 'POST',
      ...options,
    })
  },

  delete(id, options = {}) {
    return http({
      url: API_ENDPOINTS.NOTIFICATIONS.BY_ID(id),
      method: 'DELETE',
      ...options,
    })
  },
}

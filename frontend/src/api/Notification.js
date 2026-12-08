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
}

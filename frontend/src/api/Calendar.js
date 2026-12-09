import { http } from '@/http'
import { API_ENDPOINTS } from '@/constants'

export default {
  getList(params = {}, options = {}) {
    return http({
      url: API_ENDPOINTS.EVENTS.BASE,
      method: 'GET',
      params,
      ...options,
    })
  },

  create(data, options = {}) {
    return http({
      url: API_ENDPOINTS.EVENTS.BASE,
      method: 'POST',
      data,
      ...options,
    })
  },

  update(id, data, options = {}) {
    return http({
      url: API_ENDPOINTS.EVENTS.BY_ID(id),
      method: 'PUT',
      data,
      ...options,
    })
  },

  delete(id, options = {}) {
    return http({
      url: API_ENDPOINTS.EVENTS.BY_ID(id),
      method: 'DELETE',
      ...options,
    })
  },

  checkOverlap(data, options = {}) {
    return http({
      url: API_ENDPOINTS.EVENTS.CHECK_OVERLAP,
      method: 'POST',
      data,
      ...options,
    })
  },
}

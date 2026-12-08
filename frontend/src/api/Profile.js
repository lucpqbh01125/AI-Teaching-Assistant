import { http } from '@/http'
import { API_ENDPOINTS } from '@/constants'

export default {
  getMe(options = {}) {
    return http({
      url: API_ENDPOINTS.USERS.ME,
      method: 'GET',
      ...options,
    })
  },

  updateMe(data, options = {}) {
    return http({
      url: API_ENDPOINTS.USERS.ME,
      method: 'PUT',
      data,
      ...options,
    })
  },
}

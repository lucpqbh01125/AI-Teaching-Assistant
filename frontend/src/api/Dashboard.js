import { http } from '@/http'
import { API_ENDPOINTS } from '@/constants'

export default {
  getOverview(options = {}) {
    return http({
      url: API_ENDPOINTS.STATS.OVERVIEW,
      method: 'GET',
      ...options,
    })
  },
}

import { http } from '@/http'
import { API_ENDPOINTS } from '@/constants'

export default {
  getContents(params = {}, options = {}) {
    return http({
      url: API_ENDPOINTS.FOLDERS.CONTENTS,
      method: 'GET',
      params,
      ...options,
    })
  },

  create(data, options = {}) {
    return http({
      url: API_ENDPOINTS.FOLDERS.BASE,
      method: 'POST',
      data,
      ...options,
    })
  },

  delete(id, params = {}, options = {}) {
    return http({
      url: API_ENDPOINTS.FOLDERS.BY_ID(id),
      method: 'DELETE',
      params,
      ...options,
    })
  },
}

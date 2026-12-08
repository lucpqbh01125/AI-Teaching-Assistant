import { http } from '@/http'
import { API_ENDPOINTS } from '@/constants'

export default {
  getList(params = {}, options = {}) {
    return http({
      url: API_ENDPOINTS.DOCUMENTS.BASE,
      method: 'GET',
      params,
      ...options,
    })
  },

  upload(data, params = {}, options = {}) {
    return http({
      url: API_ENDPOINTS.DOCUMENTS.UPLOAD,
      method: 'POST',
      params,
      data,
      ...options,
    })
  },

  download(id, options = {}) {
    return http({
      url: API_ENDPOINTS.DOCUMENTS.DOWNLOAD(id),
      method: 'GET',
      responseType: 'blob',
      rawResponse: true,
      ...options,
    })
  },

  delete(id, params = {}, options = {}) {
    return http({
      url: API_ENDPOINTS.DOCUMENTS.BY_ID(id),
      method: 'DELETE',
      params,
      ...options,
    })
  },
}

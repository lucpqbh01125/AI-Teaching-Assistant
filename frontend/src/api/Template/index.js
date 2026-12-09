import { http } from '@/http'
import { API_ENDPOINTS } from '@/constants'

export default {
  getList(params = {}, options = {}) {
    return http({
      url: API_ENDPOINTS.TEMPLATES.BASE,
      method: 'GET',
      params,
      ...options,
    })
  },
  getById(id, options = {}) {
    return http({
      url: API_ENDPOINTS.TEMPLATES.BY_ID(id),
      method: 'GET',
      ...options,
    })
  },
  create(data, options = {}) {
    return http({
      url: API_ENDPOINTS.TEMPLATES.BASE,
      method: 'POST',
      data,
      ...options,
    })
  },
  update(id, data, options = {}) {
    return http({
      url: API_ENDPOINTS.TEMPLATES.BY_ID(id),
      method: 'PUT',
      data,
      ...options,
    })
  },
  delete(id, options = {}) {
    return http({
      url: API_ENDPOINTS.TEMPLATES.BY_ID(id),
      method: 'DELETE',
      ...options,
    })
  },
  preview(id, sampleData = {}, options = {}) {
    return http({
      url: API_ENDPOINTS.TEMPLATES.PREVIEW(id),
      method: 'POST',
      data: { sample_data: sampleData },
      ...options,
    })
  },
}

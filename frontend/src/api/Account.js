import { http } from '@/http'
import { API_ENDPOINTS } from '@/constants'

export default {
  login(data, options = {}) {
    return http({
      url: API_ENDPOINTS.AUTH.LOGIN,
      method: 'POST',
      data,
      ...options,
    })
  },

  register(data, options = {}) {
    return http({
      url: API_ENDPOINTS.AUTH.REGISTER,
      method: 'POST',
      data,
      ...options,
    })
  },

  checkEmail(email, options = {}) {
    return http({
      url: API_ENDPOINTS.AUTH.CHECK_EMAIL(email),
      method: 'GET',
      ...options,
    })
  },
}

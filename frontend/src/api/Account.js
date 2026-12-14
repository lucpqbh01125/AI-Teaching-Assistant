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

  refresh(refreshToken, options = {}) {
    return http({
      url: API_ENDPOINTS.AUTH.REFRESH,
      method: 'POST',
      data: { refresh_token: refreshToken },
      ...options,
    })
  },

  logout(refreshToken = null, options = {}) {
    return http({
      url: API_ENDPOINTS.AUTH.LOGOUT,
      method: 'POST',
      data: refreshToken ? { refresh_token: refreshToken } : {},
      ...options,
    })
  },

  changePassword(data, options = {}) {
    return http({
      url: API_ENDPOINTS.AUTH.CHANGE_PASSWORD,
      method: 'PUT',
      data,
      skipAuthRetry: true,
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

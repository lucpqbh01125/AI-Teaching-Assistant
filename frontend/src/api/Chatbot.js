import { http } from '@/http'
import { API_ENDPOINTS } from '@/constants'

export default {
  getHistory(params = {}, options = {}) {
    return http({
      url: API_ENDPOINTS.CHATBOT.HISTORY,
      method: 'GET',
      params,
      ...options,
    })
  },

  sendMessage(data, options = {}) {
    return http({
      url: API_ENDPOINTS.CHATBOT.MESSAGES,
      method: 'POST',
      data,
      ...options,
    })
  },

  clearHistory(options = {}) {
    return http({
      url: API_ENDPOINTS.CHATBOT.HISTORY,
      method: 'DELETE',
      ...options,
    })
  },
}

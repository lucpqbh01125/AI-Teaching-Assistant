import { http } from '@/http'
import { API_ENDPOINTS } from '@/constants'

export default {
  createTicket(data, options = {}) {
    return http({
      url: API_ENDPOINTS.SUPPORT.TICKETS,
      method: 'POST',
      data,
      ...options,
    })
  },
  listTickets(params = {}, options = {}) {
    return http({
      url: API_ENDPOINTS.SUPPORT.TICKETS,
      method: 'GET',
      params,
      ...options,
    })
  },
}

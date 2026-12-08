import axios from 'axios'
import { HTTP_TIMEOUT_MS } from '@/constants'

/**
 * Factory creating a configured Axios instance (Foxgo pattern).
 */
export function createClient({ baseURL = '', timeout = HTTP_TIMEOUT_MS, headers = {} } = {}) {
  return axios.create({
    baseURL,
    timeout,
    headers: {
      Accept: 'application/json',
      ...headers,
    },
  })
}

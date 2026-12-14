import { http } from '@/http'
import { API_ENDPOINTS } from '@/constants'

export default {
  getDocuments(params = {}, options = {}) {
    return http({
      url: API_ENDPOINTS.DOCUMENTS.TRASH,
      method: 'GET',
      params,
      ...options,
    })
  },

  getFolders(params = {}, options = {}) {
    return http({
      url: API_ENDPOINTS.FOLDERS.TRASH,
      method: 'GET',
      params,
      ...options,
    })
  },

  restoreDocument(id, data = {}, options = {}) {
    return http({
      url: API_ENDPOINTS.DOCUMENTS.RESTORE(id),
      method: 'POST',
      data,
      ...options,
    })
  },

  restoreFolder(id, options = {}) {
    return http({
      url: API_ENDPOINTS.FOLDERS.RESTORE(id),
      method: 'POST',
      ...options,
    })
  },

  hardDeleteBulk(data, options = {}) {
    return http({
      url: API_ENDPOINTS.TRASH.BULK_HARD_DELETE,
      method: 'DELETE',
      data,
      skipAuthRetry: true,
      ...options,
    })
  },

  emptyTrash(options = {}) {
    return http({
      url: API_ENDPOINTS.TRASH.EMPTY,
      method: 'DELETE',
      skipAuthRetry: true,
      ...options,
    })
  },
}

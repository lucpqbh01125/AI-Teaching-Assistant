/**
 * Serialize a plain object into FormData (skipping null/undefined values).
 */
export function toFormData(fields = {}) {
  const formData = new FormData()
  Object.entries(fields).forEach(([key, value]) => {
    if (value !== null && value !== undefined) {
      formData.append(key, value)
    }
  })
  return formData
}

/**
 * Serialize a plain object into URLSearchParams for OAuth2 / x-www-form-urlencoded endpoints.
 */
export function toFormUrlEncoded(fields = {}) {
  const form = new URLSearchParams()
  Object.entries(fields).forEach(([key, value]) => {
    if (value !== null && value !== undefined) {
      form.append(key, String(value))
    }
  })
  return form
}

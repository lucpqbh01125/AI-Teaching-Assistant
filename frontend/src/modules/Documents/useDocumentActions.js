import { onBeforeUnmount } from 'vue'
import { DocumentApi } from '@/api'
import { ACCEPTED_DOCUMENT_EXTENSIONS, APP_DOM_EVENTS, DOCUMENT_UI_LIMITS } from '@/constants'
import { translate } from '@/plugins/i18n'
import ConfirmService from '@/services/confirm.service'
import ToastService from '@/services/toast.service'
import { extractApiErrorMessage, isCanceledError } from '@/utils/error'
import { logger } from '@/utils/logger'
import { toFormData } from '@/utils/payload'

const MAX_UPLOAD_BYTES = 20 * 1024 * 1024 // 20 MB (matches backend MAX_UPLOAD_SIZE_MB)
const ALLOWED_EXT_SET = new Set(
  ACCEPTED_DOCUMENT_EXTENSIONS.split(',')
    .map((e) => e.trim().toLowerCase())
    .filter(Boolean),
)

export function validateClientUploadFile(file) {
  if (!file) return translate('documents.messages.uploadFailed')
  if (file.size <= 0) {
    return translate('documents.messages.uploadFailed')
  }
  if (file.size > MAX_UPLOAD_BYTES) {
    return `${translate('documents.messages.uploadFailed')} ${translate('errors.maxFileSizeNote', { size: 20 })}`
  }
  const name = String(file.name || '').toLowerCase()
  const dotIdx = name.lastIndexOf('.')
  const ext = dotIdx > 0 ? name.slice(dotIdx) : ''
  if (!ext || !ALLOWED_EXT_SET.has(ext)) {
    return `${translate('documents.messages.uploadFailed')} (${ACCEPTED_DOCUMENT_EXTENSIONS})`
  }
  return null
}

async function extractBlobErrorMessage(error, fallback) {
  const data = error?.response?.data
  const headerContentType = String(error?.response?.headers?.['content-type'] || '').toLowerCase()
  const blobType = data instanceof Blob ? String(data.type || '').toLowerCase() : ''
  const isJsonBlob =
    data instanceof Blob &&
    (blobType.includes('json') ||
      headerContentType.includes('json') ||
      (!blobType && !headerContentType))
  if (isJsonBlob) {
    try {
      const text = await data.text()
      const parsed = JSON.parse(text)
      if (typeof parsed?.detail === 'string' && parsed.detail.trim()) {
        return parsed.detail.trim()
      }
      if (typeof parsed?.message === 'string' && parsed.message.trim()) {
        return parsed.message.trim()
      }
    } catch {
      // ignore parse failure and fall back
    }
  }
  return extractApiErrorMessage(error, fallback)
}

export function parseContentDispositionFilename(headerValue) {
  if (typeof headerValue !== 'string' || !headerValue.trim()) return null
  const utf8Match = headerValue.match(/filename\*\s*=\s*(?:UTF-8''|utf-8'')([^;\r\n]+)/i)
  if (utf8Match?.[1]) {
    try {
      const decoded = decodeURIComponent(utf8Match[1].trim().replace(/^["']|["']$/g, ''))
      if (decoded) return decoded
    } catch {
      // fall through to standard filename parsing
    }
  }
  const basicMatch = headerValue.match(/filename\s*=\s*"([^"]+)"|filename\s*=\s*([^;\r\n]+)/i)
  const raw = (basicMatch?.[1] || basicMatch?.[2] || '').trim()
  return raw || null
}

async function assertNotJsonErrorBlob(res, fallback) {
  const contentType = String(res?.headers?.['content-type'] || res?.data?.type || '').toLowerCase()
  if (contentType.includes('application/json') && res?.data instanceof Blob) {
    let message = fallback
    try {
      const parsed = JSON.parse(await res.data.text())
      message = parsed?.detail || parsed?.message || fallback
    } catch {
      // keep fallback
    }
    throw new Error(message)
  }
}

/**
 * Single-responsibility composable for document file mutations
 * (upload, download, preview, and soft-delete with confirmation).
 */
export function useDocumentActions({
  documents,
  selectedFolderId,
  processing,
  processingItemKeys,
  fileInput,
  refreshCurrentFolder,
}) {
  let uploadAbortController = null
  const activeActionControllers = new Set()
  let isUnmounted = false

  const markItemBusy = (id, busy) => {
    if (!processingItemKeys || id === undefined || id === null) return
    const key = `file:${id}`
    const next = new Set(processingItemKeys.value)
    if (busy) {
      next.add(key)
    } else {
      next.delete(key)
    }
    processingItemKeys.value = next
  }

  const isItemBusy = (id) => Boolean(processingItemKeys?.value?.has(`file:${id}`))

  onBeforeUnmount(() => {
    isUnmounted = true
    uploadAbortController?.abort()
    uploadAbortController = null
    activeActionControllers.forEach((ctrl) => ctrl.abort())
    activeActionControllers.clear()
  })

  const triggerFileInput = () => {
    if (processing.value) return
    fileInput.value?.click()
  }

  const uploadFile = async (file) => {
    if (!file || processing.value) return

    const validationError = validateClientUploadFile(file)
    if (validationError) {
      ToastService.error(validationError)
      if (fileInput.value) {
        fileInput.value.value = ''
      }
      return
    }

    uploadAbortController?.abort()
    uploadAbortController = new AbortController()
    const { signal } = uploadAbortController

    processing.value = true
    try {
      const params = selectedFolderId.value ? { folder_id: selectedFolderId.value } : {}
      await DocumentApi.upload(toFormData({ file }), params, { signal, silentError: true })
      if (signal.aborted || isUnmounted) return
      ToastService.success(translate('documents.messages.uploadSuccess'))
      await refreshCurrentFolder()
    } catch (error) {
      if (!isCanceledError(error) && !isUnmounted) {
        logger.error('useDocumentActions', 'Upload failed', error)
        ToastService.error(
          extractApiErrorMessage(error, translate('documents.messages.uploadFailed')),
        )
      }
    } finally {
      if (!isUnmounted) {
        if (fileInput.value) {
          fileInput.value.value = ''
        }
        processing.value = false
      }
    }
  }

  const handleFileSelect = async (event) => {
    const file = event?.target?.files?.[0]
    await uploadFile(file)
  }

  const handleDownload = async (doc) => {
    if (!doc?.id || isItemBusy(doc.id)) return
    markItemBusy(doc.id, true)
    const controller = new AbortController()
    activeActionControllers.add(controller)
    let blobUrl = null
    try {
      const res = await DocumentApi.download(doc.id, {
        signal: controller.signal,
        silentError: true,
      })
      if (isUnmounted || controller.signal.aborted) return
      if (!res?.data) {
        throw new Error('Empty document response')
      }
      await assertNotJsonErrorBlob(res, translate('documents.messages.downloadFailed'))
      const downloadFilename =
        parseContentDispositionFilename(res.headers?.['content-disposition']) ||
        doc.displayName ||
        doc.original_name ||
        doc.filename ||
        'document'
      blobUrl = window.URL.createObjectURL(new Blob([res.data]))
      const link = document.createElement('a')
      link.href = blobUrl
      link.setAttribute('download', downloadFilename)
      document.body.appendChild(link)
      link.click()
      link.remove()
      const urlToRevoke = blobUrl
      blobUrl = null
      setTimeout(() => window.URL.revokeObjectURL(urlToRevoke), 1000)
    } catch (error) {
      if (!isCanceledError(error) && !isUnmounted) {
        logger.error('useDocumentActions', 'Download failed', error)
        ToastService.error(
          await extractBlobErrorMessage(error, translate('documents.messages.downloadFailed')),
        )
      }
    } finally {
      activeActionControllers.delete(controller)
      if (blobUrl) {
        window.URL.revokeObjectURL(blobUrl)
      }
      markItemBusy(doc.id, false)
    }
  }

  const handleView = async (doc) => {
    if (!doc?.id || isItemBusy(doc.id)) return
    markItemBusy(doc.id, true)
    const controller = new AbortController()
    activeActionControllers.add(controller)
    let blobUrl = null
    try {
      const res = await DocumentApi.download(doc.id, {
        signal: controller.signal,
        silentError: true,
      })
      if (isUnmounted || controller.signal.aborted) return
      if (!res?.data) {
        throw new Error('Empty document response')
      }
      await assertNotJsonErrorBlob(res, translate('documents.messages.previewFailed'))
      const contentType =
        res.headers?.['content-type'] || doc.file_type || 'application/octet-stream'
      const blob = new Blob([res.data], { type: contentType })
      blobUrl = window.URL.createObjectURL(blob)
      const openedTab = window.open(blobUrl, '_blank', 'noopener,noreferrer')
      if (!openedTab) {
        // Fallback to direct download if browser popup blocker intercepted window.open
        const downloadFilename =
          parseContentDispositionFilename(res.headers?.['content-disposition']) ||
          doc.displayName ||
          doc.original_name ||
          doc.filename ||
          'document'
        const link = document.createElement('a')
        link.href = blobUrl
        link.setAttribute('download', downloadFilename)
        document.body.appendChild(link)
        link.click()
        link.remove()
        const urlToRevoke = blobUrl
        blobUrl = null
        setTimeout(() => window.URL.revokeObjectURL(urlToRevoke), 1000)
      } else {
        const urlToRevoke = blobUrl
        blobUrl = null
        setTimeout(
          () => window.URL.revokeObjectURL(urlToRevoke),
          DOCUMENT_UI_LIMITS.PREVIEW_REVOKE_DELAY_MS,
        )
      }
    } catch (error) {
      if (!isCanceledError(error) && !isUnmounted) {
        logger.error('useDocumentActions', 'Preview failed', error)
        ToastService.error(
          await extractBlobErrorMessage(error, translate('documents.messages.previewFailed')),
        )
      }
    } finally {
      activeActionControllers.delete(controller)
      if (blobUrl) {
        window.URL.revokeObjectURL(blobUrl)
      }
      markItemBusy(doc.id, false)
    }
  }

  const handleDelete = async (doc) => {
    if (!doc?.id || isItemBusy(doc.id)) return
    const confirmed = await ConfirmService.danger({
      title: translate('documents.confirm.deleteFileTitle'),
      message: translate('documents.confirm.deleteFileMessage', {
        name: doc.displayName || doc.original_name || doc.name || translate('common.untitled'),
      }),
      confirmText: translate('common.delete'),
      cancelText: translate('common.cancel'),
    })
    if (!confirmed || isUnmounted) return

    markItemBusy(doc.id, true)
    try {
      await DocumentApi.delete(doc.id, { hard_delete: false }, { silentError: true })
      if (isUnmounted) return
      documents.value = documents.value.filter((d) => String(d.id) !== String(doc.id))
      ToastService.success(translate('documents.messages.movedToTrash'))
      window.dispatchEvent(
        new CustomEvent(APP_DOM_EVENTS.DOCUMENT_DELETED, {
          detail: { id: doc.id, name: doc.original_name },
        }),
      )
      await refreshCurrentFolder()
    } catch (error) {
      if (!isCanceledError(error) && !isUnmounted) {
        logger.error('useDocumentActions', 'Delete failed', error)
        ToastService.error(
          extractApiErrorMessage(error, translate('documents.messages.deleteFailed')),
        )
      }
    } finally {
      markItemBusy(doc.id, false)
    }
  }

  const handleProcess = async (doc) => {
    if (!doc?.id || isItemBusy(doc.id)) return
    markItemBusy(doc.id, true)
    try {
      const res = await DocumentApi.process(doc.id, { silentError: true })
      if (isUnmounted) return
      if (res?.status === 'failed') {
        ToastService.error(res?.message || translate('documents.messages.processFailed'))
      } else {
        ToastService.success(translate('documents.messages.processSuccess'))
      }
      await refreshCurrentFolder()
    } catch (error) {
      if (!isCanceledError(error) && !isUnmounted) {
        logger.error('useDocumentActions', 'Process failed', error)
        ToastService.error(
          extractApiErrorMessage(error, translate('documents.messages.processFailed')),
        )
      }
    } finally {
      markItemBusy(doc.id, false)
    }
  }

  return {
    triggerFileInput,
    uploadFile,
    handleFileSelect,
    handleDownload,
    handleView,
    handleDelete,
    handleProcess,
  }
}

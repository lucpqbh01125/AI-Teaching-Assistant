export const DOCUMENT_STATUS = Object.freeze({
  UPLOADED: 'uploaded',
  PROCESSING: 'processing',
  READY: 'ready',
  COMPLETED: 'completed',
  PROCESSED: 'processed',
  DELETED: 'deleted',
  REMOVED: 'removed',
})

export const ACTIVE_DOCUMENT_STATUSES = Object.freeze([
  DOCUMENT_STATUS.UPLOADED,
  DOCUMENT_STATUS.READY,
  DOCUMENT_STATUS.COMPLETED,
  DOCUMENT_STATUS.PROCESSED,
])

export const DELETED_DOCUMENT_STATUSES = Object.freeze([
  DOCUMENT_STATUS.DELETED,
  DOCUMENT_STATUS.REMOVED,
])

export const DOCUMENT_SORT_OPTIONS = Object.freeze({
  DATE_DESC: 'date_desc',
  DATE_ASC: 'date_asc',
  NAME_ASC: 'name_asc',
  NAME_DESC: 'name_desc',
  SIZE_ASC: 'size_asc',
  SIZE_DESC: 'size_desc',
  TYPE_ASC: 'type_asc',
})

export const DOCUMENT_FILTER_OPTIONS = Object.freeze({
  ALL: 'all',
  FOLDER: 'folder',
  PDF: 'pdf',
  DOCX: 'docx',
  PPTX: 'pptx',
})

export const TRASH_RETENTION_DAYS = 30
export const TRASH_ITEM_TYPE = Object.freeze({
  DOCUMENT: 'document',
  FOLDER: 'folder',
})

export const FILE_EXTENSION_LABELS = Object.freeze({
  pdf: 'PDF',
  doc: 'DOCX',
  docx: 'DOCX',
  ppt: 'PPTX',
  pptx: 'PPTX',
  xls: 'XLSX',
  xlsx: 'XLSX',
  txt: 'TXT',
  jpg: 'IMAGE',
  jpeg: 'IMAGE',
  png: 'IMAGE',
  gif: 'IMAGE',
  webp: 'IMAGE',
  svg: 'IMAGE',
})

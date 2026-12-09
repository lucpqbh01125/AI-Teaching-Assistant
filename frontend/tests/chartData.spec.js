import { describe, expect, it } from 'vitest'
import { calculateDocumentStats } from '@/modules/Chart/chartData'
import { generatePeriods } from '@/modules/Chart/chartUtils'

describe('calculateDocumentStats', () => {
  it('computes accurate readyPercentage and averagePercentage (not capped at 33%)', () => {
    const periods = generatePeriods('week')
    const nowIso = new Date().toISOString()
    const docs = [
      { id: 1, status: 'ready', created_at: nowIso },
      { id: 2, status: 'ready', created_at: nowIso },
      { id: 3, status: 'ready', created_at: nowIso },
    ]

    const result = calculateDocumentStats(docs, periods, 'week-0', 'week')
    expect(result.total).toBe(3)
    expect(result.readyPercentage).toBe(100)
    expect(result.averagePercentage).toBe(100)
    expect(result.deletePercentage).toBe(0)
  })

  it('returns zeroed metrics when documents list is empty', () => {
    const periods = generatePeriods('week')
    const result = calculateDocumentStats([], periods, 'week-0', 'week')
    expect(result).toEqual({
      total: 0,
      uploadPercentage: 0,
      readyPercentage: 0,
      deletePercentage: 0,
      averagePercentage: 0,
    })
  })
})

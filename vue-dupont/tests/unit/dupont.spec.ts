import { describe, it, expect } from 'vitest'
import { calculateDupont } from '@/utils/dupont'

describe('dupont utils', () => {
  it('calculates components and roe', () => {
    const r = calculateDupont({ operatingRevenue: 50000, netProfit: 5000, totalAssets: 100000, shareholdersEquity: 40000 })
    expect(r.components.netProfitMargin).toBeCloseTo(10)
    expect(r.components.assetTurnover).toBeCloseTo(0.5)
    expect(r.components.equityMultiplier).toBeCloseTo(2.5)
    expect(r.roe).toBeCloseTo(12.5)
  })
})
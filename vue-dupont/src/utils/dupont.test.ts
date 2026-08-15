import { describe, it, expect } from 'vitest'
import { calculateDupont } from './dupont'

describe('calculateDupont', () => {
  it('computes components and ratios correctly', () => {
    const input = { operatingRevenue: 1000, netProfit: 100, totalAssets: 500, shareholdersEquity: 250 }
    const r = calculateDupont(input)
    expect(r.components.netProfitMargin).toBeCloseTo(10)
    expect(r.components.assetTurnover).toBeCloseTo(2)
    expect(r.components.equityMultiplier).toBeCloseTo(2)
    expect(r.roe).toBeCloseTo(40)
    expect(r.roa).toBeCloseTo(20)
  })
  it('handles zero divisions safely', () => {
    const input = { operatingRevenue: 0, netProfit: 0, totalAssets: 0, shareholdersEquity: 0 }
    const r = calculateDupont(input)
    expect(r.components.netProfitMargin).toBe(0)
    expect(r.components.assetTurnover).toBe(0)
    expect(r.components.equityMultiplier).toBe(0)
    expect(r.roe).toBe(0)
    expect(r.roa).toBe(0)
  })
})
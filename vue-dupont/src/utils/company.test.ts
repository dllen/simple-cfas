import { describe, it, expect } from 'vitest'
import { latestToInput } from './company'
import type { FinancialPoint } from '@/types/dupont'

const point = (year: number): FinancialPoint => ({
  year,
  operatingRevenue: 1000 * year,
  netProfit: 100 * year,
  totalAssets: 5000,
  shareholdersEquity: 2000,
  netProfitMargin: 10,
  assetTurnover: 0.2 * year,
  equityMultiplier: 2.5,
  roe: 5 * year,
  roa: 2 * year
})

describe('latestToInput', () => {
  it('picks the latest year and maps original figures', () => {
    const input = latestToInput([point(2023), point(2025), point(2024)])
    expect(input).not.toBeNull()
    expect(input!.operatingRevenue).toBe(1000 * 2025)
    expect(input!.netProfit).toBe(100 * 2025)
  })
  it('returns null for empty series', () => {
    expect(latestToInput([])).toBeNull()
  })
})

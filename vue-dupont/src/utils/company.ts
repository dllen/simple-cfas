import type { DupontInput, FinancialPoint } from '@/types/dupont'

export function latestToInput(series: FinancialPoint[]): DupontInput | null {
  if (!series || series.length === 0) return null
  const latest = [...series].sort((a, b) => a.year - b.year)[series.length - 1]
  return {
    operatingRevenue: latest.operatingRevenue,
    netProfit: latest.netProfit,
    totalAssets: latest.totalAssets,
    shareholdersEquity: latest.shareholdersEquity
  }
}

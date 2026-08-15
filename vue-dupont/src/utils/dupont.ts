import type { DupontInput, DupontResult } from '@/types/dupont'

const pct = (x: number) => x * 100
const safeDiv = (a: number, b: number) => (b === 0 ? 0 : a / b)

export function calculateDupont(input: DupontInput): DupontResult {
  const netProfitMargin = pct(safeDiv(input.netProfit, input.operatingRevenue))
  const assetTurnover = safeDiv(input.operatingRevenue, input.totalAssets)
  const equityMultiplier = safeDiv(input.totalAssets, input.shareholdersEquity)
  const roe = netProfitMargin * assetTurnover * equityMultiplier
  const roa = pct(safeDiv(input.netProfit, input.totalAssets))
  return { components: { netProfitMargin, assetTurnover, equityMultiplier }, roe, roa }
}
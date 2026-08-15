export type DupontInput = {
  operatingRevenue: number
  netProfit: number
  totalAssets: number
  shareholdersEquity: number
}

export type DupontComponents = {
  netProfitMargin: number
  assetTurnover: number
  equityMultiplier: number
}

export type DupontResult = {
  components: DupontComponents
  roe: number
  roa: number
}
export type FinancialPoint = {
  year: number
  operatingRevenue: number
  netProfit: number
  totalAssets: number
  shareholdersEquity: number
  netProfitMargin: number
  assetTurnover: number
  equityMultiplier: number
  roe: number
  roa: number
}

export type CompanyFinancials = {
  stockCode: string
  companyName: string
  analysisDate?: string
  dataSource?: string
  series: FinancialPoint[]
  improvementSuggestions?: string[]
}

export type CompanyMatch = { code: string; name: string; market?: string }

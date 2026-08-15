import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { CompanyFinancials, DupontInput, DupontResult } from '@/types/dupont'
import { calculateDupont } from '@/utils/dupont'
import { latestToInput } from '@/utils/company'
import { calculateDupontRemote, getCompanyFinancials } from '@/services/api'

export const useAnalysisStore = defineStore('analysis', () => {
  const input = ref<DupontInput>({
    operatingRevenue: 0,
    netProfit: 0,
    totalAssets: 0,
    shareholdersEquity: 0
  })
  const result = ref<DupontResult | null>(null)
  const history = ref<Array<{ input: DupontInput; result: DupontResult; at: number }>>([])
  const company = ref<CompanyFinancials | null>(null)
  const loadingCompany = ref(false)

  const compute = async () => {
    const local = calculateDupont(input.value)
    result.value = local
    try {
      const r = await calculateDupontRemote(input.value)
      result.value = r
      history.value.unshift({ input: { ...input.value }, result: r, at: Date.now() })
      return
    } catch (_e) {
      history.value.unshift({ input: { ...input.value }, result: local, at: Date.now() })
    }
  }

  const loadCompany = async (code: string, years = 3): Promise<boolean> => {
    loadingCompany.value = true
    try {
      const data = await getCompanyFinancials(code, years)
      if (!data || !data.series?.length) {
        company.value = null
        return false
      }
      company.value = data
      const filled = latestToInput(data.series)
      if (filled) input.value = filled
      return true
    } finally {
      loadingCompany.value = false
    }
  }

  const reset = () => {
    input.value = { operatingRevenue: 0, netProfit: 0, totalAssets: 0, shareholdersEquity: 0 }
    result.value = null
    company.value = null
  }
  return { input, result, history, company, loadingCompany, compute, loadCompany, reset }
})

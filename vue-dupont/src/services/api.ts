import axios from 'axios'
import type { CompanyFinancials, CompanyMatch, DupontInput, DupontResult } from '@/types/dupont'
import { calculateDupont } from '@/utils/dupont'

const api = axios.create({ baseURL: '/api/v1' })

type ApiError = { code: string; message: string }

export async function calculateDupontRemote(input: DupontInput): Promise<DupontResult> {
  try {
    const { data } = await api.post('/dupont/calc', input, { timeout: 10000 })
    return data as DupontResult
  } catch (e) {
    return calculateDupont(input)
  }
}

export async function exportReport(payload: { input: DupontInput; result: DupontResult }): Promise<Blob> {
  try {
    const { data } = await api.post('/reports/export', payload, { responseType: 'blob', timeout: 20000 })
    return data as Blob
  } catch (e) {
    return new Blob([JSON.stringify(payload)], { type: 'application/json' })
  }
}

export async function searchCompany(q: string): Promise<Array<{ code: string; name: string }>> {
  try {
    const { data } = await api.get('/company/search', { params: { q }, timeout: 10000 })
    return data as Array<{ code: string; name: string }>
  } catch (e) {
    return []
  }
}

export async function searchCompanies(q: string): Promise<CompanyMatch[]> {
  if (!q.trim()) return []
  try {
    const { data } = await api.get('/company/search', { params: { q }, timeout: 8000 })
    return data as CompanyMatch[]
  } catch (e) {
    return []
  }
}

export async function getCompanyFinancials(code: string, years = 3): Promise<CompanyFinancials | null> {
  try {
    const { data } = await api.get(`/company/${code}/financials`, { params: { years }, timeout: 30000 })
    return data as CompanyFinancials
  } catch (e) {
    return null
  }
}

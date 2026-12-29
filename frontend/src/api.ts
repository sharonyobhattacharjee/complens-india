const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export type PredictionInput = {
  job_title: string
  role_family: string
  seniority: string
  experience_band: string
  city: string
  industry_category: string
  company?: string
}

export type Prediction = {
  annual_midpoint_inr: number
  annual_low_inr: number
  annual_high_inr: number
  monthly_midpoint_inr: number
  confidence_label: string
  data_cutoff: string
  model_version: string
  caveats: string[]
}

export type PayrollInput = {
  annual_ctc: number
  variable_pay_pct: number
  basic_pct_of_fixed: number
  hra_pct_of_basic: number
  pf_mode: 'statutory_cap' | 'full_basic' | 'none'
  professional_tax_annual: number
  tax_regime: 'new'
  resident_individual: boolean
}

export type Payroll = {
  tax_year: string
  annual_ctc: number
  variable_pay: number
  employer_pf: number
  employer_epf: number
  employer_eps: number
  gratuity_provision: number
  annual_fixed_gross: number
  basic_annual: number
  hra_annual: number
  special_allowance_annual: number
  employee_pf: number
  professional_tax: number
  standard_deduction: number
  estimated_tax: number
  annual_take_home: number
  monthly_take_home: number
  monthly_tds: number
  monthly_employee_pf: number
  effective_tax_rate_pct: number
  assumptions: string[]
}

export type Health = { status: string; model_ready: boolean; model_version: string | null }
export type Explanation = {
  baseline_log_salary: number
  contributions: { feature: string; value: string; impact_log: number }[]
  note: string
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: { 'Content-Type': 'application/json', ...(init?.headers || {}) },
  })
  const body = await response.json().catch(() => ({}))
  if (!response.ok) {
    const message = typeof body.detail === 'string' ? body.detail : `Request failed (${response.status})`
    throw new Error(message)
  }
  return body as T
}

export const api = {
  health: () => request<Health>('/health'),
  metadata: () => request<Record<string, unknown>>('/api/v1/metadata'),
  options: () => request<Record<string, string[]>>('/api/v1/options'),
  predict: (payload: PredictionInput) => request<Prediction>('/api/v1/predict', { method: 'POST', body: JSON.stringify(payload) }),
  explain: (payload: PredictionInput) => request<Explanation>('/api/v1/explain', { method: 'POST', body: JSON.stringify(payload) }),
  payroll: (payload: PayrollInput) => request<Payroll>('/api/v1/payroll/calculate', { method: 'POST', body: JSON.stringify(payload) }),
  market: () => request<any>('/api/v1/market/overview'),
}

export function money(value: number, compact = false) {
  if (!Number.isFinite(value)) return '—'
  if (compact && value >= 10_000_000) return `₹${(value / 10_000_000).toFixed(2)}Cr`
  if (compact && value >= 100_000) return `₹${(value / 100_000).toFixed(1)}L`
  return new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(value)
}

export function lakhs(value: number) {
  return `₹${(value / 100_000).toFixed(2)}L`
}

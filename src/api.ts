import type { CaseDefinition, CaseRun } from './types'

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!response.ok) {
    throw new Error((await response.json()).detail ?? 'Request failed')
  }
  return response.json() as Promise<T>
}

export const api = {
  cases: () => request<CaseDefinition[]>('/api/cases'),
  run: (caseId: string) => request<CaseRun>(`/api/cases/${caseId}/run`, { method: 'POST' }),
  approve: (caseId: string, approved: boolean, reviewerNote: string) =>
    request<{ status: string; message: string }>(`/api/cases/${caseId}/approval`, {
      method: 'POST',
      body: JSON.stringify({ approved, reviewer_note: reviewerNote }),
    }),
}

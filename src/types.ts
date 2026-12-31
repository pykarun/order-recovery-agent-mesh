export type EventKind = 'a2a' | 'mcp' | 'tool' | 'decision' | 'human'

export interface CaseDefinition {
  id: string
  name: string
  description: string
  order_id: string
  customer_id: string
  product: string
  value: number
  days_since_delivery: number
  return_window_days: number
  damage_reported: boolean
  days_to_report_damage: number
  inventory_available: boolean
  loyalty_tier: string
  prior_claims: number
  requested_deadline: string
}

export interface EvidenceItem {
  source: string
  label: string
  value: string
  citation?: string | null
}

export interface Resolution {
  action: string
  title: string
  rationale: string
  requires_human_approval: boolean
  evidence: EvidenceItem[]
  policy_references: string[]
  risk_score: number
}

export interface TraceEvent {
  id: number
  timestamp: string
  kind: EventKind
  actor: string
  action: string
  summary: string
  data: Record<string, unknown>
  duration_ms: number
}

export interface CaseRun {
  case: CaseDefinition
  resolution: Resolution
  events: TraceEvent[]
  llm_provider: string
  llm_explanation: string | null
  elapsed_ms: number
}

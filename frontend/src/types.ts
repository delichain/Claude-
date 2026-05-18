export type CheckStatus = "pass" | "fail" | "warning" | "pending" | "error"

export interface CheckItem {
  key: string
  label: string
  status: CheckStatus
  expected?: string | null
  actual?: string | null
  detail?: string | null
}

export interface CacheStep {
  name: string
  cache_creation: number
  cache_read: number
  input_tokens: number
  time_ms: number
  status: CheckStatus
}

export interface PhaseResult {
  phase_id: number
  phase_name: string
  status: CheckStatus
  checks: CheckItem[]
  cache_steps?: CacheStep[] | null
  event_sequence?: string | null
  timing_ms?: number | null
  error?: string | null
}

export interface DetectionState {
  status: "idle" | "running" | "complete" | "error"
  phases: PhaseResult[]
  currentPhase?: string
  totalPhases?: number
  comparison?: BenchmarkComparison
  error?: string
}

export interface BenchmarkComparison {
  has_benchmark: boolean
  benchmark_model?: string
  benchmark_created_at?: string
  overall_match?: boolean
  message?: string
  comparisons?: PhaseComparison[]
}

export interface PhaseComparison {
  phase_name: string
  match: string
  checks?: CheckComparison[]
}

export interface CheckComparison {
  key: string
  label: string
  current_status: string
  benchmark_status: string
  current_actual?: string
  benchmark_actual?: string
  match: boolean
}

export type SSEEvent =
  | { type: "detection_start"; data: { model: string; total_phases: number } }
  | { type: "phase_start"; data: { phase_name: string } }
  | { type: "phase_complete"; data: PhaseResult }
  | { type: "detection_complete"; data: { status: string; comparison?: BenchmarkComparison } }

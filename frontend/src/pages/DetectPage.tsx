import { useReducer } from "react"
import { Shield, ShieldCheck, ShieldAlert } from "lucide-react"
import { DetectionForm } from "../components/DetectionForm"
import { PhasePanel } from "../components/PhasePanel"
import { streamDetection } from "../lib/sse-client"
import type { DetectionState, SSEEvent, PhaseResult, BenchmarkComparison } from "../types"

type Action =
  | { type: "start"; totalPhases: number }
  | { type: "phase_start"; phaseName: string }
  | { type: "phase_complete"; result: PhaseResult }
  | { type: "complete"; comparison?: BenchmarkComparison }
  | { type: "error"; message: string }
  | { type: "reset" }

const initialState: DetectionState = {
  status: "idle",
  phases: [],
}

function reducer(state: DetectionState, action: Action): DetectionState {
  switch (action.type) {
    case "start":
      return { status: "running", phases: [], totalPhases: action.totalPhases }
    case "phase_start":
      return { ...state, currentPhase: action.phaseName }
    case "phase_complete":
      return {
        ...state,
        phases: [...state.phases, action.result],
        currentPhase: undefined,
      }
    case "complete":
      return { ...state, status: "complete", currentPhase: undefined, comparison: action.comparison }
    case "error":
      return { ...state, status: "error", error: action.message, currentPhase: undefined }
    case "reset":
      return initialState
  }
}

export function DetectPage() {
  const [state, dispatch] = useReducer(reducer, initialState)

  async function handleStart(baseUrl: string, apiKey: string, model: string) {
    dispatch({ type: "reset" })
    dispatch({ type: "start", totalPhases: 0 })

    try {
      for await (const event of streamDetection(baseUrl, apiKey, model)) {
        handleEvent(event)
      }
    } catch (e) {
      dispatch({ type: "error", message: e instanceof Error ? e.message : "检测失败" })
    }
  }

  function handleEvent(event: SSEEvent) {
    switch (event.type) {
      case "detection_start":
        dispatch({ type: "start", totalPhases: event.data.total_phases })
        break
      case "phase_start":
        dispatch({ type: "phase_start", phaseName: event.data.phase_name })
        break
      case "phase_complete":
        dispatch({ type: "phase_complete", result: event.data })
        break
      case "detection_complete":
        dispatch({ type: "complete", comparison: event.data.comparison })
        break
    }
  }

  const isRunning = state.status === "running"
  const passCount = state.phases.filter((p) => p.status === "pass").length
  const failCount = state.phases.filter((p) => p.status === "fail" || p.status === "error").length

  return (
    <div className="min-h-screen bg-gray-950 text-white">
      <div className="max-w-4xl mx-auto px-4 py-8">
        {/* Header */}
        <div className="flex items-center gap-3 mb-8">
          <Shield size={28} className="text-blue-400" />
          <div>
            <h1 className="text-xl font-bold">Claude API 真伪检测</h1>
            <p className="text-sm text-gray-400">检测 Anthropic API 端点是否为官方直连</p>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-[340px_1fr] gap-6">
          {/* Left: Form */}
          <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
            <DetectionForm onStart={handleStart} loading={isRunning} />
          </div>

          {/* Right: Results */}
          <div className="space-y-3">
            {/* Summary bar */}
            {state.phases.length > 0 && (
              <div className="flex items-center gap-4 px-4 py-3 bg-gray-900 border border-gray-800 rounded-lg">
                {state.status === "complete" && failCount === 0 && (
                  <>
                    <ShieldCheck size={20} className="text-green-400" />
                    <span className="text-green-400 font-medium">检测通过</span>
                  </>
                )}
                {state.status === "complete" && failCount > 0 && (
                  <>
                    <ShieldAlert size={20} className="text-red-400" />
                    <span className="text-red-400 font-medium">存在异常</span>
                  </>
                )}
                {isRunning && (
                  <span className="text-blue-400 text-sm">
                    检测中... {state.currentPhase || ""}
                  </span>
                )}
                <span className="ml-auto text-xs text-gray-500">
                  {passCount} 通过 / {failCount} 异常 / {state.phases.length} 完成
                </span>
              </div>
            )}

            {/* Benchmark comparison */}
            {state.comparison && state.comparison.has_benchmark && (
              <div className={`px-4 py-3 rounded-lg border ${
                state.comparison.overall_match
                  ? "bg-green-900/20 border-green-800/50"
                  : "bg-yellow-900/20 border-yellow-800/50"
              }`}>
                <div className="flex items-center gap-2">
                  {state.comparison.overall_match ? (
                    <ShieldCheck size={16} className="text-green-400" />
                  ) : (
                    <ShieldAlert size={16} className="text-yellow-400" />
                  )}
                  <span className={`text-sm font-medium ${
                    state.comparison.overall_match ? "text-green-300" : "text-yellow-300"
                  }`}>
                    {state.comparison.overall_match
                      ? "与官方基准完全一致"
                      : "与官方基准存在差异"}
                  </span>
                  <span className="ml-auto text-xs text-gray-500">
                    基准: {state.comparison.benchmark_model}
                  </span>
                </div>
                {!state.comparison.overall_match && state.comparison.comparisons && (
                  <div className="mt-2 space-y-1">
                    {state.comparison.comparisons
                      .filter((c) => c.match === "fail")
                      .map((c) => (
                        <div key={c.phase_name} className="text-xs text-yellow-400">
                          {c.phase_name}: 与基准不一致
                        </div>
                      ))}
                  </div>
                )}
              </div>
            )}
            {state.comparison && !state.comparison.has_benchmark && (
              <div className="px-4 py-3 rounded-lg border bg-gray-900 border-gray-800">
                <span className="text-xs text-gray-500">{state.comparison.message}</span>
              </div>
            )}

            {/* Error */}
            {state.error && (
              <div className="p-4 bg-red-900/20 border border-red-800/50 rounded-lg text-red-300">
                {state.error}
              </div>
            )}

            {/* Phase panels */}
            {state.phases.map((phase, idx) => (
              <PhasePanel key={idx} result={phase} />
            ))}

            {/* Active phase indicator */}
            {state.currentPhase && (
              <div className="border border-gray-800 rounded-lg px-4 py-3 flex items-center gap-3">
                <div className="w-4 h-4 border-2 border-blue-400 border-t-transparent rounded-full animate-spin" />
                <span className="text-gray-300 text-sm">{state.currentPhase}</span>
              </div>
            )}

            {/* Empty state */}
            {state.status === "idle" && (
              <div className="flex flex-col items-center justify-center py-16 text-gray-500">
                <Shield size={48} className="mb-4 opacity-30" />
                <p>输入 API 信息后开始检测</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

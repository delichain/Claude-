import { useState } from "react"
import { ChevronDown, ChevronRight, Check, X, AlertTriangle, Loader2, Minus } from "lucide-react"
import type { PhaseResult } from "../types"
import { CheckItem } from "./CheckItem"
import { CacheTable } from "./CacheTable"
import { EventSequence } from "./EventSequence"

interface Props {
  result: PhaseResult
  isActive?: boolean
}

export function PhasePanel({ result, isActive }: Props) {
  const [expanded, setExpanded] = useState(true)

  return (
    <div className="border border-gray-800 rounded-lg overflow-hidden">
      <button
        type="button"
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center gap-3 px-4 py-3 hover:bg-gray-800/50 transition-colors text-left"
      >
        {expanded ? (
          <ChevronDown size={16} className="text-gray-400 shrink-0" />
        ) : (
          <ChevronRight size={16} className="text-gray-400 shrink-0" />
        )}
        <PhaseStatusIcon status={result.status} isActive={isActive} />
        <span className="font-medium text-white flex-1">{result.phase_name}</span>
        {result.timing_ms != null && (
          <span className="text-xs text-gray-500 font-mono">
            {(result.timing_ms / 1000).toFixed(2)}s
          </span>
        )}
      </button>

      {expanded && (
        <div className="px-4 pb-4 pl-12">
          {result.error && (
            <div className="mb-3 p-2 bg-red-900/20 border border-red-800/50 rounded text-sm text-red-300">
              {result.error}
            </div>
          )}

          {result.checks.map((check) => (
            <CheckItem key={check.key} item={check} />
          ))}

          {result.cache_steps && result.cache_steps.length > 0 && (
            <CacheTable steps={result.cache_steps} />
          )}

          {result.event_sequence && (
            <EventSequence sequence={result.event_sequence} />
          )}
        </div>
      )}
    </div>
  )
}

function PhaseStatusIcon({ status, isActive }: { status: string; isActive?: boolean }) {
  if (isActive) {
    return <Loader2 size={16} className="text-blue-400 animate-spin shrink-0" />
  }
  switch (status) {
    case "pass":
      return <Check size={16} className="text-green-400 shrink-0" />
    case "fail":
      return <X size={16} className="text-red-400 shrink-0" />
    case "warning":
      return <AlertTriangle size={16} className="text-yellow-400 shrink-0" />
    case "error":
      return <X size={16} className="text-red-400 shrink-0" />
    default:
      return <Minus size={16} className="text-gray-500 shrink-0" />
  }
}

import type { CheckItem as CheckItemType } from "../types"
import { Check, X, AlertTriangle, Minus } from "lucide-react"

interface Props {
  item: CheckItemType
}

export function CheckItem({ item }: Props) {
  return (
    <div className="flex items-start gap-3 py-1.5">
      <StatusIcon status={item.status} />
      <div className="flex-1 min-w-0">
        <div className="flex items-baseline gap-3">
          <span className="text-sm text-gray-300 shrink-0">{item.label}</span>
          {item.actual && (
            <span className={`text-sm font-mono truncate ${statusColor(item.status)}`}>
              {item.actual}
            </span>
          )}
        </div>
        {item.detail && (
          <p className="text-xs text-gray-500 mt-0.5">{item.detail}</p>
        )}
      </div>
    </div>
  )
}

function StatusIcon({ status }: { status: string }) {
  switch (status) {
    case "pass":
      return <Check size={16} className="text-green-400 mt-0.5 shrink-0" />
    case "fail":
      return <X size={16} className="text-red-400 mt-0.5 shrink-0" />
    case "warning":
      return <AlertTriangle size={14} className="text-yellow-400 mt-0.5 shrink-0" />
    default:
      return <Minus size={16} className="text-gray-500 mt-0.5 shrink-0" />
  }
}

function statusColor(status: string): string {
  switch (status) {
    case "pass":
      return "text-green-400"
    case "fail":
      return "text-red-400"
    case "warning":
      return "text-yellow-400"
    default:
      return "text-gray-400"
  }
}

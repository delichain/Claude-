import type { CacheStep } from "../types"
import { Check, X, AlertTriangle, Minus } from "lucide-react"

interface Props {
  steps: CacheStep[]
}

export function CacheTable({ steps }: Props) {
  return (
    <div className="mt-3 overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="text-gray-400 text-left">
            <th className="py-1 pr-4 font-medium">步骤</th>
            <th className="py-1 pr-4 font-medium text-right">创建</th>
            <th className="py-1 pr-4 font-medium text-right">读取</th>
            <th className="py-1 pr-4 font-medium text-right">input</th>
            <th className="py-1 pr-4 font-medium text-right">耗时</th>
            <th className="py-1 font-medium text-center">状态</th>
          </tr>
        </thead>
        <tbody>
          {steps.map((step) => (
            <tr key={step.name} className="border-t border-gray-800">
              <td className="py-1.5 pr-4 font-mono text-gray-300">{step.name}</td>
              <td className="py-1.5 pr-4 text-right font-mono text-gray-300">{step.cache_creation}</td>
              <td className="py-1.5 pr-4 text-right font-mono text-gray-300">{step.cache_read}</td>
              <td className="py-1.5 pr-4 text-right font-mono text-gray-300">{step.input_tokens}</td>
              <td className="py-1.5 pr-4 text-right font-mono text-gray-300">
                {(step.time_ms / 1000).toFixed(2)}s
              </td>
              <td className="py-1.5 text-center">
                <StepStatus status={step.status} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

function StepStatus({ status }: { status: string }) {
  switch (status) {
    case "pass":
      return <Check size={14} className="inline text-green-400" />
    case "fail":
      return <X size={14} className="inline text-red-400" />
    case "warning":
      return <AlertTriangle size={14} className="inline text-yellow-400" />
    default:
      return <Minus size={14} className="inline text-gray-500" />
  }
}

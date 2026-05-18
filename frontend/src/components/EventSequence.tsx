interface Props {
  sequence: string
}

export function EventSequence({ sequence }: Props) {
  return (
    <div className="mt-3 p-3 bg-gray-900 rounded-lg border border-gray-800 overflow-x-auto">
      <code className="text-xs text-gray-300 whitespace-pre-wrap break-all leading-relaxed">
        {sequence}
      </code>
    </div>
  )
}

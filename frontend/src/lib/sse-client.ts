import type { SSEEvent } from "../types"

export async function* streamDetection(
  baseUrl: string,
  apiKey: string,
  model: string,
): AsyncGenerator<SSEEvent> {
  const response = await fetch(`/api/detect`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ base_url: baseUrl, api_key: apiKey, model }),
  })

  if (!response.ok) {
    throw new Error(`HTTP ${response.status}: ${await response.text()}`)
  }

  const reader = response.body?.getReader()
  if (!reader) throw new Error("No response body")

  const decoder = new TextDecoder()
  let buffer = ""
  let currentEvent = ""

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split("\n")
    buffer = lines.pop() || ""

    for (const line of lines) {
      if (line.startsWith("event: ")) {
        currentEvent = line.slice(7).trim()
      } else if (line.startsWith("data: ")) {
        const dataStr = line.slice(6)
        try {
          const data = JSON.parse(dataStr)
          yield { type: currentEvent, data } as SSEEvent
        } catch {
          // skip malformed JSON
        }
      }
    }
  }
}

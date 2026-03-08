const BASE_URL = '/api'

export interface AnalyzeRequest {
  code: string
  question: string
  language?: string
  session_id?: string
}

export interface AnalyzeResponse {
  answer: string
  detected_language: string
  session_id: string
  tokens_used?: number
}

export interface HistoryItem {
  id: number
  session_id: string
  code_snippet: string
  question: string
  answer: string
  detected_language: string
  created_at: string
}

export interface ConversationMessage {
  role: 'user' | 'assistant'
  content: string
}

export async function analyzeCode(req: AnalyzeRequest): Promise<AnalyzeResponse> {
  const res = await fetch(`${BASE_URL}/code/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(req),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Unknown error' }))
    throw new Error(err.detail || `HTTP ${res.status}`)
  }
  return res.json()
}

export async function detectLanguage(code: string): Promise<{ language: string; confidence: string }> {
  const res = await fetch(`${BASE_URL}/code/detect-language`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ code }),
  })
  if (!res.ok) throw new Error('Language detection failed')
  return res.json()
}

export async function sendConversation(
  code: string,
  messages: ConversationMessage[],
  language?: string,
  session_id?: string
): Promise<AnalyzeResponse> {
  const res = await fetch(`${BASE_URL}/code/conversation`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ code, messages, language, session_id }),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Unknown error' }))
    throw new Error(err.detail || `HTTP ${res.status}`)
  }
  return res.json()
}

export async function getHistory(
  limit = 20,
  offset = 0,
  session_id?: string
): Promise<{ items: HistoryItem[]; total: number }> {
  const params = new URLSearchParams({ limit: String(limit), offset: String(offset) })
  if (session_id) params.set('session_id', session_id)
  const res = await fetch(`${BASE_URL}/history?${params}`)
  if (!res.ok) throw new Error('Failed to fetch history')
  return res.json()
}

export async function deleteHistoryItem(id: number): Promise<void> {
  const res = await fetch(`${BASE_URL}/history/${id}`, { method: 'DELETE' })
  if (!res.ok) throw new Error('Failed to delete history item')
}

'use client'

import { useState, useCallback, useRef, useEffect } from 'react'
import { v4 as uuidv4 } from 'uuid'
import {
  Terminal, History, Trash2, Zap
} from 'lucide-react'
import CodeEditor from '@/components/CodeEditor'
import ChatPanel from '@/components/ChatPanel'
import HistoryPanel from '@/components/HistoryPanel'
import { analyzeCode, detectLanguage, sendConversation, HistoryItem, ConversationMessage } from '@/lib/api'

interface Message {
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
  tokens?: number
}

const DEFAULT_CODE = `# Paste your code here or try this example
def fibonacci(n):
    if n <= 0:
        return []
    elif n == 1:
        return [0]
    
    sequence = [0, 1]
    for i in range(2, n):
        sequence.append(sequence[-1] + sequence[-2])
    
    return sequence

result = fibonacci(10)
print(f"Fibonacci: {result}")
`

export default function HomePage() {
  const [isMounted, setIsMounted] = useState(false)
  const [code, setCode] = useState(DEFAULT_CODE)
  const [language, setLanguage] = useState('auto')
  const [detectedLanguage, setDetectedLanguage] = useState('python')
  const [messages, setMessages] = useState<Message[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [sessionId, setSessionId] = useState('')
  const [showHistory, setShowHistory] = useState(false)
  const [historyRefreshTrigger, setHistoryRefreshTrigger] = useState(0)
  
  // This ref stores the message history in the format expected by the backend schema: 
  // List[ConversationMessage] { role: str, content: str }
  const conversationHistory = useRef<ConversationMessage[]>([])

  useEffect(() => {
    setIsMounted(true)
    setSessionId(uuidv4())
  }, [])

  const detectLangDebounce = useRef<NodeJS.Timeout>()
  const handleCodeChange = useCallback((newCode: string) => {
    setCode(newCode)
    if (language === 'auto' && newCode.trim().length > 30) {
      clearTimeout(detectLangDebounce.current)
      detectLangDebounce.current = setTimeout(async () => {
        try {
          const result = await detectLanguage(newCode)
          setDetectedLanguage(result.language)
        } catch {}
      }, 800)
    }
  }, [language])

  const handleSend = async (question: string) => {
    if (!code.trim()) {
      setError('Please paste some code first')
      return
    }
    setError(null)
    setIsLoading(true)

    // UI Message state
    const userMsg: Message = { role: 'user', content: question, timestamp: new Date() }
    setMessages(prev => [...prev, userMsg])
    
    // Prepare message list for backend (Current history + the new user question)
    const newInteraction: ConversationMessage = { role: 'user', content: question }
    const updatedHistoryForBackend = [...conversationHistory.current, newInteraction]

    try {
      const currentLang = language === 'auto' ? detectedLanguage : language
      let result

      // If we have history (beyond just this new message), use the ConversationRequest schema
      if (conversationHistory.current.length > 0) {
        result = await sendConversation(
          code,
          updatedHistoryForBackend, // Maps to 'messages' in ConversationRequest
          currentLang,
          sessionId
        )
      } else {
        // First message: uses CodeAnalysisRequest schema
        result = await analyzeCode({
          code,
          question,
          language: currentLang,
          session_id: sessionId,
        })
      }

      const assistantMsg: Message = {
        role: 'assistant',
        content: result.answer,
        timestamp: new Date(),
        tokens: result.tokens_used,
      }
      
      setMessages(prev => [...prev, assistantMsg])
      
      // Update persistent history ref with both user and assistant roles
      conversationHistory.current = [
        ...updatedHistoryForBackend,
        { role: 'assistant', content: result.answer }
      ]

      if (result.detected_language && result.detected_language !== 'unknown') {
        setDetectedLanguage(result.detected_language)
      }

      setHistoryRefreshTrigger(t => t + 1)
    } catch (err: any) {
      setError(err.message || 'Something went wrong')
    } finally {
      setIsLoading(false)
    }
  }

  const handleLoadHistory = (item: HistoryItem) => {
    setCode(item.code_snippet)
    setDetectedLanguage(item.detected_language)
    setMessages([
      { role: 'user', content: item.question, timestamp: new Date(item.created_at) },
      { role: 'assistant', content: item.answer, timestamp: new Date(item.created_at) },
    ])
    // Re-sync history ref for follow-up questions
    conversationHistory.current = [
      { role: 'user', content: item.question },
      { role: 'assistant', content: item.answer },
    ]
    setShowHistory(false)
  }

  const clearSession = () => {
    setMessages([])
    conversationHistory.current = []
    setError(null)
    setSessionId(uuidv4())
  }

  if (!isMounted) {
    return <div className="h-screen bg-[#0a0e1a]" />
  }

  return (
    <div 
      className="flex flex-col h-screen bg-[#0a0e1a] overflow-hidden scanline"
      suppressHydrationWarning
    >
      <header className="flex items-center justify-between px-5 py-3 border-b border-[#1e2a3a] bg-[#070b14] flex-shrink-0">
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2">
            <div className="relative">
              <Terminal size={18} className="text-[#00d4ff]" />
              <span className="absolute -top-0.5 -right-0.5 w-2 h-2 rounded-full bg-[#00ff88] animate-pulse" />
            </div>
            <span className="text-sm font-mono font-bold text-[#c8d6e5] tracking-tight">
              code<span className="text-[#00d4ff]">_</span>assist
            </span>
          </div>
          <div className="h-4 w-px bg-[#1e2a3a]" />
          <div className="flex items-center gap-1.5">
            <span className="w-1.5 h-1.5 rounded-full bg-[#00ff88]" />
            <span className="text-[10px] font-mono text-[#718096]">OpenRouter</span>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-[10px] font-mono text-[#4a5568] hidden sm:block">
            session: {sessionId.slice(0, 8)}
          </span>
          <div className="h-4 w-px bg-[#1e2a3a]" />
          <button
            onClick={clearSession}
            disabled={messages.length === 0}
            className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-mono
                       text-[#718096] hover:text-[#ff4466] transition-colors
                       disabled:opacity-30 disabled:cursor-not-allowed"
          >
            <Trash2 size={11} />
            clear
          </button>
          <button
            onClick={() => setShowHistory(!showHistory)}
            className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-mono rounded
                       border transition-colors
                       ${showHistory
                         ? 'border-[#00d4ff]/50 text-[#00d4ff] bg-[#00d4ff]/5'
                         : 'border-[#1e2a3a] text-[#718096] hover:text-[#00d4ff] hover:border-[#00d4ff]/30'
                       }`}
          >
            <History size={11} />
            history
          </button>
        </div>
      </header>

      <div className="flex flex-1 overflow-hidden">
        <div className={`flex flex-col border-r border-[#1e2a3a] transition-all duration-300 ${showHistory ? 'w-[35%]' : 'w-[50%]'}`}>
          <CodeEditor
            code={code}
            language={language}
            onCodeChange={handleCodeChange}
            onLanguageChange={setLanguage}
            detectedLanguage={detectedLanguage}
          />
        </div>

        <div className={`flex flex-col border-r border-[#1e2a3a] transition-all duration-300 ${showHistory ? 'w-[35%]' : 'w-[50%]'}`}>
          <ChatPanel
            messages={messages}
            isLoading={isLoading}
            error={error}
            onSend={handleSend}
            detectedLanguage={language === 'auto' ? detectedLanguage : language}
          />
        </div>

        {showHistory && (
          <div className="w-[30%] flex flex-col bg-[#0a0e14] overflow-hidden">
            <HistoryPanel
              onLoad={handleLoadHistory}
              onClose={() => setShowHistory(false)}
              refreshTrigger={historyRefreshTrigger}
            />
          </div>
        )}
      </div>

      <footer className="flex items-center justify-between px-5 py-1.5 border-t border-[#1e2a3a] bg-[#070b14] flex-shrink-0">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-1.5">
            <Zap size={10} className="text-[#00ff88]" />
            <span className="text-[10px] font-mono text-[#4a5568]">
              {messages.length > 0 ? `${Math.floor(messages.length / 2)} exchange(s)` : 'ready'}
            </span>
          </div>
          {detectedLanguage && (
            <span className="text-[10px] font-mono text-[#4a5568]">
              lang: <span className="text-[#00d4ff]">{detectedLanguage}</span>
            </span>
          )}
        </div>
        <span className="text-[10px] font-mono text-[#4a5568]">AI Code Assistant v1.0</span>
      </footer>
    </div>
  )
}
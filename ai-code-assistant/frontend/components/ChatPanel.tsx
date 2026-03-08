'use client'

import { useState, useRef, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { Send, Bot, User, Loader2, Zap, Copy, Check, AlertCircle } from 'lucide-react'
import { ConversationMessage } from '@/lib/api'
import { format } from 'date-fns'

interface Message {
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
  tokens?: number
}

interface ChatPanelProps {
  messages: Message[]
  isLoading: boolean
  error: string | null
  onSend: (question: string) => void
  detectedLanguage?: string
}

const QUICK_PROMPTS = [
  'Explain this code',
  'Find bugs',
  'Suggest improvements',
  'Add error handling',
  'Write unit tests',
  'Optimize performance',
]

export default function ChatPanel({
  messages,
  isLoading,
  error,
  onSend,
  detectedLanguage,
}: ChatPanelProps) {
  const [input, setInput] = useState('')
  const [copiedId, setCopiedId] = useState<number | null>(null)
  const bottomRef = useRef<HTMLDivElement>(null)
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isLoading])

  const handleSend = () => {
    const trimmed = input.trim()
    if (!trimmed || isLoading) return
    onSend(trimmed)
    setInput('')
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto'
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const handleTextareaInput = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setInput(e.target.value)
    e.target.style.height = 'auto'
    e.target.style.height = Math.min(e.target.scrollHeight, 120) + 'px'
  }

  const copyToClipboard = async (text: string, idx: number) => {
    await navigator.clipboard.writeText(text)
    setCopiedId(idx)
    setTimeout(() => setCopiedId(null), 2000)
  }

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-2 border-b border-[#1e2a3a] bg-[#0a0e14]">
        <div className="flex items-center gap-2">
          <Bot size={14} className="text-[#00d4ff]" />
          <span className="text-xs font-mono text-[#718096] uppercase tracking-widest">assistant</span>
        </div>
        {detectedLanguage && (
          <span className="text-[10px] font-mono px-2 py-0.5 rounded-full
                           bg-[#00d4ff]/10 border border-[#00d4ff]/20 text-[#00d4ff]">
            {detectedLanguage}
          </span>
        )}
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full gap-6 py-8">
            <div className="text-center">
              <div className="w-16 h-16 mx-auto mb-4 rounded-full bg-[#0f1420] border border-[#1e2a3a]
                              flex items-center justify-center">
                <Zap size={24} className="text-[#00d4ff]" />
              </div>
              <p className="text-sm font-mono text-[#718096]">Paste your code and ask anything</p>
              <p className="text-xs text-[#4a5568] mt-1">bugs · improvements · explanations · tests</p>
            </div>
            {/* Quick Prompts */}
            <div className="grid grid-cols-2 gap-2 w-full max-w-xs">
              {QUICK_PROMPTS.map(prompt => (
                <button
                  key={prompt}
                  onClick={() => onSend(prompt)}
                  className="text-xs font-mono px-3 py-2 rounded border border-[#1e2a3a]
                             bg-[#0f1420] text-[#718096] hover:text-[#00d4ff] hover:border-[#00d4ff]/40
                             transition-all text-left"
                >
                  {prompt}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg, idx) => (
          <div key={idx} className="animate-fade-in">
            {msg.role === 'user' ? (
              <div className="flex items-start gap-3 justify-end">
                <div className="max-w-[85%]">
                  <div className="bg-[#0f1e2e] border border-[#1e3a5a] rounded-lg px-4 py-3
                                  text-sm text-[#c8d6e5] font-mono">
                    {msg.content}
                  </div>
                  <div className="text-[10px] text-[#4a5568] mt-1 text-right font-mono">
                    {format(msg.timestamp, 'HH:mm')}
                  </div>
                </div>
                <div className="w-7 h-7 rounded-full bg-[#1e2a3a] flex items-center justify-center flex-shrink-0 mt-1">
                  <User size={12} className="text-[#718096]" />
                </div>
              </div>
            ) : (
              <div className="flex items-start gap-3">
                <div className="w-7 h-7 rounded-full bg-[#00d4ff]/10 border border-[#00d4ff]/20
                                flex items-center justify-center flex-shrink-0 mt-1">
                  <Bot size={12} className="text-[#00d4ff]" />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="bg-[#0f1420] border border-[#1e2a3a] rounded-lg px-4 py-3 relative group">
                    <div className="markdown-body">
                      <ReactMarkdown remarkPlugins={[remarkGfm]}>
                        {msg.content}
                      </ReactMarkdown>
                    </div>
                    <button
                      onClick={() => copyToClipboard(msg.content, idx)}
                      className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity
                                 p-1.5 rounded bg-[#1e2a3a] text-[#718096] hover:text-[#00d4ff]"
                    >
                      {copiedId === idx ? <Check size={11} /> : <Copy size={11} />}
                    </button>
                  </div>
                  <div className="flex items-center gap-3 mt-1">
                    <span className="text-[10px] text-[#4a5568] font-mono">
                      {format(msg.timestamp, 'HH:mm')}
                    </span>
                    {msg.tokens && (
                      <span className="text-[10px] text-[#4a5568] font-mono">
                        {msg.tokens} tokens
                      </span>
                    )}
                  </div>
                </div>
              </div>
            )}
          </div>
        ))}

        {/* Loading indicator */}
        {isLoading && (
          <div className="flex items-start gap-3 animate-fade-in">
            <div className="w-7 h-7 rounded-full bg-[#00d4ff]/10 border border-[#00d4ff]/20
                            flex items-center justify-center flex-shrink-0">
              <Bot size={12} className="text-[#00d4ff]" />
            </div>
            <div className="bg-[#0f1420] border border-[#1e2a3a] rounded-lg px-4 py-3">
              <div className="flex items-center gap-2">
                <Loader2 size={12} className="text-[#00d4ff] animate-spin" />
                <span className="text-xs font-mono text-[#718096]">analyzing</span>
                <span className="flex gap-1">
                  {[0, 1, 2].map(i => (
                    <span
                      key={i}
                      className="w-1 h-1 rounded-full bg-[#00d4ff] animate-bounce"
                      style={{ animationDelay: `${i * 0.15}s` }}
                    />
                  ))}
                </span>
              </div>
            </div>
          </div>
        )}

        {/* Error */}
        {error && (
          <div className="flex items-start gap-3 animate-fade-in">
            <div className="w-7 h-7 rounded-full bg-[#ff4466]/10 border border-[#ff4466]/20
                            flex items-center justify-center flex-shrink-0">
              <AlertCircle size={12} className="text-[#ff4466]" />
            </div>
            <div className="bg-[#1a0f14] border border-[#ff4466]/30 rounded-lg px-4 py-3">
              <p className="text-xs font-mono text-[#ff4466]">{error}</p>
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Input Area */}
      <div className="border-t border-[#1e2a3a] bg-[#0a0e14] p-3">
        <div className="flex items-end gap-2 bg-[#0f1420] border border-[#1e2a3a] rounded-lg
                        focus-within:border-[#00d4ff]/50 transition-colors p-2">
          <textarea
            ref={textareaRef}
            value={input}
            onChange={handleTextareaInput}
            onKeyDown={handleKeyDown}
            placeholder="Ask about the code... (Enter to send, Shift+Enter for newline)"
            rows={1}
            className="flex-1 bg-transparent text-sm text-[#c8d6e5] placeholder-[#4a5568]
                       resize-none outline-none font-mono leading-relaxed"
            style={{ minHeight: '36px', maxHeight: '120px' }}
          />
          <button
            onClick={handleSend}
            disabled={!input.trim() || isLoading}
            className="flex-shrink-0 w-8 h-8 rounded-md flex items-center justify-center
                       bg-[#00d4ff]/10 border border-[#00d4ff]/30 text-[#00d4ff]
                       hover:bg-[#00d4ff]/20 disabled:opacity-30 disabled:cursor-not-allowed
                       transition-all"
          >
            <Send size={13} />
          </button>
        </div>
        <p className="text-[10px] text-[#4a5568] font-mono mt-1.5 text-center">
          Powered by OpenRouter 
        </p>
      </div>
    </div>
  )
}

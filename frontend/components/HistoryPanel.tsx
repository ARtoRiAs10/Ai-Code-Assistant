'use client'

import { useState, useEffect } from 'react'
import { Clock, Trash2, Code2, ChevronRight, RefreshCw, X } from 'lucide-react'
import { getHistory, deleteHistoryItem, HistoryItem } from '@/lib/api'
import { formatDistanceToNow } from 'date-fns'

interface HistoryPanelProps {
  onLoad: (item: HistoryItem) => void
  onClose: () => void
  refreshTrigger: number
}

const LANG_COLORS: Record<string, string> = {
  python: '#4b8bbe',
  javascript: '#f7df1e',
  typescript: '#3178c6',
  java: '#b07219',
  cpp: '#f34b7d',
  rust: '#dea584',
  go: '#00add8',
  ruby: '#cc342d',
  php: '#4f5d95',
  default: '#00d4ff',
}

function getLangColor(lang: string) {
  return LANG_COLORS[lang?.toLowerCase()] || LANG_COLORS.default
}

export default function HistoryPanel({ onLoad, onClose, refreshTrigger }: HistoryPanelProps) {
  const [items, setItems] = useState<HistoryItem[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(false)
  const [expanded, setExpanded] = useState<number | null>(null)
  const [page, setPage] = useState(0)
  const PAGE_SIZE = 20

  const load = async (reset = false) => {
    setLoading(true)
    try {
      const offset = reset ? 0 : page * PAGE_SIZE
      const data = await getHistory(PAGE_SIZE, offset)
      setItems(reset ? data.items : prev => [...prev, ...data.items])
      setTotal(data.total)
      if (reset) setPage(0)
    } catch (e) {
      console.error('Failed to load history', e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load(true)
  }, [refreshTrigger])

  const handleDelete = async (id: number, e: React.MouseEvent) => {
    e.stopPropagation()
    await deleteHistoryItem(id)
    setItems(prev => prev.filter(i => i.id !== id))
    setTotal(prev => prev - 1)
  }

  return (
    <div className="flex flex-col h-full slide-in-right">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-[#1e2a3a]">
        <div className="flex items-center gap-2">
          <Clock size={13} className="text-[#00d4ff]" />
          <span className="text-xs font-mono text-[#718096] uppercase tracking-widest">history</span>
          <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-[#1e2a3a] text-[#718096]">
            {total}
          </span>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => load(true)}
            disabled={loading}
            className="p-1.5 rounded text-[#718096] hover:text-[#00d4ff] transition-colors"
          >
            <RefreshCw size={12} className={loading ? 'animate-spin' : ''} />
          </button>
          <button
            onClick={onClose}
            className="p-1.5 rounded text-[#718096] hover:text-[#ff4466] transition-colors"
          >
            <X size={12} />
          </button>
        </div>
      </div>

      {/* Items */}
      <div className="flex-1 overflow-y-auto">
        {items.length === 0 && !loading && (
          <div className="flex flex-col items-center justify-center h-full gap-3 p-8">
            <Clock size={32} className="text-[#1e2a3a]" />
            <p className="text-xs font-mono text-[#4a5568] text-center">
              No history yet.<br />Analyze some code to get started.
            </p>
          </div>
        )}

        {items.map(item => (
          <div key={item.id} className="border-b border-[#1e2a3a]/50">
            {/* Item Header */}
            <div
              className="flex items-start gap-3 px-4 py-3 cursor-pointer hover:bg-[#0f1420] transition-colors group"
              onClick={() => setExpanded(expanded === item.id ? null : item.id)}
            >
              <div
                className="w-2 h-2 rounded-full flex-shrink-0 mt-1.5"
                style={{ backgroundColor: getLangColor(item.detected_language) }}
              />
              <div className="flex-1 min-w-0">
                <p className="text-xs text-[#c8d6e5] font-mono truncate">{item.question}</p>
                <div className="flex items-center gap-2 mt-1">
                  <span
                    className="text-[10px] font-mono"
                    style={{ color: getLangColor(item.detected_language) }}
                  >
                    {item.detected_language}
                  </span>
                  <span className="text-[10px] text-[#4a5568] font-mono">
                    {formatDistanceToNow(new Date(item.created_at), { addSuffix: true })}
                  </span>
                </div>
              </div>
              <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                <button
                  onClick={(e) => handleDelete(item.id, e)}
                  className="p-1 rounded text-[#4a5568] hover:text-[#ff4466] transition-colors"
                >
                  <Trash2 size={11} />
                </button>
                <ChevronRight
                  size={12}
                  className={`text-[#4a5568] transition-transform ${expanded === item.id ? 'rotate-90' : ''}`}
                />
              </div>
            </div>

            {/* Expanded Content */}
            {expanded === item.id && (
              <div className="px-4 pb-3 space-y-3 animate-fade-in">
                {/* Code snippet */}
                <div>
                  <div className="flex items-center gap-1 mb-1">
                    <Code2 size={10} className="text-[#4a5568]" />
                    <span className="text-[10px] font-mono text-[#4a5568]">code</span>
                  </div>
                  <pre className="text-[10px] font-mono text-[#718096] bg-[#070b14]
                                  border border-[#1e2a3a] rounded p-2 overflow-x-auto max-h-24">
                    {item.code_snippet.slice(0, 300)}{item.code_snippet.length > 300 ? '...' : ''}
                  </pre>
                </div>

                {/* Answer preview */}
                <div className="text-[11px] text-[#718096] font-mono bg-[#070b14]
                                border border-[#1e2a3a] rounded p-2 max-h-20 overflow-y-auto">
                  {item.answer.slice(0, 200)}{item.answer.length > 200 ? '...' : ''}
                </div>

                <button
                  onClick={() => onLoad(item)}
                  className="w-full text-xs font-mono py-1.5 rounded border border-[#00d4ff]/30
                             text-[#00d4ff] bg-[#00d4ff]/5 hover:bg-[#00d4ff]/10 transition-colors"
                >
                  Load into editor →
                </button>
              </div>
            )}
          </div>
        ))}

        {/* Load more */}
        {items.length < total && (
          <button
            onClick={() => { setPage(p => p + 1); load() }}
            className="w-full py-3 text-xs font-mono text-[#718096] hover:text-[#00d4ff]
                       transition-colors border-t border-[#1e2a3a]"
          >
            load more ({total - items.length} remaining)
          </button>
        )}
      </div>
    </div>
  )
}

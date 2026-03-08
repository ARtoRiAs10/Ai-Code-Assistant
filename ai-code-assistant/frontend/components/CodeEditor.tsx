'use client'

import dynamic from 'next/dynamic'
import { useState, useEffect } from 'react'
import { Code2, ChevronDown } from 'lucide-react'

const MonacoEditor = dynamic(() => import('@monaco-editor/react'), { ssr: false })

const LANGUAGES = [
  'auto', 'python', 'javascript', 'typescript', 'java', 'cpp', 'c',
  'rust', 'go', 'ruby', 'php', 'swift', 'kotlin', 'html', 'css',
  'sql', 'bash', 'json', 'yaml'
]

interface CodeEditorProps {
  code: string
  language: string
  onCodeChange: (code: string) => void
  onLanguageChange: (lang: string) => void
  detectedLanguage?: string
}

export default function CodeEditor({
  code,
  language,
  onCodeChange,
  onLanguageChange,
  detectedLanguage,
}: CodeEditorProps) {
  const [showLangDropdown, setShowLangDropdown] = useState(false)
  const [lineCount, setLineCount] = useState(0)

  useEffect(() => {
    setLineCount(code.split('\n').length)
  }, [code])

  const monacoLang = language === 'auto' ? (detectedLanguage || 'plaintext') : language
  const displayLang = language === 'auto'
    ? (detectedLanguage ? `auto (${detectedLanguage})` : 'auto')
    : language

  return (
    <div className="flex flex-col h-full">
      {/* Editor Toolbar */}
      <div className="flex items-center justify-between px-4 py-2 border-b border-[#1e2a3a] bg-[#0a0e14]">
        <div className="flex items-center gap-2">
          <Code2 size={14} className="text-[#00d4ff]" />
          <span className="text-xs font-mono text-[#718096] uppercase tracking-widest">editor</span>
          <span className="text-xs text-[#4a5568] font-mono">
            — {lineCount} {lineCount === 1 ? 'line' : 'lines'}
          </span>
        </div>

        {/* Language Selector */}
        <div className="relative">
          <button
            onClick={() => setShowLangDropdown(!showLangDropdown)}
            className="flex items-center gap-1.5 px-3 py-1 text-xs font-mono
                       border border-[#1e2a3a] rounded bg-[#0f1420]
                       text-[#00d4ff] hover:border-[#00d4ff]/50 transition-colors"
          >
            <span className="w-2 h-2 rounded-full bg-[#00ff88] animate-pulse" />
            {displayLang}
            <ChevronDown size={10} />
          </button>
          {showLangDropdown && (
            <div className="absolute right-0 top-8 z-50 w-40 max-h-64 overflow-y-auto
                            bg-[#0f1420] border border-[#1e2a3a] rounded shadow-xl">
              {LANGUAGES.map(lang => (
                <button
                  key={lang}
                  onClick={() => { onLanguageChange(lang); setShowLangDropdown(false) }}
                  className={`w-full text-left px-3 py-1.5 text-xs font-mono hover:bg-[#1e2a3a] transition-colors
                    ${language === lang ? 'text-[#00d4ff]' : 'text-[#718096]'}`}
                >
                  {lang}
                </button>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Monaco Editor */}
      <div className="flex-1 overflow-hidden">
        <MonacoEditor
          height="100%"
          language={monacoLang === 'cpp' ? 'cpp' : monacoLang === 'unknown' ? 'plaintext' : monacoLang}
          value={code}
          onChange={(val) => onCodeChange(val || '')}
          theme="vs-dark"
          options={{
            fontSize: 13,
            fontFamily: "'JetBrains Mono', 'Fira Code', monospace",
            fontLigatures: true,
            minimap: { enabled: false },
            scrollBeyondLastLine: false,
            lineNumbers: 'on',
            renderLineHighlight: 'line',
            cursorBlinking: 'smooth',
            smoothScrolling: true,
            padding: { top: 12, bottom: 12 },
            automaticLayout: true,
            tabSize: 2,
            wordWrap: 'on',
            overviewRulerBorder: false,
            scrollbar: {
              verticalScrollbarSize: 6,
              horizontalScrollbarSize: 6,
            },
          }}
        />
      </div>

      {/* Status Bar */}
      <div className="flex items-center justify-between px-4 py-1.5
                      border-t border-[#1e2a3a] bg-[#070b14]">
        <div className="flex items-center gap-3">
          {detectedLanguage && language === 'auto' && (
            <span className="text-[10px] font-mono text-[#00ff88]">
              ⚡ detected: {detectedLanguage}
            </span>
          )}
        </div>
        <span className="text-[10px] font-mono text-[#4a5568]">
          {code.length} chars
        </span>
      </div>
    </div>
  )
}

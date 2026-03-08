import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'AI Code Assistant',
  description: 'AI-powered code analysis, bug detection & improvement suggestions',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" className="dark">
      <body className="h-screen overflow-hidden bg-[#0a0e1a]">
        {children}
      </body>
    </html>
  )
}

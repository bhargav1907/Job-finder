import type { ReactNode } from 'react'

type Tone = 'info' | 'error' | 'success'

interface StatusNoteProps {
  tone: Tone
  title: string
  children?: ReactNode
  action?: ReactNode
}

const TONES: Record<Tone, string> = {
  info: 'border-l-accent text-accent-strong',
  error: 'border-l-danger text-danger',
  success: 'border-l-success text-success',
}

export function StatusNote({
  tone,
  title,
  children,
  action,
}: StatusNoteProps) {
  return (
    <div
      role={tone === 'error' ? 'alert' : 'status'}
      className={`border border-line border-l-2 bg-transparent px-4 py-3 ${TONES[tone]}`}
    >
      <p className="font-display text-lg leading-tight">{title}</p>
      {children ? (
        <div className="mt-1 text-[13px] leading-relaxed text-muted">
          {children}
        </div>
      ) : null}
      {action ? <div className="mt-3">{action}</div> : null}
    </div>
  )
}

import type { CSSProperties } from 'react'
import { formatScore } from '../lib/format'

interface FitSealProps {
  score: number
  size?: 'sm' | 'lg'
}

const RADIUS = 43
const CIRCUMFERENCE = 2 * Math.PI * RADIUS

export function FitSeal({ score, size = 'lg' }: FitSealProps) {
  const rounded = formatScore(score)
  const bounded = Math.max(0, Math.min(100, score))
  const offset = CIRCUMFERENCE * (1 - bounded / 100)
  const style = {
    '--seal-circumference': `${CIRCUMFERENCE}`,
    '--seal-offset': `${offset}`,
  } as CSSProperties

  return (
    <div
      role="img"
      aria-label={`Fit score ${rounded} out of 100`}
      className={`fit-seal ${size === 'sm' ? 'fit-seal-sm' : 'fit-seal-lg'}`}
      style={style}
    >
      <svg viewBox="0 0 92 92" aria-hidden="true" focusable="false">
        <circle className="fit-seal-track" cx="46" cy="46" r={RADIUS} />
        <circle className="fit-seal-arc" cx="46" cy="46" r={RADIUS} />
      </svg>
      <span className="fit-seal-core" aria-hidden="true">
        <span className="fit-seal-score">{rounded}</span>
        <span className="fit-seal-label">fit</span>
      </span>
    </div>
  )
}

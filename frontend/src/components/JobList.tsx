import { useEffect, useRef, useState } from 'react'
import type { KeyboardEvent } from 'react'
import type { RecommendationItem } from '../types'
import { JobRow } from './JobRow'

interface JobListProps {
  known: RecommendationItem[]
  unstated: RecommendationItem[]
  selectedJobId: number | null
  onSelect: (jobId: number) => void
  isLoading: boolean
  isRefreshing?: boolean
  error: string | null
  onRetry: () => void
  onClearFilters: () => void
  activeCount: number
}

function RankingProgress({ label }: { label: string }) {
  const [elapsed, setElapsed] = useState(0)

  useEffect(() => {
    const timer = window.setInterval(() => {
      setElapsed((seconds) => seconds + 1)
    }, 1000)
    return () => window.clearInterval(timer)
  }, [])

  return (
    <>
      <p className="text-[12px] text-muted" role="status">
        {label}
        {elapsed > 2 ? (
          <span className="font-data" aria-hidden="true">
            , {elapsed}s
          </span>
        ) : (
          '…'
        )}
      </p>
      <div className="progress-track mt-2" aria-hidden="true">
        <span className="progress-bar" />
      </div>
      {elapsed >= 12 ? (
        <p className="mt-2 text-[12px] text-faint" aria-live="polite">
          Still working. This is taking longer than usual.
        </p>
      ) : null}
    </>
  )
}

function RankingState() {
  return (
    <section aria-busy="true">
      <RankingProgress label="Ranking fit across the openings" />
      <ul className="mt-4">
        {[0, 1, 2, 3].map((row) => (
          <li key={row} className="skeleton-row" aria-hidden="true">
            <span className="skeleton-mark" />
            <span className="min-w-0 flex-1">
              <span className="skeleton-bar w-3/4" />
              <span className="skeleton-bar mt-2 w-1/2" />
            </span>
          </li>
        ))}
      </ul>
    </section>
  )
}

export function JobList({
  known,
  unstated,
  selectedJobId,
  onSelect,
  isLoading,
  isRefreshing = false,
  error,
  onRetry,
  onClearFilters,
  activeCount,
}: JobListProps) {
  const rowRefs = useRef(new Map<number, HTMLButtonElement>())
  const rows = [...known, ...unstated]
  const selected = rows.find((item) => item.job.id === selectedJobId)
  const total = rows.length
  const [animateRows, setAnimateRows] = useState(true)

  useEffect(() => {
    if (!animateRows || total === 0) return
    const timer = window.setTimeout(() => setAnimateRows(false), 420)
    return () => window.clearTimeout(timer)
  }, [animateRows, total])

  function handleKeyDown(
    event: KeyboardEvent<HTMLLIElement>,
    jobId: number,
  ) {
    const index = rows.findIndex((item) => item.job.id === jobId)
    if (index === -1) return

    let next = index
    if (event.key === 'ArrowDown') next = Math.min(total - 1, index + 1)
    else if (event.key === 'ArrowUp') next = Math.max(0, index - 1)
    else if (event.key === 'Home') next = 0
    else if (event.key === 'End') next = total - 1
    else return

    const target = rows[next]
    if (!target) return

    event.preventDefault()
    onSelect(target.job.id)
    rowRefs.current.get(target.job.id)?.focus()
  }

  if (isLoading) {
    return <RankingState />
  }

  if (error) {
    return (
      <div className="mt-4 border border-line border-l-2 border-l-danger px-4 py-3">
        <p role="alert" className="text-[13px] text-danger">
          {error}
        </p>
        <button
          type="button"
          onClick={onRetry}
          className="mt-3 border border-line-strong px-3 py-1.5 text-[12px] text-ink transition-colors hover:border-accent hover:text-accent-strong max-md:min-h-11"
        >
          Retry
        </button>
      </div>
    )
  }

  if (total === 0) {
    return (
      <div className="mt-6 border-t border-line pt-6">
        {activeCount > 0 ? (
          <>
            <p className="font-display text-2xl leading-[1.15] tracking-[-0.015em]">
              No roles match these filters.
            </p>
            <p className="mt-2 text-[13px] text-muted">
              Try a broader role, location, or pay floor.
            </p>
            <button
              type="button"
              onClick={onClearFilters}
              className="mt-4 border border-accent px-3 py-1.5 text-[12px] text-accent-strong transition-colors hover:bg-accent hover:text-desk max-md:min-h-11"
            >
              Clear filters
            </button>
          </>
        ) : (
          <>
            <p className="font-display text-2xl leading-[1.15] tracking-[-0.015em]">
              No openings loaded.
            </p>
            <p className="mt-2 text-[13px] text-muted">
              Load the demo corpus from the backend:
            </p>
            <code className="mt-3 block border border-line bg-sunken px-3 py-2 font-data text-[12px] text-muted">
              python -m app.cli ingest
            </code>
          </>
        )}
      </div>
    )
  }

  return (
    <>
      <p className="sr-only" aria-live="polite">
        {selected ? `${selected.job.title} selected.` : ''}
      </p>

      {isRefreshing ? (
        <div className="mt-2" aria-busy="true">
          <RankingProgress label="Re-ranking fit with the new filters" />
        </div>
      ) : null}

      <p className="mt-2 font-data text-[11.5px] text-faint" aria-live="polite">
        {total} {total === 1 ? 'role' : 'roles'} shown
      </p>

      {known.length > 0 ? (
        <section className="mt-5" aria-labelledby="known-pay-heading">
          <div className="flex items-baseline justify-between border-b border-line-strong pb-2">
            <h2
              id="known-pay-heading"
              className="font-data text-[11.5px] font-normal text-ink"
            >
              With listed pay
            </h2>
            <span className="font-data text-[11px] text-faint">
              {known.length}
            </span>
          </div>
          <ul>
            {known.map((item, index) => (
              <JobRow
                key={item.job.id}
                item={item}
                rank={index + 1}
                selected={item.job.id === selectedJobId}
                animate={animateRows}
                onSelect={onSelect}
                onKeyDown={(event) => handleKeyDown(event, item.job.id)}
                rowRef={(element) => {
                  if (element) rowRefs.current.set(item.job.id, element)
                  else rowRefs.current.delete(item.job.id)
                }}
              />
            ))}
          </ul>
        </section>
      ) : null}

      {unstated.length > 0 ? (
        <section className="mt-8" aria-labelledby="unstated-pay-heading">
          <div className="flex items-baseline justify-between border-b border-line-strong pb-2">
            <h2
              id="unstated-pay-heading"
              className="font-data text-[11.5px] font-normal text-ink"
            >
              Pay not stated
            </h2>
            <span className="font-data text-[11px] text-faint">
              {unstated.length}
            </span>
          </div>
          <ul>
            {unstated.map((item, index) => (
              <JobRow
                key={item.job.id}
                item={item}
                rank={known.length + index + 1}
                selected={item.job.id === selectedJobId}
                animate={animateRows}
                onSelect={onSelect}
                onKeyDown={(event) => handleKeyDown(event, item.job.id)}
                rowRef={(element) => {
                  if (element) rowRefs.current.set(item.job.id, element)
                  else rowRefs.current.delete(item.job.id)
                }}
              />
            ))}
          </ul>
        </section>
      ) : null}
    </>
  )
}

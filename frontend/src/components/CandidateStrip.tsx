import { formatYears } from '../lib/format'
import type { FilterState } from '../lib/filters'
import type { Resume } from '../types'
import { FilterPanel } from './FilterPanel'
import { ChevronDownIcon } from './icons'

interface CandidateStripProps {
  resume: Resume
  filters: FilterState
  onChange: (next: FilterState) => void
  onClear: () => void
  activeCount: number
}

export function CandidateStrip({
  resume,
  filters,
  onChange,
  onClear,
  activeCount,
}: CandidateStripProps) {
  const profile = resume.profile

  return (
    <div className="border-b border-line bg-sunken px-4 sm:px-5">
      <details>
        <summary className="candidate-refine-summary">
          <span className="min-w-0">
            <span className="block text-[15px] font-medium leading-tight">
              {profile.name}
            </span>
            <span className="mt-0.5 block font-data text-[11px] text-faint">
              {formatYears(profile.total_years_experience)},{' '}
              {profile.location || 'Location not stated'}
            </span>
          </span>
          <span className="inline-flex shrink-0 items-center gap-1.5 font-data text-[11px] text-muted">
            Refine
            {activeCount > 0 ? (
              <span className="text-faint">({activeCount})</span>
            ) : null}
            <ChevronDownIcon className="h-3.5 w-3.5" />
          </span>
        </summary>
        <div className="pb-4">
          <FilterPanel
            idPrefix="strip"
            variant="strip"
            filters={filters}
            onChange={onChange}
            onClear={onClear}
            activeCount={activeCount}
          />
        </div>
      </details>
    </div>
  )
}

import type { FilterState } from '../lib/filters'
import { ChevronDownIcon } from './icons'

interface FilterPanelProps {
  idPrefix: string
  filters: FilterState
  onChange: (next: FilterState) => void
  onClear: () => void
  activeCount: number
  variant?: 'rail' | 'strip'
}

const EXPERIENCE = [
  { value: '', label: 'Any experience' },
  { value: '0', label: 'Fresher' },
  { value: '1', label: '1 year' },
  { value: '2', label: '2 years' },
  { value: '3', label: '3 years' },
  { value: '5', label: '5 years' },
  { value: '8', label: '8+ years' },
]

export function FilterPanel({
  idPrefix,
  filters,
  onChange,
  onClear,
  activeCount,
  variant = 'rail',
}: FilterPanelProps) {
  const update = (patch: Partial<FilterState>) =>
    onChange({ ...filters, ...patch })

  return (
    <div>
      {variant === 'rail' || activeCount > 0 ? (
        <div className="flex items-baseline justify-between gap-3">
          {variant === 'rail' ? (
            <p className="text-[15px] font-medium leading-none">Refine</p>
          ) : (
            <span />
          )}
          {activeCount > 0 ? (
            <button
              type="button"
              onClick={onClear}
              className="text-[11px] text-muted underline decoration-line-strong underline-offset-2 transition-colors hover:text-ink"
            >
              Clear filters
            </button>
          ) : null}
        </div>
      ) : null}

      <div
        className={`filter-fields ${
          variant === 'strip' ? 'filter-fields-strip' : ''
        }`}
      >
        <div className="filter-field">
          <label htmlFor={`${idPrefix}-role`} className="font-data">
            Role
          </label>
          <input
            id={`${idPrefix}-role`}
            className="filter-input"
            value={filters.role}
            onChange={(event) => update({ role: event.target.value })}
            placeholder="AI Engineer"
            autoComplete="off"
          />
        </div>

        <div className="filter-field">
          <label htmlFor={`${idPrefix}-location`} className="font-data">
            Location
          </label>
          <input
            id={`${idPrefix}-location`}
            className="filter-input"
            value={filters.location}
            onChange={(event) => update({ location: event.target.value })}
            placeholder="Bengaluru"
            autoComplete="off"
          />
        </div>

        <div className="filter-field">
          <label htmlFor={`${idPrefix}-experience`} className="font-data">
            Experience
          </label>
          <div className="filter-select-wrap">
            <select
              id={`${idPrefix}-experience`}
              className="filter-input filter-select"
              value={filters.experienceYears}
              onChange={(event) =>
                update({ experienceYears: event.target.value })
              }
            >
              {EXPERIENCE.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
            <ChevronDownIcon />
          </div>
        </div>

        <div className="filter-field">
          <label htmlFor={`${idPrefix}-salary`} className="font-data">
            Minimum pay
          </label>
          <div className="relative">
            <input
              id={`${idPrefix}-salary`}
              className="filter-input"
              type="number"
              min="0"
              inputMode="numeric"
              value={filters.salaryMin}
              onChange={(event) => update({ salaryMin: event.target.value })}
              placeholder="Any"
            />
            <span className="filter-suffix font-data">LPA</span>
          </div>
        </div>

        <label className="filter-check flex items-center gap-2 text-[12px] text-muted">
          <input
            type="checkbox"
            checked={filters.remote}
            onChange={(event) => update({ remote: event.target.checked })}
            style={{ accentColor: 'var(--color-accent)' }}
          />
          Remote only
        </label>
      </div>
    </div>
  )
}

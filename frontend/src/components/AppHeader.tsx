import markInk from '../assets/fla-mark-ink.png'
import markWhite from '../assets/fla-mark-white.png'
import { FileIcon, MoonIcon, SunIcon } from './icons'
import type { Resume } from '../types'
import type { Theme } from '../lib/theme'

interface AppHeaderProps {
  resume: Resume | null
  theme: Theme
  onToggleTheme: (theme: Theme) => void
  onReplace: () => void
}

export function AppHeader({
  resume,
  theme,
  onToggleTheme,
  onReplace,
}: AppHeaderProps) {
  return (
    <header className="sticky top-0 z-30 flex h-14 items-center justify-between gap-4 border-b border-line bg-desk px-4 sm:px-6">
      <a
        href="/"
        className="flex min-w-0 items-center text-ink no-underline"
        aria-label="FLA Placement Office home"
      >
        <img
          src={markWhite}
          alt=""
          aria-hidden="true"
          className="brand-mark brand-mark-white"
        />
        <img
          src={markInk}
          alt=""
          aria-hidden="true"
          className="brand-mark brand-mark-ink"
        />
        <span className="brand-divider hidden md:block" aria-hidden="true" />
        <span className="hidden font-data text-[10px] uppercase tracking-[0.14em] text-muted md:inline">
          Placement Office
        </span>
      </a>

      <div className="flex shrink-0 items-center gap-3 sm:gap-4">
        <span
          className="inline-flex items-center gap-1.5 whitespace-nowrap text-[11px] text-muted"
          title="Seed listings from data/seed_jobs.json. Not live postings."
        >
          <span
            aria-hidden="true"
            className="h-1.5 w-1.5 rounded-full border border-faint"
          />
          Demo data
        </span>

        {resume ? (
          <button
            type="button"
            onClick={onReplace}
            className="hidden items-center gap-1.5 border border-line px-2.5 py-1.5 text-[12px] text-muted transition-colors hover:border-line-strong hover:text-ink sm:inline-flex max-md:min-h-11 max-md:px-3"
          >
            <FileIcon className="h-3.5 w-3.5" />
            Replace resume
          </button>
        ) : null}

        <div
          className="flex items-center border border-line p-0.5"
          role="group"
          aria-label="Theme"
        >
          <button
            type="button"
            aria-pressed={theme === 'dark'}
            aria-label="Night theme"
            onClick={() => onToggleTheme('dark')}
            className={`flex items-center gap-1.5 px-2 py-1 text-[11px] transition-colors max-md:min-h-11 max-md:min-w-11 max-md:justify-center max-md:px-0 ${
              theme === 'dark'
                ? 'bg-raised text-ink'
                : 'text-muted hover:text-ink'
            }`}
          >
            <MoonIcon className="h-3.5 w-3.5" />
            <span className="hidden md:inline">Night</span>
          </button>
          <button
            type="button"
            aria-pressed={theme === 'light'}
            aria-label="Day theme"
            onClick={() => onToggleTheme('light')}
            className={`flex items-center gap-1.5 px-2 py-1 text-[11px] transition-colors max-md:min-h-11 max-md:min-w-11 max-md:justify-center max-md:px-0 ${
              theme === 'light'
                ? 'bg-raised text-ink'
                : 'text-muted hover:text-ink'
            }`}
          >
            <SunIcon className="h-3.5 w-3.5" />
            <span className="hidden md:inline">Day</span>
          </button>
        </div>
      </div>
    </header>
  )
}

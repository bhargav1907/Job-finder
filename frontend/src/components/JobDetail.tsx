import {
  formatPosted,
  formatRoleFamily,
  formatSalary,
} from '../lib/format'
import type { RecommendationItem } from '../types'
import { FitSeal } from './FitSeal'
import { StatusNote } from './StatusNote'
import { ArrowLeftIcon, ExternalIcon } from './icons'

interface JobDetailProps {
  item: RecommendationItem
  onBack?: () => void
}

export function JobDetail({ item, onBack }: JobDetailProps) {
  const { job } = item
  const posted = formatPosted(job.posted_at)

  return (
    <article className="case-file">
      {onBack ? (
        <button
          type="button"
          onClick={onBack}
          className="mb-4 inline-flex min-h-11 items-center gap-1.5 text-[12px] text-muted transition-colors hover:text-ink md:hidden"
        >
          <ArrowLeftIcon className="h-3.5 w-3.5" />
          Back to shortlist
        </button>
      ) : null}

      <header className="flex items-start justify-between gap-5 border-b border-line-strong pb-5">
        <div className="min-w-0">
          <p className="break-words font-data text-[10.5px] tracking-[0.04em] text-faint">
            {job.company}
          </p>
          <h2 className="mt-1 break-words font-display text-[32px] leading-[1.08] tracking-[-0.02em] max-lg:text-[30px] max-md:text-[28px]">
            {job.title}
          </h2>
          <p className="mt-2 break-words text-[13px] text-muted">
            {job.location || 'Location not stated'}
          </p>
        </div>
        <FitSeal score={item.score} size="lg" />
      </header>

      <dl className="case-facts">
        <div>
          <dt>Pay</dt>
          <dd>{formatSalary(job)}</dd>
        </div>
        <div>
          <dt>Level</dt>
          <dd className="capitalize">{job.seniority}</dd>
        </div>
        <div>
          <dt>Field</dt>
          <dd>{formatRoleFamily(job.role_family)}</dd>
        </div>
        <div>
          <dt>Work</dt>
          <dd>{job.remote ? 'Remote' : 'On-site'}</dd>
        </div>
        {posted ? (
          <div>
            <dt>Posted</dt>
            <dd>{posted.replace(/^Posted /, '')}</dd>
          </div>
        ) : null}
      </dl>

      <section className="mt-8">
        <h3 className="case-heading">Why this fits</h3>
        {!item.reranked ? (
          <div className="mt-3">
            <StatusNote tone="info" title="Ranked by retrieval only">
              <p>No written explanation yet.</p>
            </StatusNote>
          </div>
        ) : item.reasons.length > 0 ? (
          <ul className="case-list mt-3">
            {item.reasons.map((reason) => (
              <li key={reason}>{reason}</li>
            ))}
          </ul>
        ) : (
          <p className="mt-2 text-[13px] text-muted">
            No reasons were returned for this role.
          </p>
        )}
      </section>

      <section className="mt-7">
        <h3 className="case-heading">What to build next</h3>
        {item.gaps.length > 0 ? (
          <ul className="mt-3 flex flex-wrap gap-2">
            {item.gaps.map((gap) => (
              <li
                key={gap}
                className="rounded-[2px] border border-line px-2 py-1 text-[12px] text-muted"
              >
                {gap}
              </li>
            ))}
          </ul>
        ) : (
          <p className="mt-2 text-[13px] text-muted">No skill gaps reported.</p>
        )}
      </section>

      <section className="mt-7">
        <h3 className="case-heading">Skills you match</h3>
        {item.matched_skills.length > 0 ? (
          <p className="mt-2 text-[13px] text-muted">
            {item.matched_skills.join(', ')}
          </p>
        ) : (
          <p className="mt-2 text-[13px] text-muted">
            No overlapping skills found.
          </p>
        )}
      </section>

      <section className="mt-7">
        <h3 className="case-heading">Role details</h3>
        <dl className="case-ledger mt-2">
          <div>
            <dt>Listed skills</dt>
            <dd className="text-right">
              {job.skills.length > 0 ? job.skills.join(', ') : 'Not stated'}
            </dd>
          </div>
          <div>
            <dt>Source</dt>
            <dd>{job.source}</dd>
          </div>
        </dl>
      </section>

      <a
        href={job.url}
        target="_blank"
        rel="noreferrer"
        className="mt-8 inline-flex min-h-9 items-center gap-1.5 rounded-[2px] border border-accent px-3.5 py-2 text-[13px] text-accent-strong transition-colors hover:bg-accent hover:text-desk max-md:min-h-11"
      >
        Open original posting
        <ExternalIcon className="h-3.5 w-3.5" />
      </a>
    </article>
  )
}

# Frontend Redesign — "Quiet Signal"

Direction C (editorial rethink): simple, elegant, futuristic. Status: approved
2026-11-30; implementation in progress.

## Intent

The M5 UI is a functioning "placement-desk dossier": three panes, dossier type, dark
default. It reads as rudimentary because the visual system stops at tokens — hierarchy,
spacing rhythm, states, and interaction detail are ad hoc. This redesign keeps the
information architecture and replaces the visual system with one that feels designed:
quiet, precise, luminous, editorial. It should look like a tool a design-literate
placement office would ship, not like a generated dashboard or a sci-fi mockup.

## Goals

- A committed visual identity: one accent, one bold moment, everything else disciplined.
- Clear hierarchy on every screen: what to look at first, second, third.
- Designed states: loading, refreshing, empty, error, drag, selected.
- Interaction detail that answers actions (hover, press, focus, selection, seal draw).
- Both themes designed, not inverted. Dark stays the default (invariant 17).
- Preserve behavior: three-pane IA, breakpoints, URL state, keyboard nav, API calls,
  demo badge, theme persistence.

## Non-goals

- No IA or routing changes; no new screens.
- No backend/API changes.
- No new dependencies (no shadcn, no Radix, no Motion library).
- No landing-page treatment: no hero images, gradient blobs, scroll effects, parallax.
- No rebrand of product copy beyond the upload headline/subcopy.

## Anti-goals

- Looking like an AI-default page: cream + serif + terracotta, near-black + acid accent,
  identical rounded cards with soft shadows, ALL-CAPS eyebrows, middle-dot meta strings.
- Neon/cyberpunk "futuristic" (glow everywhere, glass panels, grid horizons).
- Decoration that does not encode information.
- Motion for its own sake, or motion that replays on every filter change.

## Constraints & invariants

- React + TypeScript strict + Tailwind v4 (`@theme` in `src/index.css`), existing fonts
  (Newsreader Variable, Recursive Variable) — no new packages.
- Layout: ≥1280px rail 272 / list 400 / detail fluid; 768–1279 strip + list + detail;
  <768 stacked with list↔detail. URL carries `resume`/`job`. Keyboard list nav. Demo
  badge at every width.
- Tests: `npm test`, `npm run build`, `npm run test:visual` must pass. Screenshots are
  regenerated intentionally and reviewed; no test is weakened or skipped.
- Accessibility floor: WCAG AA text contrast, visible focus, reduced motion respected,
  touch targets ≥44px on mobile, color never the only signal.
- `frontend/src/api.ts` untouched.

## Builder-check resolutions

- Tablet (768–1279) keeps the list and detail side by side; only <768 swaps the list for
  the detail. The earlier draft said tablet swaps; that was wrong and is corrected.
- The rail keeps the candidate dossier above "Refine"; the mockup now shows it. No
  candidate content is removed and the rail tests stay valid.
- "Replace resume" stays hidden below 640px, matching today. An icon-only 44px control
  is a recommended follow-up, not part of this visual-only pass.
- The detail title uses display-l (32px); display-m (24px) is for the upload panel and
  empty-state headlines. This keeps the detail heading dominant.
- Mockup pass (2026-11-30) confirmed the direction and fixed three responsive details:
  the 4-column detail ledger wraps pay at 768, so the ledger is 2 columns below 1024;
  the detail title and seal step down to 30/80 at 768–1023 and 28/76 below 768; rows
  use 10×10 padding to land at 68–76. The strip meta and upload formats use commas, not
  middle dots (an anti-goal). Mobile touch targets are 44px.

## Approaches considered

1. **In-place visual-system evolution (chosen).** Rewrite theme tokens and component CSS,
   adjust Tailwind classes in the 8 UI components. Keeps structure, behavior, and tests.
   Smallest real change; risk is localized to CSS/class churn.
2. **Parallel v2 components behind a flag.** Cleaner slate, easy rollback, but duplicates
   every component and test for a demo-sized app. Rejected.
3. **Adopt a component library (shadcn/Radix).** Faster primitives, but a new dependency
   needs approval, brings a generic look, and is overkill for ~8 components. Rejected.

Motion is CSS-only; the existing global reduced-motion guard stays.

## The visual system

### Concept: Quiet Signal

An editorial journal crossed with a precision instrument. Newsreader carries the voice;
Recursive carries the interface and its data. Hairlines and whitespace do the structural
work. One cool "signal" blue marks what is live and actionable. The fit seal in the detail
pane is the single bold moment; everything around it stays quiet.

### Color

Old token names described the old palette, so they are renamed (mechanical, no behavior
change): `brass → accent`, `brass-strong → accent-strong`, `rust → danger`, `ok → success`.
`desk/raised/sunken/line/line-strong/ink/muted/faint` keep their names.

| Token           | Dark      | Light     | Role                                  |
| --------------- | --------- | --------- | ------------------------------------- |
| `desk`          | `#0B0E12` | `#F5F7FA` | page background                       |
| `raised`        | `#11151B` | `#FFFFFF` | panels, rows, intake plane            |
| `sunken`        | `#080A0E` | `#EDF0F4` | wells, code blocks                    |
| `line`          | `#222A35` | `#DCE1E8` | hairlines, dividers                   |
| `line-strong`   | `#3A4454` | `#B8C1CD` | interactive borders, group rules      |
| `ink`           | `#E9EDF2` | `#0E1520` | primary text                          |
| `muted`         | `#A5AFBC` | `#4E5B6B` | secondary text                        |
| `faint`         | `#75808F` | `#5F6A78` | meta text, ranks, counts              |
| `accent`        | `#7C9BFF` | `#2F5BD8` | links, focus, selection, seal         |
| `accent-strong` | `#A9C0FF` | `#1F44B4` | accent text hover/active              |
| `danger`        | `#FF8F80` | `#A93A2E` | errors                                |
| `success`       | `#7ED0A8` | `#2E6B4B` | positive status                       |

No gradients as decoration. The only tinted surfaces are the selected row
(`color-mix(in srgb, var(--color-accent) 7%, var(--color-raised))`), the focus ring
(`color-mix(... 18%, transparent)`), and the seal halo (8% accent). Contrast is verified
with a script: every text pair is ≥4.5:1 on `desk`, `raised`, and `sunken` in both themes
(lowest: light `faint` on `sunken`, 4.81:1). If a later value changes, adjust it rather
than ship below 4.5:1.

### Typography

- Display: **Newsreader Variable**, 400/500, italic reserved for the wordmark only.
- UI: **Recursive Variable**, 400/500, body `font-variation-settings: 'MONO' 0`.
- Data: Recursive with `'MONO' 1` (the `.font-data` utility) for ranks, scores, pay,
  counts, timestamps, field labels.
- Scale: display-xl `clamp(2.25rem, 5vw, 3.5rem)/1.02`, tracking `-0.025em`;
  display-l `2rem/1.08`, `-0.02em`; display-m `1.5rem/1.15`, `-0.015em`;
  body `0.9375rem/1.5`; prose `1.65`; small `0.8125rem/1.5`; micro `0.71875rem/1.4`, `0.01em`.
- Measure ≤ 68ch for prose. Sentence case everywhere; no ALL-CAPS labels.
- One family for display and one for UI/data; no third face.

### Space, layout, shape

- 4px base. Steps: 4, 8, 12, 16, 24, 32, 48, 64. Pane padding 24; section gap 32;
  field gap 16; row padding 10×10 (68–76px rows); header 56.
- Radii: 2px for controls/chips, 3px for the seal ring. Rows are square, separated by
  hairlines. No drop shadows; borders do the work.
- Texture: keep the existing subtle noise overlay at 3% (dark) / 2.5% (light). Nothing
  else — no dot grids, no glows.

### Motion

- Tokens: `--ease-out: cubic-bezier(0.22, 0.61, 0.36, 1)`; durations 140ms (micro),
  180ms (UI), 220ms (panels), 360ms (seal).
- First result set: rows rise 6px + fade, 24ms stagger, first 8 rows only.
- Row hover: raised background, 140ms. Selected: 2px inset accent bar. Press:
  background deepens. Buttons press `scale(0.98)`.
- Detail content fades + slides 6px on job change, 200ms, keyed by job id.
- Fit seal: ring stroke draws in 360ms on mount; the number is static (no count-up).
- Progress: indeterminate 2px bar, 1.2s. Reduced motion: fill, no sweep.
- No ambient loops, scroll-triggered effects, or hover animations on every card.
- The existing `prefers-reduced-motion` block stays and covers everything.

## Screen designs

### Shell

- 56px sticky header, `desk` background, 1px bottom hairline, no blur.
- Wordmark: the real FLA mark (30px desktop, 28px mobile, mono white/ink per theme),
  a 1px `line-strong` divider, then "PLACEMENT OFFICE" in 10px mono, 0.14em tracking,
  `muted`. Revised 2026-12-02 after a header study: the real mark replaced the ring and
  the serif wordmark. Keep the existing `aria-label`; the images are decorative. The
  source asset is a mono crop until the official SVG is supplied.
- Right: demo badge (6px hollow ring in `muted` + "Demo data", visible at every width;
  the signal accent is reserved for live/actionable things), theme segmented control
  (keep `aria-pressed` and labels), "Replace resume" text button.
  Existing visibility is preserved (hidden below 640px); an icon-only 44px replacement
  control is a recommended follow-up, outside this visual-only scope.
- Footer: hairline, 11px faint, existing sentence.

### Upload (desktop ≥1024, two columns 5/7, vertically centered, max-w-5xl)

```
┌───────────────────────────────┬──────────────────────────────────────┐
│ RESUME INTAKE (micro)         │  ┌ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┐    │
│                               │                                       │
│ Find the work                 │  │  Drop a resume here               │  │
│ that fits.                    │  │  or choose a file                 │  │
│                               │  │                                   │  │
│ Drop a resume. The placement  │  │  PDF, DOCX, or TXT, up to 5 MB.   │  │
│ office ranks every opening    │  └ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┘    │
│ against your experience,      │      corner ticks, 1px line           │
│ skills, and pay expectations. │                                       │
│                               │  Parsed by the local model…           │
└───────────────────────────────┴──────────────────────────────────────┘
```

- Headline changes from "Open your candidate file" to "Find the work that fits." (copy
  change; tests updated deliberately, behavior unchanged).
- Intake plane: `raised`, 1px `line-strong`, four 10px corner ticks, min-height 340
  desktop / 280 below 1024, content anchored left-middle. Drag state: accent border/
  ticks, `sunken` background, label "Release to read".
- Uploading: filename (mono) + elapsed + indeterminate hairline; status note below.
- Corpus-empty and error states use the same note pattern.

### Shortlist

```
┌ 272 ───────────┬ 400 ───────────────────────┬ detail (fluid) ─────┐
│ CANDIDATE FILE │ RANKED SHORTLIST (micro)   │   company (micro)   │
│ Asha Rao       │ Shortlist for Asha         │   Role title        │
│ Exp · Loc · Lv │ 24 roles · 2 filters       │   location   (seal) │
│ Skills (2 col) │                            │ ─────────────────── │
│ Target roles   │ WITH LISTED PAY      14    │ Pay  Level  Field   │
│ Parsed by …    │ 01  Role title      87     │ ─────────────────── │
│ ─────────────  │     Company, City          │ WHY THIS FITS       │
│ REFINE         │     ₹12–18 LPA      Remote │ • …                 │
│ Role [ ] …     │ ─────────────────────────  │ WHAT TO BUILD NEXT  │
└────────────────┴────────────────────────────┴─────────────────────┘
```

- Rail keeps the full candidate dossier (existing content and tests): micro "Candidate
  file", name in display-m, a 12px ledger for Experience / Location / Level, a two-column
  skills list with hairlines, target roles, and the parse-model line. A hairline separates
  it from "Refine". Nothing is removed; only the treatment changes.
- "Refine" at 15px/500; micro field labels; 38px inputs, transparent background,
  1px `line-strong`, accent border + soft ring on focus. Salary suffix "LPA" in mono.
  Remote stays a native checkbox restyled with `accent-color` (keeps tests and semantics).
- List heading: micro eyebrow "Ranked shortlist"; h1 "Shortlist for {first}" display-l;
  then "{total} roles shown" in micro (existing aria-live text kept).
- Group headers: 11.5px mono, ink, count in faint, strong hairline underneath.
- Row: 44px mark column (rank micro faint above score mono ink), title 15px/500,
  place 12 muted, pay mono 11.5, remote chip outlined 10.5 mono. Hairline between rows.
  Selected: raised tint + 2px inset accent bar. Hover: raised. Keyboard focus: ring.
- Row heights 68–76px; no cards inside the list.

### Detail

- Reading column ≤68ch, 32/24 padding. Header: company micro, title display-l (32px),
  location 13 muted, 92px fit seal at right; strong hairline below. At 768–1023 the
  detail pane is ~388px: title 30px, seal 80px, 24px padding. Below 768: title 28px,
  seal 76px, 16px padding.
- Ledger: 4-column grid at ≥1024, 2 columns below 1024 (the pane is ~388px at 768),
  `dt` micro faint, `dd` 13 ink, border-y hairline, 16px vertical padding.
- Section headings: 12px mono, muted, sentence case. "Why this fits" items with a 3px
  accent square marker; "What to build next" as outlined 2px-radius chips; matched
  skills as inline text; role details as a second ledger.
- Apply action: outlined accent button, 36px, fills accent on hover with desk text.
- Retrieval-only note: info status note, no fill.
- Seal: 92px ring gauge, 1px track `line`, accent stroke proportional to score, score
  mono 28, "fit" micro. One 8% accent halo. It is the page's only saturated element.

### States

- Skeleton: 4 rows, 72px, two bars, 1px lines; shimmer 1.4s; static when reduced motion.
- Refresh: existing ranking progress text + 2px indeterminate accent bar; elapsed mono.
- Empty (filters): display-m headline, one line of copy, outlined accent "Clear filters".
- Empty (corpus): same shape, code block on `sunken`.
- Error: 2px danger left rule, danger text, outlined retry button. No red fills.
- Status notes: 1px `line` border, 2px left accent/danger rule, transparent background.

### Responsive

- ≥1280: three panes (rail with dossier + filters, list, detail); sticky rail and list
  behavior preserved.
- 768–1279: candidate strip + list + detail side by side, exactly as today. The detail
  pane stays visible when a role is selected; no back control at this width. At 768–1023
  the detail uses the 2-column ledger and the smaller title/seal.
- <768: stacked. Selecting a role hides the list and shows detail with the existing
  "Back to shortlist" control; inputs and primary actions 44px; back, strip Refine, and
  theme buttons 44px; title 28px, seal 76px; header text labels hidden but demo badge
  text visible.
- URL state, back/forward, list keyboard nav, and focus behavior are unchanged. Tablet
  and mobile pane logic is not modified.

## Accessibility

- Verify every text token pair at ≥4.5:1 (≥3:1 for large display) with a small contrast
  script before reporting; fix values, not the standard.
- `:focus-visible` 2px accent, 2px offset on every interactive element.
- Preserve `role="img"` + label on the seal, `aria-live` regions, `aria-pressed` on theme
  buttons, `aria-current` on the selected row, and semantic headings.
- Reduced motion: no entrance, seal draw, shimmer, or progress sweep.
- Mobile hit areas ≥44px (theme buttons, strip Refine, back, choose-a-file, inputs,
  apply). Score and status always have text, never color alone.

## Verification

- `npm test` (all), `npm run build`, `npm run test:visual`. The Playwright spec writes
  screenshots to `frontend/screens/` (gitignored) and gates axe serious/critical plus
  horizontal overflow; screenshots are reviewed side by side. Axe must stay clean.
- Manual screenshots, both themes, at 1440 / 1024 / 768 / 390: upload idle, dragging,
  uploading, error; list loading, refreshing, selected, empty, error; detail with and
  without skills; long titles and long company names.
- Keyboard-only pass and reduced-motion pass.
- `git diff` self-review: no debug output, no unrelated edits, no secret files.

## What is left to the builder

- Final microcopy, icon mark, row density within 68–76px, motion timings, and the exact
  corner-tick treatment — tune against screenshots.
- Whether the noise texture stays (default: yes, 3%).
- Any value that fails contrast: adjust the value, keep the role.

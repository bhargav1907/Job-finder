# Quiet Signal UI Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the M5 visual system with Quiet Signal — editorial type, hairline panes, one signal blue, and a ring-gauge fit seal — without changing the information architecture, API calls, URL state, or keyboard behavior.

**Architecture:** In-place visual rewrite: new `@theme` tokens plus component CSS in `frontend/src/index.css`, and Tailwind class/structure changes in the existing components. No new components except a `SignalMark` icon and an SVG fit seal; no new dependencies; `frontend/src/api.ts` is untouched.

**Tech Stack:** React 19, TypeScript strict, Vite 8, Tailwind v4 (`@theme`), React Query, Vitest, Playwright + axe.

**Spec:** `docs/superpowers/specs/2026-11-30-ui-redesign-design.md` (approved 2026-11-30). Read it with this plan; it holds the palette, scale, spacing, motion, and screen values.

## Baseline (2026-11-30)

- `npm --prefix frontend test` → 14 files, 41 tests passed.
- `npm --prefix frontend run build` → production build succeeded.
- No product code has changed on this branch yet; commits so far are the design doc only.
- Visual spec runs against `vite preview` on :4173 with all API routes mocked; it does **not** need the backend. `test:visual` does not build, so always run `npm run build` first.
- Execution: Bhargav said “go ahead” and prefers no line-by-line review, so execute natively and dispatch one fresh reviewer at the end. Do not merge; push only the feature branch.

## Global Constraints

- Dark is the default; light is opt-in. Preserve `fla.theme`, URL `resume`/`job`, `aria-live`, `aria-pressed`, `aria-current`, the demo badge, and keyboard list navigation.
- No new dependencies, no IA/routing/API/schema changes, no changes to `frontend/src/api.ts`.
- Copy: upload headline **“Find the work that fits.”**; body copy stays as specified below; sentence case; no middle-dot meta strings; demo/seed language unchanged.
- Contrast: every text pair ≥4.5:1 on `desk`, `raised`, and `sunken` in both themes; focus-visible 2px accent with 2px offset; mobile touch targets ≥44px.
- Rows 68–76px; header 56px; panes 272/400/fluid at ≥1280; strip + list + detail at 768–1279; list↔detail below 768.
- Motion tokens 140/180/220/360ms with `cubic-bezier(0.22, 0.61, 0.36, 1)`; the existing `prefers-reduced-motion` guard covers every new animation.
- Never weaken, skip, or rewrite a test to get green. The one deliberate contract change is the upload headline assertion.
- Commit locally at each verified task; Conventional Commits. Push the branch only after the full verification and review.

## Review Focus

1. **Long role/company/location values** at 768 and 390 must wrap inside the pane, never widen the document. Test: new long-content visual test at 768 and 390 (Task 7).
2. **Pay and location in the narrow detail ledger** at 768 must stay inside the ~388px pane in two columns. Test: 768 visual test asserts the first `.case-facts` computes to two columns and the page has no horizontal overflow (Task 7).
3. **Retrieval-only results with empty reasons and gaps** must keep their explanatory notes and show no empty section. Test: existing `JobDetail` “Explains missing ranking” test, run in Task 6.
4. **Light theme at tablet and mobile** must keep Axe serious/critical clean and text contrast. Test: 768 and 390 light-theme toggles with Axe in Task 7.
5. **Mobile controls** (theme buttons, strip Refine, back, inputs, apply) must measure ≥44px. Test: bounding-box assertions at 390 in Task 7.

---

### Task 1: Quiet Signal tokens, base CSS, and the mechanical token rename

**Files:**
- Modify: `frontend/src/index.css` (theme block, base styles, all `var(--color-*)` uses)
- Modify: `frontend/src/App.tsx`
- Modify: `frontend/src/components/AppHeader.tsx`
- Modify: `frontend/src/components/UploadView.tsx`
- Modify: `frontend/src/components/CandidateRail.tsx`
- Modify: `frontend/src/components/FilterPanel.tsx`
- Modify: `frontend/src/components/JobList.tsx`
- Modify: `frontend/src/components/JobDetail.tsx`
- Modify: `frontend/src/components/StatusNote.tsx`

**Interfaces:**
- Produces: CSS variables `--color-accent`, `--color-accent-strong`, `--color-danger`, `--color-success` (and the unchanged `desk/raised/sunken/line/line-strong/ink/muted/faint`) in `@theme`; a `.font-data` class.
- Produces: Tailwind utilities `text-accent`, `bg-accent`, `border-accent`, `text-accent-strong`, `text-danger`, `text-success`, etc. Later tasks use only these names.
- Removes: every `brass`, `brass-strong`, `rust`, and `ok` token/class reference.

- [ ] **Step 1: Record the old references**

Run: `grep -rn -E "brass|rust|--color-ok|\b(text|bg|border)-ok\b" frontend/src`

Expected: references in `index.css` plus the seven TSX files above (about 15 TSX usages and all old CSS values).

- [ ] **Step 2: Replace the palette in `frontend/src/index.css`**

Use the exact values from the spec’s Color table for dark and `[data-theme='light']`. Rename the old variables to `--color-accent`, `--color-accent-strong`, `--color-danger`, `--color-success`. Keep `desk/raised/sunken/line/line-strong/ink/muted/faint`. Set body to `font-size: 0.9375rem; line-height: 1.5;` and add:

```css
.font-data {
  font-variation-settings: 'MONO' 1, 'CASL' 0, 'CRSV' 0;
}
```

Update the noise overlay to 3% dark / 2.5% light and the focus ring to the accent. Do not restyle component layouts in this task.

Also restyle `StatusNote.tsx` to the shared note pattern: transparent background, 1px `line` border, 2px left tone rule, display title at 18px, body at 13px muted. Tone map: `border-l-accent text-accent-strong`, `border-l-danger text-danger`, `border-l-success text-success`. Keep `role="alert"` for errors and `role="status"` otherwise.

- [ ] **Step 3: Rename the utility classes in the TSX files**

Mechanically replace `brass` → `accent`, `brass-strong` → `accent-strong`, `rust` → `danger`, `ok` → `success` in class strings, and change the `FilterPanel` checkbox `accentColor` to `var(--color-accent)`. Do not touch behavior or copy.

- [ ] **Step 4: Verify no old names and run the tests**

Run:
```bash
grep -rn -E "brass|rust|--color-ok|\b(text|bg|border)-ok\b" frontend/src || true
npm --prefix frontend test
npm --prefix frontend run build
```
Expected: grep prints nothing; 41 tests pass; build succeeds.

- [ ] **Step 5: Commit**

```bash
git add frontend/src
git commit -m "feat(ui): switch the theme to Quiet Signal tokens"
```

---

### Task 2: Shell, brand mark, demo badge, and header controls

**Files:**
- Modify: `frontend/src/components/icons.tsx`
- Modify: `frontend/src/components/AppHeader.tsx`
- Modify: `frontend/src/App.tsx` (footer only)
- Modify: `frontend/src/index.css` (header/footer only if Tailwind utilities are insufficient)

**Interfaces:**
- Produces: `export function SignalMark({ className }: { className?: string })` — a 22px ring/dot mark, `viewBox="0 0 24 24"`, outer circle `r=9.2` stroked `currentColor`, inner dot `r=3` filled `currentColor`, `aria-hidden="true"`, `focusable="false"`.
- No prop changes to `AppHeader`.

- [ ] **Step 1: Add `SignalMark` and rebuild the brand block**

In `AppHeader.tsx`: 56px sticky header, `desk` background, 1px bottom `line`, padding `16px` below 768 and `24px` above. Brand anchor keeps its existing `aria-label`. Inside: `SignalMark` at 22px in `text-accent`; mono “FLA” 12px `tracking-[0.09em]` `text-muted`; Newsreader “Placement Office” 21px `leading-none`, hidden below 768 (`hidden md:inline`). Gap 11px.

- [ ] **Step 2: Restyle the right side**

Demo badge: 6px hollow ring (`h-1.5 w-1.5 rounded-full border border-faint`) plus the single text **“Demo data”** in 11px muted; visible at every width; `whitespace-nowrap`. Remove the old hidden “ data” span and the filled `rust` square.

Theme switch: keep `role="group"` and `aria-pressed`; give both buttons `aria-label="Night theme"` / `aria-label="Day theme"` so their names survive when the text labels are hidden. Labels hidden below 768; each button is at least 44×44 and centered below 768. Replace-resume button: keep the existing behavior, hidden below 640, and give it a 44px minimum height between 640 and 767.

Footer: 11px `faint`, hairline top, existing sentence.

- [ ] **Step 3: Run the tests and build**

Run: `npm --prefix frontend test && npm --prefix frontend run build`

Expected: 41 pass, build succeeds. Confirm the header brand/demo/theme remain in the DOM with their names.

- [ ] **Step 4: Commit**

```bash
git add frontend/src/components/icons.tsx frontend/src/components/AppHeader.tsx frontend/src/App.tsx frontend/src/index.css
git commit -m "feat(ui): rebuild the shell around the quiet signal mark"
```

---

### Task 3: Resume intake screen

**Files:**
- Modify: `frontend/src/components/UploadView.tsx`
- Modify: `frontend/src/index.css`
- Modify: `frontend/e2e/visual.spec.ts` (upload heading only)

**Interfaces:**
- No prop changes to `UploadView`. Preserve `MAX_BYTES`, accepted types, drag state, file input, error/status logic, and corpus-empty logic.

- [ ] **Step 1: Change the failing contract test**

In `frontend/e2e/visual.spec.ts`, change the upload heading assertion to `'Find the work that fits.'`.

Run: `npm --prefix frontend run build && npm --prefix frontend run test:visual`

Expected: FAIL only on the upload heading; the other visual tests pass.

- [ ] **Step 2: Rebuild the screen**

Two columns at ≥1024 (5/7), max width 1120px, vertically centered; one column below 1024. Left: micro eyebrow **“Resume intake”**, h1 **“Find the work that fits.”** at display-xl, and the body copy exactly:

> Drop a resume. The placement office ranks every opening against your experience, skills, and pay expectations.

Right: an intake plane on `raised`, 1px `line-strong`, four 10px corner ticks, minimum height 340px (280px below 1024), content left-middle. Upload icon in accent; **“Drop a resume here”** (display-m); **“or choose a file”** with the file label; formats **“PDF, DOCX, or TXT, up to 5 MB.”**; privacy sentence below. Drag state: accent border/ticks, `sunken` background, label **“Release to read”**. Uploading state: filename in mono, elapsed, indeterminate hairline. Put `StatusNote` and the corpus-empty note below the plane.

Keep the file input label text matching `/choose a file/i` and keep the accepted-formats text matching `/pdf, docx, or txt/i`. Mobile: choose-a-file control and the plane’s interactive area at least 44px. The corpus-empty note keeps its `python -m app.cli ingest` code block on `sunken` with a 1px `line` border.

- [ ] **Step 3: Run the targeted test, build, and visual test**

Run:
```bash
npm --prefix frontend test -- src/components/UploadView.test.tsx
npm --prefix frontend run build
npm --prefix frontend run test:visual
```
Expected: upload unit tests pass; all visual tests pass; review `frontend/screens/upload-dark.png`.

- [ ] **Step 4: Commit**

```bash
git add frontend/src/components/UploadView.tsx frontend/src/index.css frontend/e2e/visual.spec.ts
git commit -m "feat(ui): rebuild the resume intake screen"
```

---

### Task 4: Candidate dossier, strip, and filters

**Files:**
- Modify: `frontend/src/components/CandidateRail.tsx`
- Modify: `frontend/src/components/CandidateStrip.tsx`
- Modify: `frontend/src/components/FilterPanel.tsx`
- Modify: `frontend/src/index.css`

**Interfaces:**
- `FilterPanel` gains `variant?: 'rail' | 'strip'` (default `'rail'`). `variant="strip"` omits the “Refine” heading and lays its fields out in the strip grid; all existing props and labels stay.
- `CandidateStrip` passes `variant="strip"`.
- `CandidateRail` keeps the full dossier and default rail variant.

- [ ] **Step 1: Run the existing candidate tests**

Run: `npm --prefix frontend test -- src/components/CandidateRail.test.tsx src/components/FilterPanel.test.tsx`

Expected: pass. These pin “Asha Rao”, “2.4 years”, “Bengaluru”, “python”, `/qwen3:4b/`, the Role label, Remote only, and Clear filters.

- [ ] **Step 2: Restyle the rail**

Micro eyebrow **“Candidate file”**; name at display-m (24px); Experience/Location/Level as a 12px ledger with mono labels and ink values; skills in two columns separated by hairlines; target roles; `Parsed by {parse_model}` in micro faint. A hairline separates the dossier from filters. “Refine” at 15px/500 with a Clear filters text action when filters are active.

- [ ] **Step 3: Restructure the strip and filters**

Strip: one summary row with name (15px/500), a comma-separated meta line (years, location; no middle dots), and **“Refine”** on the right with a chevron; filters below when open. Keep it a native `<details>` and keep the `candidate-refine-summary` class. Summary row at least 44px tall.

Filters: micro labels; 38px boxed inputs with `line-strong`, transparent background, 2px radius; accent border + soft ring on focus; salary suffix “LPA” in mono; native checkbox with `accent-color`; “Clear filters” text action. In strip mode, fields use a 4-column grid at 768–1279 and 2 columns below 768, with no duplicate heading.

- [ ] **Step 4: Run tests and build**

Run: `npm --prefix frontend test && npm --prefix frontend run build`

Expected: all 41 pass; build succeeds.

- [ ] **Step 5: Commit**

```bash
git add frontend/src/components/CandidateRail.tsx frontend/src/components/CandidateStrip.tsx frontend/src/components/FilterPanel.tsx frontend/src/index.css
git commit -m "feat(ui): restyle the candidate dossier and filters"
```

---

### Task 5: Ranked shortlist

**Files:**
- Modify: `frontend/src/App.tsx` (list eyebrow/heading and pane padding)
- Modify: `frontend/src/components/JobList.tsx`
- Modify: `frontend/src/components/JobRow.tsx`
- Modify: `frontend/src/index.css`

**Interfaces:**
- No prop or behavior changes. Preserve `aria-live`, `aria-current`, `tabIndex`, Arrow/Home/End handling, group headings, count text, and every state string.

- [ ] **Step 1: Run the existing list tests**

Run: `npm --prefix frontend test -- src/components/JobList.test.tsx src/App.test.tsx`

Expected: pass. These pin `button[name=/job one/i]`, “No roles match these filters”, Clear filters, “Ranking fit”, “Re-ranking fit”, “13s”, “still working”, “With listed pay”, and “Pay not stated”.

- [ ] **Step 2: Restyle the list header and states**

App: micro eyebrow **“Ranked shortlist”**, then h1 “Shortlist for {first}” at 32px display-l; `{total} roles shown` stays in the JobList as 11.5px mono faint. Pane padding 24×20.

JobList: group headers 11.5px mono ink with the count in faint and a `line-strong` rule; progress text 12px muted, elapsed in mono, 2px indeterminate accent bar at 1.2s; skeleton rows 72px with two bars, 1px lines, 1.4s shimmer (static under reduced motion); empty states display-m with one line and an outlined accent “Clear filters”; error with a 2px danger left rule, danger text, and an outlined retry button.

- [ ] **Step 3: Restyle rows**

44px mark column (rank micro faint above score mono ink); title 15px/500; place 12px muted; pay 11.5px mono; remote chip outlined 10.5px mono; hairline between rows; 10×10 padding landing at 68–76px. Hover: `raised`; selected: 7% accent tint plus a 2px inset accent bar; press deepens the background; focus ring comes from the global rule. First data arrival only: rows rise 6px and fade with a 24ms stagger for the first 8 rows; filter refetches must not replay it. Keep the row as a button inside the `<li>`. Give the App resume-load error the same 2px danger-left-rule treatment as the list error.

- [ ] **Step 4: Run tests and build**

Run: `npm --prefix frontend test && npm --prefix frontend run build`

Expected: all 41 pass; build succeeds.

- [ ] **Step 5: Commit**

```bash
git add frontend/src/App.tsx frontend/src/components/JobList.tsx frontend/src/components/JobRow.tsx frontend/src/index.css
git commit -m "feat(ui): restyle the ranked shortlist"
```

---

### Task 6: Case file and ring-gauge fit seal

**Files:**
- Modify: `frontend/src/components/FitSeal.tsx`
- Modify: `frontend/src/components/JobDetail.tsx`
- Modify: `frontend/src/App.tsx` (empty selection only)
- Modify: `frontend/src/index.css`

**Interfaces:**
- `FitSeal` keeps `{ score: number; size?: 'sm' | 'lg' }` and the `role="img"` label `Fit score ${rounded} out of 100`.
- `JobDetail` props unchanged. Keep the Pay/Level/Field/Work/Posted facts, “Why this fits”, retrieval-only and empty notes, gaps chips, matched skills, role details, apply link, and the `md:hidden` back control.

- [ ] **Step 1: Run the existing detail tests**

Run: `npm --prefix frontend test -- src/components/JobDetail.test.tsx`

Expected: pass, including `label=/fit score 87 out of 100/i`, the reason and gap text, “₹16.3–18.6 LPA”, `/ranked by retrieval only/i`, and `/no skill gaps reported/i`.

- [ ] **Step 2: Replace the seal markup**

Render a 92px SVG gauge: track circle `r=43` in `line`; accent arc `r=43` with `stroke-dasharray` = circumference (≈270.18) and an offset proportional to `score`; a centered mono score (28px) and “fit” micro. Use inline custom properties for the circumference/offset and a 360ms draw animation from the empty offset (static under reduced motion). Add the 8% accent halo. Sizes: 92 (lg) / 80 (768–1023) / 76 below 768; the `sm` variant stays 54px with a 17px score. Keep `role="img"` and the exact label.

- [ ] **Step 3: Restyle the detail**

Reading column ≤68ch, 32×24 padding (24 at 768–1023, 16 below 768). On job change the content fades and slides 6px over 200ms, keyed by job id (no replay on filter refetch). Header: company micro faint; title display-l 32px (30 at 768–1023, 28 below 768); location 13px muted; seal at right; strong hairline below. Facts ledger (new `case-facts` class; `case-ledger` stays for role details): 4 columns ≥1024, 2 columns below; `dt` micro faint, `dd` 13px ink, border-y, 16px vertical padding. Show Work as “Remote”/“On-site” (no longer conditional) and keep Posted when present. Section headings 12px mono muted; reasons with a 3px accent square marker; chips outlined 2px; matched skills inline; role details a second ledger; apply as an outlined accent button at least 36px (44px below 768), filling accent on hover with desk text. Retrieval-only note uses the info `StatusNote` with no fill. Empty selection becomes display-m.

- [ ] **Step 4: Run the detail tests, full tests, and build**

Run:
```bash
npm --prefix frontend test -- src/components/JobDetail.test.tsx
npm --prefix frontend test
npm --prefix frontend run build
```
Expected: detail tests pass (including the retrieval-only empty-state test); 41 total pass; build succeeds.

- [ ] **Step 5: Commit**

```bash
git add frontend/src/components/FitSeal.tsx frontend/src/components/JobDetail.tsx frontend/src/App.tsx frontend/src/index.css
git commit -m "feat(ui): rebuild the case file and fit seal"
```

---

### Task 7: Responsive, motion, and accessibility coverage

**Files:**
- Modify: `frontend/e2e/visual.spec.ts`
- Modify: `frontend/src/index.css` (only fixes the new tests expose)

**Interfaces:**
- Reuses `recommendations`, `resume`, `FIRST_JOB_ID`, and `openWorkspace` from the existing visual spec/fixtures. The long-content test overrides the recommendations route after `installRoutes`; Playwright’s newest route handler wins.

- [ ] **Step 1: Add the 768 test**

At 768×900 with `/?resume=7&job=${FIRST_JOB_ID}`: assert both the shortlist and case-file headings are visible, no horizontal overflow, and the first `.case-facts` computes to exactly two columns. Screenshot `screens/tablet-768-dark.png`; toggle Day, assert `data-theme="light"`, Axe serious/critical clean, screenshot `screens/tablet-768-light.png`.

In the existing 1024 tablet test, after the dark screenshot, toggle Day, assert light, Axe clean, and capture `screens/tablet-1024-light.png`.

- [ ] **Step 2: Add upload and mobile light coverage**

Upload at 390×844: heading “Find the work that fits.”, no horizontal overflow, screenshot `screens/upload-mobile-dark.png`. In the mobile test, after the dark list screenshot, toggle Day, assert light, Axe clean, screenshot `screens/mobile-list-light.png`, then continue to the detail screenshots.

- [ ] **Step 3: Add the long-content test**

Build a long item from `recommendations.items[0]`: title `'Senior Applied AI Engineer, Retrieval and Evaluation Platform'`, company `'Karya Labs Research and Deployment'`, location `'Bengaluru and Remote, India'`. Override `**/api/resumes/7/recommendations*` with that item first, open it at 768 and 390, assert its heading is visible and the page has no horizontal overflow; screenshot `screens/long-content-768-dark.png` and `screens/long-content-390-dark.png`.

- [ ] **Step 4: Add the touch-target test**

At 390×844, open Refine and assert the bounding boxes of both theme buttons (`getByRole('button', { name: 'Day theme' })` / `'Night theme'`), the strip summary (`locator('summary.candidate-refine-summary')`), the Role input (`getByLabel('Role')`), the back control after selecting a job (`getByRole('button', { name: /back to shortlist/i })`), and the apply link (`getByRole('link', { name: /open original posting/i })`) are at least 44px in both dimensions.

- [ ] **Step 5: Run, fix, and review**

Run: `npm --prefix frontend run build && npm --prefix frontend run test:visual`

Expected: all visual tests pass; inspect the new screenshots at 768/390, both themes, plus long content. Fix any overflow, wrapping, or target-size failure in `index.css`; rerun until green.

- [ ] **Step 6: Commit**

```bash
git add frontend/e2e/visual.spec.ts frontend/src/index.css
git commit -m "test(ui): cover the redesigned breakpoints and long content"
```

---

### Task 8: Full verification, review, and progress

**Files:**
- Modify: `PROGRESS.md`

- [ ] **Step 1: Run the full verification**

```bash
npm --prefix frontend test
npm --prefix frontend run build
npm --prefix frontend run test:visual
```
Expected: 41 unit tests pass; build succeeds; every visual test passes with Axe serious/critical clean and no horizontal overflow.

- [ ] **Step 2: Re-verify contrast**

Run the existing `/Users/bhargavsinguluri/.claude/jobs/358ecdaf/tmp/contrast.py` with `python3 -I`. Expected: every text token pair ≥4.5:1 on `desk`, `raised`, and `sunken` in both themes; lowest remains light `faint` on `sunken` (4.81:1).

- [ ] **Step 3: Dispatch a fresh reviewer**

Use the `reviewer` subagent on `git diff 65f85bd..HEAD` with this focus: regressions in URL/keyboard/theme behavior, responsive overflow, accessibility (focus, labels, contrast, reduced motion), and test integrity. Fix confirmed findings, rerun the full verification, and commit the fixes separately.

- [ ] **Step 4: Manual state, keyboard, and motion pass**

At 1440 in both themes, inspect upload dragging/uploading/error, list loading/refreshing/selected/empty/error, and detail with and without skills (use the dev server or a Playwright page; capture screenshots outside git). Tab through the header, filters, rows, and detail; confirm the focus ring and Arrow/Home/End still work. Re-run one page with `prefers-reduced-motion: no-preference` and confirm the seal draw and row entrance settle without layout shift, then one with `reduce` and confirm they are static.

- [ ] **Step 5: Self-review and update progress**

Run `git status`, `git diff --check`, and `git diff 65f85bd..HEAD`; confirm no debug output, unrelated edits, or secrets. Update `PROGRESS.md`: record the completed Quiet Signal redesign, the verification counts, and the next milestone (M6 tests/docs), keeping the file concise.

- [ ] **Step 6: Commit and push the feature branch**

```bash
git add PROGRESS.md
git commit -m "docs: record the Quiet Signal redesign"
git push -u origin worktree-ui-redesign
```

Do not push to `main` and do not merge. Report the branch, the verification output, and the screenshot paths.

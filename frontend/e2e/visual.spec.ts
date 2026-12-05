import AxeBuilder from '@axe-core/playwright'
import { expect, test, type Locator, type Page } from '@playwright/test'
import {
  FIRST_JOB_ID,
  installRoutes,
  recommendations,
} from './fixtures'

const FIRST_TITLE = 'AI Engineer, Retrieval'

async function openWorkspace(
  page: Page,
  width: number,
  height: number,
  path: string,
) {
  await page.setViewportSize({ width, height })
  await page.goto(path)
  await expect(page.getByText('Asha Rao', { exact: true })).toBeVisible()
  await page.evaluate(() => document.fonts.ready.then(() => undefined))
}

async function seriousViolations(page: Page) {
  const results = await new AxeBuilder({ page }).analyze()
  return results.violations
    .filter(
      (violation) =>
        violation.impact === 'serious' || violation.impact === 'critical',
    )
    .map(
      (violation) =>
        `${violation.id} [${violation.nodes
          .map((node) => node.target.join(' '))
          .join(' | ')}]: ${violation.help}`,
    )
}

async function hasHorizontalOverflow(page: Page) {
  return page.evaluate(
    () =>
      document.documentElement.scrollWidth >
      document.documentElement.clientWidth,
  )
}

// Let the theme flip and any entry animation paint before capturing.
async function shoot(page: Page, path: string) {
  await page.evaluate(
    () =>
      new Promise<void>((resolve) => {
        requestAnimationFrame(() =>
          requestAnimationFrame(() => resolve()),
        )
      }),
  )
  await page.screenshot({ path })
}

async function expectTouchTarget(locator: Locator) {
  const box = await locator.boundingBox()
  expect(box).not.toBeNull()
  expect(box?.width).toBeGreaterThanOrEqual(44)
  expect(box?.height).toBeGreaterThanOrEqual(44)
}

test.beforeEach(async ({ page }) => {
  await installRoutes(page)
  await page.emulateMedia({ reducedMotion: 'reduce' })
})

test('desktop dark and light states', async ({ page }) => {
  await openWorkspace(page, 1440, 1000, `/?resume=7&job=${FIRST_JOB_ID}`)
  await expect(
    page.getByRole('heading', { name: FIRST_TITLE }),
  ).toBeVisible()

  await shoot(page, 'screens/desktop-dark.png')
  expect(await seriousViolations(page)).toEqual([])

  await page.getByRole('button', { name: 'Day theme' }).click()
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'light')
  await shoot(page, 'screens/desktop-light.png')
  expect(await seriousViolations(page)).toEqual([])
})

test('tablet layout keeps the shortlist and case file', async ({ page }) => {
  await openWorkspace(page, 1024, 900, `/?resume=7&job=${FIRST_JOB_ID}`)

  await shoot(page, 'screens/tablet-dark.png')
  expect(await hasHorizontalOverflow(page)).toBe(false)

  await page.getByRole('button', { name: 'Day theme' }).click()
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'light')
  expect(await seriousViolations(page)).toEqual([])
  await shoot(page, 'screens/tablet-1024-light.png')
})

test('768 layout keeps both panes and a two-column ledger', async ({
  page,
}) => {
  await openWorkspace(page, 768, 900, `/?resume=7&job=${FIRST_JOB_ID}`)

  await expect(
    page.getByRole('heading', { name: 'Shortlist for Asha' }),
  ).toBeVisible()
  await expect(
    page.getByRole('heading', { name: FIRST_TITLE }),
  ).toBeVisible()
  expect(await hasHorizontalOverflow(page)).toBe(false)

  const columns = await page
    .locator('.case-facts')
    .evaluate((element) =>
      getComputedStyle(element).gridTemplateColumns.trim().split(/\s+/).length,
    )
  expect(columns).toBe(2)

  await shoot(page, 'screens/tablet-768-dark.png')

  await page.getByRole('button', { name: 'Day theme' }).click()
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'light')
  expect(await seriousViolations(page)).toEqual([])
  await shoot(page, 'screens/tablet-768-light.png')
})

test('mobile list and detail fit the screen', async ({ page }) => {
  await openWorkspace(page, 390, 844, '/?resume=7')

  expect(await hasHorizontalOverflow(page)).toBe(false)
  await shoot(page, 'screens/mobile-list-dark.png')

  await page.getByRole('button', { name: 'Day theme' }).click()
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'light')
  expect(await seriousViolations(page)).toEqual([])
  await shoot(page, 'screens/mobile-list-light.png')

  await page.getByRole('button', { name: 'Night theme' }).click()
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark')

  await page.getByRole('button', { name: new RegExp(FIRST_TITLE) }).click()
  await expect(
    page.getByRole('heading', { name: FIRST_TITLE }),
  ).toBeVisible()

  expect(await hasHorizontalOverflow(page)).toBe(false)
  await shoot(page, 'screens/mobile-detail-dark.png')
})

test('upload state', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 1000 })
  await page.goto('/')
  await expect(
    page.getByRole('heading', { name: 'Find the work that fits.' }),
  ).toBeVisible()
  await page.evaluate(() => document.fonts.ready.then(() => undefined))

  await shoot(page, 'screens/upload-dark.png')
})

test('upload fits a mobile viewport', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/')
  await expect(
    page.getByRole('heading', { name: 'Find the work that fits.' }),
  ).toBeVisible()
  await page.evaluate(() => document.fonts.ready.then(() => undefined))

  expect(await hasHorizontalOverflow(page)).toBe(false)
  await shoot(page, 'screens/upload-mobile-dark.png')
})

test('long titles and company names do not overflow', async ({ page }) => {
  const first = recommendations.items[0]
  const longItem = {
    ...first,
    job: {
      ...first.job,
      title: 'Senior Applied AI Engineer, Retrieval and Evaluation Platform',
      company: 'Karya Labs Research and Deployment',
      location: 'Bengaluru and Remote, India',
    },
  }

  await page.route('**/api/resumes/7/recommendations*', (route) =>
    route.fulfill({
      json: {
        ...recommendations,
        items: [longItem, ...recommendations.items.slice(1)],
      },
    }),
  )

  await openWorkspace(page, 768, 900, `/?resume=7&job=${FIRST_JOB_ID}`)
  await expect(
    page.getByRole('heading', { name: longItem.job.title }),
  ).toBeVisible()
  expect(await hasHorizontalOverflow(page)).toBe(false)
  await shoot(page, 'screens/long-content-768-dark.png')

  await openWorkspace(page, 390, 844, `/?resume=7&job=${FIRST_JOB_ID}`)
  await expect(
    page.getByRole('heading', { name: longItem.job.title }),
  ).toBeVisible()
  expect(await hasHorizontalOverflow(page)).toBe(false)
  await shoot(page, 'screens/long-content-390-dark.png')
})

test('unbroken tokens in titles do not overflow', async ({ page }) => {
  const first = recommendations.items[0]
  const tokenItem = {
    ...first,
    job: {
      ...first.job,
      title: 'SeniorAppliedAIEngineerRetrievalAndEvaluationPlatform',
      company: 'KaryaLabsResearchandDeploymentPrivateLimited',
    },
  }

  await page.route('**/api/resumes/7/recommendations*', (route) =>
    route.fulfill({
      json: {
        ...recommendations,
        items: [tokenItem, ...recommendations.items.slice(1)],
      },
    }),
  )

  for (const width of [768, 390]) {
    await openWorkspace(
      page,
      width,
      900,
      `/?resume=7&job=${FIRST_JOB_ID}`,
    )
    await expect(
      page.getByRole('heading', { name: tokenItem.job.title }),
    ).toBeVisible()
    expect(await hasHorizontalOverflow(page)).toBe(false)
  }
})

test('mobile controls meet the 44px touch target', async ({ page }) => {
  await openWorkspace(page, 390, 844, '/?resume=7')

  await expectTouchTarget(page.getByRole('button', { name: 'Day theme' }))
  await expectTouchTarget(page.getByRole('button', { name: 'Night theme' }))

  const summary = page.locator('summary.candidate-refine-summary')
  await summary.click()
  await expectTouchTarget(summary)
  await expectTouchTarget(page.getByLabel('Role'))

  await page.getByRole('button', { name: new RegExp(FIRST_TITLE) }).click()
  await expect(
    page.getByRole('heading', { name: FIRST_TITLE }),
  ).toBeVisible()

  await expectTouchTarget(
    page.getByRole('button', { name: /back to shortlist/i }),
  )
  await expectTouchTarget(
    page.getByRole('link', { name: /open original posting/i }),
  )
})

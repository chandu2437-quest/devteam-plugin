// Squadwright UX journey template (Playwright Test).
// Copy to the project's e2e folder, one file per journey. It drives the journey
// the way a real user would and records clicks, keystrokes and time to value.
import { test, expect, Page } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
import * as fs from 'fs';

type Counter = { clicks: number; keystrokes: number; maxFieldsInStep: number };

function tracked(page: Page, c: Counter) {
  return {
    click: async (testId: string) => {
      c.clicks++;
      await page.getByTestId(testId).click();
    },
    type: async (testId: string, text: string) => {
      c.keystrokes += text.length;
      await page.getByTestId(testId).pressSequentially(text);
    },
    // Call on each step (screen/modal) of a form to record its visible field count.
    countFields: async () => {
      const n = await page.locator('input:visible, select:visible, textarea:visible').count();
      c.maxFieldsInStep = Math.max(c.maxFieldsInStep, n);
    },
  };
}

test('JOURNEY NAME', async ({ page }) => {
  const c: Counter = { clicks: 0, keystrokes: 0, maxFieldsInStep: 0 };
  const u = tracked(page, c);
  const start = Date.now();

  await page.goto('/');
  // --- the journey: replace with real steps ---
  // await u.click('cta-start');
  // await u.countFields();
  // await u.type('input-name', 'Acme Ltd');
  // await u.click('submit');
  // await expect(page.getByTestId('first-value')).toBeVisible(); // the moment the user gets value
  // ---------------------------------------------
  const timeToValue = (Date.now() - start) / 1000;

  const a11y = await new AxeBuilder({ page }).analyze();
  const critical = a11y.violations.filter(v => v.impact === 'critical').length;

  fs.mkdirSync('.squadwright/tmp', { recursive: true });
  fs.writeFileSync(`.squadwright/tmp/journey-${test.info().title}.json`, JSON.stringify({
    name: test.info().title,
    core: true,
    clicks: c.clicks,
    keystrokes: c.keystrokes,
    max_fields_in_step: c.maxFieldsInStep,
    // Machine time is far faster than a human: the tester adds human reading/typing
    // estimates before writing ux-metrics.json (see ux-test-engineer instructions).
    machine_time_s: timeToValue,
    a11y_critical: critical,
    dead_ends: 0,
  }, null, 2));
});

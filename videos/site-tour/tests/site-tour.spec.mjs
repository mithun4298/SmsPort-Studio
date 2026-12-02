import { test } from '@playwright/test';

// Pauses match the Hindi narration cues in narration.srt.
test('site-tour', async ({ page }) => {
  await page.goto('/');
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(12_000);                 // cue 1: home

  // The header Pricing link doesn't navigate on smsport.in (reported); hover it, then open the page.
  await page.getByRole('link', { name: 'Pricing', exact: true }).first().hover();
  await page.waitForTimeout(600);
  await page.goto('/pricing', { waitUntil: 'networkidle' });
  await page.mouse.wheel(0, 400);
  await page.waitForTimeout(8_000);                  // cue 2: pricing

  await page.getByRole('link', { name: 'Login', exact: true }).first().click();
  await page.waitForURL('**/login**', { waitUntil: 'commit', timeout: 15_000 });
  await page.getByLabel('Email').click();
  await page.getByLabel('Email').pressSequentially('demo@example.com', { delay: 80 });
  await page.waitForTimeout(8_000);                  // cue 3: login (no submit)
});

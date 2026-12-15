import { defineConfig } from '@playwright/test';
import { recastVideo } from 'playwright-recast/config';

// 1920x1080 layout recorded at 2x device pixels, so in-page camera zooms stay sharp.
const rv = recastVideo({ viewport: { width: 1920, height: 1080 }, scale: 2 });
export default defineConfig({
  testDir: 'tests',
  timeout: 15 * 60_000,
  outputDir: 'test-results',
  use: {
    ...rv,
    trace: 'on',
    bypassCSP: true, // lets the studio overlay load its font/logo from https://studio.local on smsport.in
    browserName: 'chromium',
    actionTimeout: 20_000,
    navigationTimeout: 45_000,
  },
});

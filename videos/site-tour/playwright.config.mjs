import { defineConfig } from '@playwright/test';
export default defineConfig({
  testDir: 'tests',
  timeout: 120_000,
  outputDir: 'test-results',
  use: {
    baseURL: 'https://smsport.in',
    viewport: { width: 1920, height: 1080 },
    video: { mode: 'on', size: { width: 1920, height: 1080 } },
    trace: 'on',
    browserName: 'chromium',
  },
});

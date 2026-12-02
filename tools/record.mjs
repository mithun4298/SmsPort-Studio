// SMSPort Studio: record a video flow with Playwright (video + trace).
//
//   npm run record -- <video-name>
//
// Runs videos/<name>/tests/*.spec.mjs with videos/<name>/playwright.config.mjs.
import { spawnSync } from 'node:child_process';
import { rmSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const STUDIO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const name = process.argv[2];
if (!name) {
  console.error('Usage: npm run record -- <video-name>');
  process.exit(1);
}
const dir = path.join(STUDIO, 'videos', name);
rmSync(path.join(dir, 'test-results'), { recursive: true, force: true });
const r = spawnSync('npx', ['playwright', 'test', '-c', 'playwright.config.mjs'], {
  cwd: dir,
  stdio: 'inherit',
  shell: process.platform === 'win32',
});
process.exit(r.status ?? 1);

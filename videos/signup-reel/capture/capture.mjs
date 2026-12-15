// Capture real smsport.in footage for the signup reel (runs on the PC, which can reach smsport.in).
//
//   node videos/signup-reel/capture/capture.mjs
//
// Records the real homepage -> Sign Up -> signup form being filled with DUMMY details,
// using a high-quality CDP screencast (crisper than Playwright's built-in video).
// It NEVER clicks "Create workspace" and never presses Enter, so no account is created.
//
// Outputs (videos/signup-reel/assets/):
//   signup.mp4        30fps CFR footage of the whole flow
//   signup.json       viewport, field boxes and event times (seconds from clip start)
//   signup-*.png      stills (empty form, filled form)
//   docs/*.webp       public SMSPort docs screenshots (demo data only)
import { chromium } from 'playwright';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.resolve(HERE, '..', 'assets');
const FRAMES = path.join(HERE, 'frames');
fs.rmSync(FRAMES, { recursive: true, force: true });
fs.mkdirSync(FRAMES, { recursive: true });
fs.mkdirSync(path.join(OUT, 'docs'), { recursive: true });

const DUMMY = {
  name: 'Rahul Sharma',
  business: 'Glow Skin Studio',
  email: 'rahul@glowskin.studio',
  password: 'GlowDemo@2026',
  phone: '+91 98765 43210',
  category: 'Service business',
};

const VW = 430, VH = 932, DPR = 2.5;
// Old headless sends screencast frames at 1x; headed is capped by the screen's own scaling.
// New headless (channel 'chromium') + forced device scale factor gives full device-pixel frames.
const launchArgs = [`--force-device-scale-factor=${DPR}`];
let browser;
try {
  browser = await chromium.launch({ channel: 'chromium', headless: true, args: launchArgs });
} catch (e) {
  console.warn('new headless unavailable, using headed:', e.message.split('\n')[0]);
  browser = await chromium.launch({ headless: false, args: launchArgs });
}
const context = await browser.newContext({ viewport: { width: VW, height: VH }, deviceScaleFactor: DPR });
const page = await context.newPage();
const cdp = await context.newCDPSession(page);

const frames = [];
cdp.on('Page.screencastFrame', async ({ data, metadata, sessionId }) => {
  const ts = metadata.timestamp ?? Date.now() / 1000; // seconds since epoch
  const file = path.join(FRAMES, `f${String(frames.length).padStart(5, '0')}.jpg`);
  fs.writeFileSync(file, Buffer.from(data, 'base64'));
  frames.push({ file, t: ts });
  try { await cdp.send('Page.screencastFrameAck', { sessionId }); } catch {}
});

const events = [];
const mark = (name, extra = {}) => { events.push({ name, t: Date.now() / 1000, ...extra }); console.log('event', name); };
const box = async (loc) => { const b = await loc.boundingBox(); return b && { x: b.x, y: b.y, w: b.width, h: b.height }; };

// Public docs screenshots (demo data only) for verify-email, onboarding and feature cuts.
const DOCS = ['sign-up-form', 'sign-up-verify', 'connect-whatsapp-start', 'connect-whatsapp-popup', 'connect-whatsapp-connected',
  'first-bot-connect', 'first-bot-test', 'send-campaign-basics', 'send-campaign-results', 'live-chat-inbox', 'live-chat-thread'];
for (const d of DOCS) {
  const r = await page.request.get(`https://smsport.in/docs-screenshots/${d}.webp`);
  if (r.ok()) fs.writeFileSync(path.join(OUT, 'docs', `${d}.webp`), await r.body());
  else console.warn('docs screenshot missing', d, r.status());
}

await page.goto('https://smsport.in/', { waitUntil: 'networkidle' });
await page.waitForTimeout(1500);
await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: Math.round(VW * DPR), maxHeight: Math.round(VH * DPR), everyNthFrame: 1 });
await page.waitForTimeout(400);
mark('home');
await page.screenshot({ path: path.join(OUT, 'home.png') });
await page.waitForTimeout(1800);

// Tap a real Sign Up / Get started link if the mobile header shows one, else go straight to /signup.
const cta = page.getByRole('link', { name: /sign ?up|get started|start free|create account/i }).first();
let clicked = false;
try {
  if (await cta.isVisible({ timeout: 1500 })) {
    mark('tap_signup', { box: await box(cta) });
    await cta.click();
    clicked = true;
  }
} catch {}
if (!clicked) { mark('tap_signup', { box: null }); }
if (!page.url().includes('/signup')) await page.goto('https://smsport.in/signup', { waitUntil: 'networkidle' });
await page.waitForLoadState('networkidle');
await page.waitForTimeout(900);
mark('form');
await page.screenshot({ path: path.join(OUT, 'signup-empty.png') });

const fields = [
  ['name', page.getByPlaceholder('e.g. Aarav Sharma'), DUMMY.name],
  ['business', page.getByPlaceholder('e.g. Sehat Clinic'), DUMMY.business],
  ['email', page.getByPlaceholder('aarav@company.in'), DUMMY.email],
  ['password', page.getByPlaceholder('Minimum 8 characters'), DUMMY.password],
  ['phone', page.getByPlaceholder(/98765/), DUMMY.phone],
];
const boxes = {};
for (const [key, loc, val] of fields) {
  await loc.scrollIntoViewIfNeeded();
  boxes[key] = await box(loc);
  mark(`focus_${key}`, { box: boxes[key] });
  await loc.click();
  await loc.pressSequentially(val, { delay: 55 });
  mark(`done_${key}`);
  await page.waitForTimeout(250);
}

// Business category: native <select> or custom dropdown — handle both.
const combo = page.getByRole('combobox').first();
boxes.category = await box(combo);
mark('focus_category', { box: boxes.category });
const tag = await combo.evaluate((el) => el.tagName.toLowerCase());
if (tag === 'select') {
  await combo.focus();
  await page.waitForTimeout(400);
  await combo.selectOption({ label: DUMMY.category });
} else {
  await combo.click();
  await page.waitForTimeout(700);
  mark('category_open');
  await page.screenshot({ path: path.join(OUT, 'signup-category-open.png') });
  await page.getByText(DUMMY.category, { exact: true }).last().click();
}
mark('done_category');
await page.waitForTimeout(600);

// Hover the submit button only. NEVER click it.
const submit = page.getByRole('button', { name: /create workspace/i });
boxes.submit = await box(submit);
await submit.hover();
mark('hover_submit', { box: boxes.submit });
await page.waitForTimeout(1600);
await page.screenshot({ path: path.join(OUT, 'signup-filled.png') });
mark('end');
await page.waitForTimeout(300);
await cdp.send('Page.stopScreencast');
await browser.close();

// Frames (CDP) and events (wall clock) are both epoch seconds. Re-base everything to the first frame.
const f0 = frames[0].t;
for (const f of frames) f.t -= f0;
for (const e of events) e.t = +(e.t - f0).toFixed(3);
const endT = events.at(-1).t + 0.3;
const lines = [];
frames.forEach((f, i) => {
  const next = i + 1 < frames.length ? frames[i + 1].t : endT;
  lines.push(`file '${f.file.replace(/\\/g, '/')}'`, `duration ${Math.max(0.001, next - f.t).toFixed(4)}`);
});
lines.push(`file '${frames.at(-1).file.replace(/\\/g, '/')}'`);
const list = path.join(FRAMES, 'list.txt');
fs.writeFileSync(list, lines.join('\n'));
const mp4 = path.join(OUT, 'signup.mp4');
const ff = spawnSync('ffmpeg', ['-y', '-f', 'concat', '-safe', '0', '-i', list, '-vf', 'fps=30,scale=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p',
  '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-movflags', '+faststart', mp4], { stdio: 'inherit' });
if (ff.status !== 0) throw new Error('ffmpeg failed');

fs.writeFileSync(path.join(OUT, 'signup.json'), JSON.stringify({ viewport: { w: VW, h: VH, dpr: DPR }, duration: endT, events, boxes, dummy: { ...DUMMY, password: '••••••••' } }, null, 2));
fs.rmSync(FRAMES, { recursive: true, force: true });
const probe = spawnSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', mp4]);
console.log('video size', String(probe.stdout).trim());
console.log(`OK: ${frames.length} frames, ${endT.toFixed(2)}s -> ${mp4}`);

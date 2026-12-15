// Episode 1 (16:9): sign up for SMSPort and create your workspace.
//
//   npm run record -- yt-01-signup
//   node tools/render-video.mjs yt-01-signup --lang en
//
// DUMMY DATA ONLY. This flow NEVER clicks "Create workspace" and never presses Enter in the form:
// the click on that button is shown with an overlay cursor + ripple only, so no account is created.
//
// Each narration cue (narration.<lang>.srt) is one block below. The block's start/end are written to
// ../cues.json, which tools/render-video.mjs uses to time every language's captions and voice.
// Footage length per cue = English voice length (voice/en/durations.json, from
// `node tools/render-video.mjs yt-01-signup --lang en --voice-only`) + a short breath.
import { test } from '@playwright/test';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const VIDEO = path.resolve(HERE, '..');
const STUDIO = path.resolve(VIDEO, '..', '..');
const SCENES = path.join(VIDEO, 'scenes');
const STUDIO_URL = 'https://studio.local';

const DUMMY = {
  name: 'Aarav Sharma',
  business: 'Sehat Clinic',
  email: 'owner@sehatclinic.demo',
  password: 'SehatDemo@2026', // dummy, never a real password
  phone: '+91 98765 43210',
  category: 'Healthcare brand',
};

// Fallback voice lengths (ms) if voice/en/durations.json is missing.
const FALLBACK_VOICE = [14030, 13670, 9400, 12610, 8660, 10200, 5140, 12140, 3420, 18430, 5780, 16200, 6790, 12570];
const durFile = path.join(VIDEO, 'voice', 'en', 'durations.json');
const VOICE = fs.existsSync(durFile) ? JSON.parse(fs.readFileSync(durFile, 'utf8')).map((d) => d.voiceMs) : FALLBACK_VOICE;
const BREATH = 1100; // silence after each line

const MIME = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.png': 'image/png', '.webp': 'image/webp', '.ttf': 'font/ttf' };

test('yt-01-signup', async ({ page, context }) => {
  // Local scene pages, logo and font, served on a fake origin.
  await context.route(`${STUDIO_URL}/**`, async (route) => {
    const p = new URL(route.request().url()).pathname;
    const file = p.startsWith('/fonts/') ? path.join(STUDIO, 'brand', 'fonts', path.basename(p)) : path.join(SCENES, p);
    if (!fs.existsSync(file)) return route.fulfill({ status: 404, body: 'missing' });
    await route.fulfill({ status: 200, body: fs.readFileSync(file), headers: { 'content-type': MIME[path.extname(file)] ?? 'application/octet-stream', 'access-control-allow-origin': '*' } });
  });
  await context.addInitScript({ path: path.join(SCENES, 'studio-overlay.js') });

  const t0 = Date.now();
  const now = () => Date.now() - t0;
  const cues = [];
  const wait = (ms) => page.waitForTimeout(ms);
  const cue = (n) => {
    const prev = cues.at(-1);
    if (prev) prev.endMs = Math.min(now() - 120, prev.startMs + VOICE[prev.cue - 1] + 400);
    cues.push({ cue: n, startMs: now() });
    console.log(`cue ${n} at ${(now() / 1000).toFixed(1)}s`);
  };
  /** Keep the current cue on screen until its English line (+ breath) has been spoken. */
  const fill = async (extra = 0) => {
    const c = cues.at(-1);
    const left = c.startMs + VOICE[c.cue - 1] + BREATH + extra - now();
    if (left > 0) await wait(left);
  };
  const S = (fn, arg) => page.evaluate(fn, arg);
  const rect = async (loc) => { const b = await loc.boundingBox(); return { x: b.x, y: b.y, w: b.width, h: b.height }; };
  const camera = async (loc, s, ms = 900) => { await S(([r, s, ms]) => window.__studio.camera(r, s, ms), [loc ? await rect(loc) : null, s, ms]); await wait(ms + 80); };
  const cursorTo = async (target, ms = 650) => {
    const r = target.x !== undefined ? target : await rect(target);
    const x = r.x + (r.w ?? 0) / 2, y = r.y + (r.h ?? 0) / 2;
    await S(([x, y, ms]) => window.__studio.cursor(x, y, ms), [x, y, ms]);
    await wait(ms + 60);
    return { x, y };
  };
  const ripple = (p) => S(([x, y]) => window.__studio.ripple(x, y), [p.x, p.y]);
  /** Move the overlay cursor onto loc, show a ripple, then do the real click. */
  const realClick = async (loc) => { const p = await cursorTo(loc); await ripple(p); await loc.click(); };
  const callout = (id, html, opts) => S(([id, html, opts]) => window.__studio.callout(id, html, opts), [id, html, opts]);
  const hide = (id) => S((id) => window.__studio.hide(id), id);
  const show = (...ids) => S((ids) => ids.forEach((i) => window.show(i)), ids);
  const typeInto = async (loc, text, delay = 75) => { await realClick(loc); await wait(150); await loc.pressSequentially(text, { delay }); };
  const scene = async (file) => { await page.goto(`${STUDIO_URL}/${file}`, { waitUntil: 'load' }); await page.evaluate(() => document.fonts.ready); };
  const site = async (url) => {
    await page.goto(url, { waitUntil: 'networkidle' });
    await S(() => window.__studio.hideToasts());
  };

  // ---------- 1. Hook / title card ----------
  await scene('title.html');
  await S(() => window.__studio.pill(false));
  cue(1);
  await show('a'); await wait(500); await show('b'); await wait(400); await show('c');
  await wait(1800); await show('d'); await wait(1600); await show('e'); await wait(1600); await show('f');
  await wait(2600); await show('g');
  await fill();

  // ---------- 2. What you need ----------
  await scene('checklist.html');
  cue(2);
  await show('h'); await wait(1600);
  await show('i1'); await wait(500); await show('t1'); await wait(1700);
  await show('i2'); await wait(500); await show('t2'); await wait(1900);
  await show('i3'); await wait(500); await show('t3'); await wait(2000);
  await show('n');
  await fill();

  // ---------- 3. Open the signup page ----------
  await scene('address.html');
  cue(3);
  await wait(500);
  await S(() => window.typeUrl('smsport.in/signup', 85)); await wait(1900);
  await site('https://smsport.in/signup');
  await wait(1800);
  await site('https://smsport.in/login');
  await wait(900);
  const createTab = page.getByRole('tab', { name: 'Create Account', exact: true }).first();
  await camera(createTab, 1.6, 800);
  await realClick(createTab);
  await page.waitForURL('**/signup**', { waitUntil: 'commit' });
  await page.waitForLoadState('networkidle');
  await S(() => window.__studio.hideToasts());
  await camera(null, 1, 700);
  await fill();

  // ---------- form fields ----------
  const F = {
    name: page.getByPlaceholder('e.g. Aarav Sharma'),
    business: page.getByPlaceholder('e.g. Sehat Clinic'),
    email: page.getByPlaceholder('aarav@company.in'),
    password: page.getByPlaceholder('Minimum 8 characters'),
    eye: page.getByRole('button', { name: /show password|hide password/i }),
    phone: page.getByPlaceholder(/98765/),
    category: page.locator('select').first(),
    submit: page.getByRole('button', { name: /create workspace/i }),
    login: page.getByRole('link', { name: /already have an account/i }),
  };
  const nameRow = page.locator('label', { hasText: 'Full name' }).first().locator('xpath=..'); // row with Full name + Business name

  // ---------- 4. Full name + Business name ----------
  cue(4);
  await camera(nameRow, 2.0, 1000);
  await typeInto(F.name, DUMMY.name);
  await callout('owner', '<span class="k">You</span><br>Your own name: you become the <em>owner</em>', { x: 1380, y: 250, w: 480 });
  await wait(4300);
  await hide('owner');
  await typeInto(F.business, DUMMY.business);
  await callout('biz', '<span class="k">Workspace name</span><br>The name your team &amp; customers know<br><span class="muted">At least 3 characters</span>', { x: 1380, y: 250, w: 480 });
  await fill();
  await hide('biz');

  // ---------- 5. Tip: don't sign up twice ----------
  cue(5);
  await camera(null, 1, 900);
  await callout('tip', '<span class="k">💡 Tip</span><br>Team already uses SMSPort?<br><b class="r">Don\'t sign up again.</b><br>Ask the owner to <em>invite you</em>.<br><span class="muted">Invites: Episode 10</span>', { x: 1240, y: 300, w: 560, tone: 'amber' });
  await fill();
  await hide('tip');

  // ---------- 6. Email ----------
  cue(6);
  await camera(F.email, 2.0, 1000);
  await typeInto(F.email, DUMMY.email, 65);
  await callout('mail', '<span class="k">Work email</span><br>One that <em>stays with the business</em><br><span class="muted">You may need to verify it</span>', { x: 1380, y: 240, w: 480 });
  await fill();
  await hide('mail');

  // ---------- 7. Password + eye icon ----------
  cue(7);
  await camera(F.password, 2.0, 800);
  await typeInto(F.password, DUMMY.password, 60);
  await wait(300);
  await realClick(F.eye);
  await wait(1500);
  await realClick(F.eye);
  await fill(-300);

  // ---------- 8. Phone ----------
  cue(8);
  await camera(F.phone, 2.0, 800);
  await typeInto(F.phone, DUMMY.phone, 85);
  await callout('phone', '<span class="k">Contact number only</span><br>This does <b class="r">not</b> connect WhatsApp yet.<br><span class="muted">That happens inside the workspace (Episode 2)</span>', { x: 1380, y: 240, w: 480, tone: 'amber' });
  await fill();
  await hide('phone');

  // ---------- 9. Business category ----------
  cue(9);
  await camera(F.category, 1.6, 700);
  const opts = await F.category.evaluate((s) => [...s.options].map((o) => o.text));
  const pick = opts.indexOf(DUMMY.category);
  await realClick(F.category).catch(() => {}); // focus; the native popup is not painted in headless video
  await page.keyboard.press('Escape');
  let items = await S(([r, o]) => window.__studio.dropdown(r, o), [await rect(F.category), opts]);
  await wait(400);
  await cursorTo(items[pick], 500);
  items = await S(([r, o, a]) => window.__studio.dropdown(r, o, { active: a }), [await rect(F.category), opts, pick]);
  await ripple({ x: items[pick].x + items[pick].w / 2, y: items[pick].y + items[pick].h / 2 });
  await wait(250);
  await F.category.selectOption({ label: DUMMY.category });
  await S(() => window.__studio.dropdownClose());
  await fill(-200);

  // ---------- 10. Create workspace button (NEVER clicked) ----------
  cue(10);
  await camera(page.locator('label', { hasText: 'Business category' }).first(), 1.6, 900);
  await callout('grey', '<span class="k">Grey button?</span><br>A field is still <b class="r">empty or too short</b>', { x: 1380, y: 240, w: 480, tone: 'red' });
  // Make it grey for a moment: remove the last digits of the (dummy) phone number, then retype them.
  await F.phone.click();
  await page.keyboard.press('End');
  for (let i = 0; i < 5; i++) { await page.keyboard.press('Backspace'); await wait(110); }
  await wait(1900);
  await hide('grey');
  await F.phone.pressSequentially('43210', { delay: 110 });
  await callout('valid', '<span class="k">All valid</span><br>The button turns <em>active</em>', { x: 1380, y: 240, w: 480 });
  await wait(1600);
  const sp = await cursorTo(F.submit, 800); // show the click: cursor + ripple, no real click
  await wait(400);
  await ripple(sp);
  await hide('valid');
  await callout('creating', '<span class="k">Click once and wait</span><br>You\'ll see <em>“Creating workspace…”</em>', { x: 1380, y: 240, w: 480 });
  await wait(4200);
  await hide('creating');
  await callout('owner2', '<span class="k">Created together</span><br>Your <em>account</em> + your <em>workspace</em><br><span class="muted">and you are the Owner 👑</span>', { x: 1380, y: 240, w: 480 });
  await fill();
  await hide('owner2');
  await S(() => window.__studio.hideCursor());

  // ---------- 11. Email already exists ----------
  cue(11);
  await camera(null, 1, 800);
  await callout('exists', '<span class="k">If you see this</span><br><b class="r">“An account with this email already exists.”</b><br>You already have an account: <em>just log in</em>.', { x: 1220, y: 330, w: 600, tone: 'red' });
  await cursorTo(F.login, 900);
  await fill();
  await hide('exists');
  await S(() => window.__studio.hideCursor());

  // ---------- 12. Verify your email (docs screenshot, demo data) ----------
  await scene('verify.html');
  cue(12);
  await wait(400);
  await camera(page.locator('#card'), 1.25, 900);
  await callout('inbox', '<span class="k">📩 Check your inbox</span><br>Click the link in the email from <em>SMSPort</em><br><span class="muted">The link works for 24 hours</span>', { x: 1290, y: 260, w: 540 });
  await wait(5600);
  await hide('inbox');
  await camera(page.locator('#resend'), 1.6, 900);
  await callout('spam', '<span class="k">Can\'t find it?</span><br>Check <em>spam</em>, then click<br><em>Resend verification email</em>', { x: 1290, y: 250, w: 520 });
  const rp = await cursorTo(page.locator('#resend'), 700); await ripple(rp);
  await wait(3300);
  await hide('spam');
  await camera(page.locator('#logout'), 1.6, 800);
  await callout('wrong', '<span class="k">Wrong address?</span><br>Click <em>Logout</em> and sign up again', { x: 1290, y: 250, w: 520, tone: 'amber' });
  const lp = await cursorTo(page.locator('#logout'), 600); await ripple(lp);
  await fill();
  await hide('wrong');

  // ---------- 13. Workspace ready ----------
  await scene('dashboard.html');
  cue(13);
  await show('w'); await wait(700); await show('d'); await wait(900); await show('h');
  await show('s1'); await wait(250); await show('s2'); await wait(250); await show('s3'); await wait(250); await show('s4');
  await fill();

  // ---------- 14. What's next ----------
  await scene('end.html');
  await S(() => window.__studio.pill(false));
  cue(14);
  await show('l'); await wait(400); await show('t'); await wait(600); await show('u');
  await wait(2600); await show('h'); await show('e2'); await wait(2200); await show('e3'); await wait(700); await show('e4');
  await wait(2600); await show('s');
  await fill(2500); // let the music breathe at the end

  cues.at(-1).endMs = Math.min(now() - 200, cues.at(-1).startMs + VOICE[13] + 400);
  fs.writeFileSync(path.join(VIDEO, 'cues.json'), JSON.stringify({ _doc: 'Written by tests/yt-01-signup.spec.mjs: cue windows in ms from the start of the recording.', recordedMs: now(), cues }, null, 2) + '\n');
});

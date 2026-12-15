// SMSPort Studio: turn a public SMSPort docs guide into a 16:9 tutorial video, from its screenshots.
//
//   npm run docs-video -- integrations/meta-whatsapp-cloud-api=yt-02-connect-whatsapp
//   npm run docs-video -- <slug>[=<name>] [<slug>[=<name>] ...] [--lang en|hi|hinglish] [--draft] [--refresh-text]
//
// For each guide (https://smsport.in/docs/<slug>) it:
//   1. reads the page: title, intro, "What you need first", numbered steps (title, what it is, how-to bullets,
//      when to use), the screenshot and highlight box of each step, related guides -> videos/<name>/guide.json
//   2. writes the words, rule-based (no AI): videos/<name>/narration.en.srt, one cue per spoken line.
//      Edit it freely; it is only rewritten with --refresh-text. For Hindi/Hinglish, translate it to
//      narration.hi.srt / narration.hinglish.srt (same cues, same order) and run with --lang hi.
//   3. makes the voice (Sarvam, cached in videos/<name>/voice/<lang>/), builds a HyperFrames composition
//      (videos/<name>/demo/), renders it, mixes soft music with ducking
//   4. writes output/<name>.<lang>.mp4, output/<name>.<lang>.chapters.txt, output/<name>.<lang>.srt
//      and 8 check frames in output/<name>-frames/
//
// Screenshots are the public docs screenshots (demo data). Look at the check frames before publishing.
import { execFile, spawn } from 'node:child_process';
import { promisify } from 'node:util';
import { createHash } from 'node:crypto';
import { existsSync } from 'node:fs';
import { mkdir, writeFile, readFile, copyFile, rm } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const run = promisify(execFile);
const STUDIO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SITE = 'https://smsport.in';
const TEMPLATE = path.join(STUDIO, 'templates', 'docs-video');
const W = 1920, H = 1080;

const LANGS = {
  en: { voice: { provider: 'sarvam', language_code: 'en-IN', speaker: 'aryaman_hi_ads', pace: 1.0 }, font: "'Jakarta', 'Segoe UI', sans-serif" },
  hi: { voice: { provider: 'edge' }, font: "'Nirmala UI', sans-serif" },
  hinglish: { voice: { provider: 'sarvam', language_code: 'hi-IN', speaker: 'aryaman_hi_ads', pace: 1.0 }, font: "'Jakarta', 'Segoe UI', sans-serif" },
};
// Said differently than written (captions keep the written form).
const TTS_REPLACE = [[/SMSPort/g, 'S M S Port'], [/smsport\.in/gi, 'S M S Port dot in'], [/_/g, ' '], [/&/g, 'and'], [/\bPIN\b/g, 'pin']];
const MUSIC = 'brand/audio/music/chillhop/soft-gold-sky.mp3';

// ---------- args ----------
const argv = process.argv.slice(2);
const flag = (f) => argv.includes(f);
const opt = (f, d) => { const i = argv.indexOf(f); return i >= 0 ? argv[i + 1] : d; };
const lang = opt('--lang', 'en');
const jobs = argv.filter((a, i) => !a.startsWith('--') && !['--lang'].includes(argv[i - 1]));
if (!jobs.length || !LANGS[lang]) {
  console.error('Usage: npm run docs-video -- <guide-slug>[=<video-name>] [...] [--lang en|hi|hinglish] [--draft] [--refresh-text]');
  process.exit(1);
}

// ---------- helpers ----------
const decode = (s) => s.replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#x27;|&#39;/g, "'").replace(/&nbsp;/g, ' ');
const text = (html) => decode(html.replace(/<!-- -->/g, '').replace(/<[^>]+>/g, '')).replace(/\s+/g, ' ').trim();
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const pct = (style, k) => { const m = style.match(new RegExp(`${k}:([\\d.]+)%`)); return m ? +m[1] / 100 : null; };
const toTs = (ms) => { const p = (n, w = 2) => String(Math.floor(n)).padStart(w, '0'); return `${p(ms / 3600000)}:${p((ms / 60000) % 60)}:${p((ms / 1000) % 60)},${p(ms % 1000, 3)}`; };
const fmtCh = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
const probe = async (f) => parseFloat((await run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', f])).stdout);
const firstSentence = (s) => (s.match(/^.*?[.!?](\s|$)/)?.[0] ?? s).trim();
const sh = (cmd, args, cwd) => new Promise((res, rej) => {
  const q = process.platform === 'win32' ? args.map((a) => (/\s/.test(a) ? `"${a}"` : a)) : args;
  const p = spawn(cmd, q, { cwd, stdio: 'inherit', shell: process.platform === 'win32', env: { ...process.env, DO_NOT_TRACK: '1', HYPERFRAMES_NO_TELEMETRY: '1' } });
  p.on('exit', (c) => (c === 0 ? res() : rej(new Error(`${cmd} ${args.join(' ')} exited ${c}`))));
});

// ---------- 1. read the guide ----------
async function readGuide(slug) {
  const url = `${SITE}/docs/${slug}`;
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${url}: HTTP ${res.status}`);
  const html = await res.text();
  const title = text(html.match(/<h1[^>]*>([\s\S]*?)<\/h1>/)[1]);
  const afterH1 = html.slice(html.indexOf('</h1>'));
  const intro = [...afterH1.matchAll(/<p>([\s\S]*?)<\/p>/g)].map((m) => text(m[1])).find((p) => p && !/^Last updated/.test(p)) ?? '';
  const howto = [...html.matchAll(/<script type="application\/ld\+json"[^>]*>([\s\S]*?)<\/script>/g)]
    .map((m) => { try { return JSON.parse(m[1]); } catch { return null; } }).find((j) => j?.['@type'] === 'HowTo');

  const section = (h2) => { const i = html.search(new RegExp(`<h2[^>]*>${h2}</h2>`)); if (i < 0) return null; const end = html.indexOf('</ul>', i); return html.slice(i, end); };
  const needHtml = section('What you need first');
  const need = needHtml ? [...needHtml.matchAll(/<li>([\s\S]*?)<\/li>/g)].map((m) => firstSentence(text(m[1]))) : [];
  const relHtml = section('Related guides');
  const related = relHtml ? [...relHtml.matchAll(/<a href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/g)].map((m) => ({ href: m[1], title: text(m[2]) })) : [];

  const steps = [];
  for (const m of html.matchAll(/<li id="step-(\d+)"[\s\S]*?(?=<li id="step-\d+"|<\/ol><\/div>)/g)) {
    const li = m[0];
    const img = li.match(/<img[^>]*width="(\d+)" height="(\d+)"[^>]*src="([^"]+)"/);
    const spot = li.match(/data-step-hotspot="\d+"[^>]*style="([^"]+)"/);
    const dd = (label) => { const r = li.match(new RegExp(`${label}</dt><dd[^>]*>([\\s\\S]*?)</dd>`)); return r ? r[1] : ''; };
    const bullets = [...dd('How to do it').matchAll(/<li[^>]*>([\s\S]*?)<\/li>/g)].map((b) => ({
      text: text(b[1]),
      labels: [...b[1].matchAll(/<strong[^>]*>([\s\S]*?)<\/strong>/g)].map((s) => text(s[1])),
    }));
    steps.push({
      n: +m[1],
      title: text(li.match(/<h3[^>]*>([\s\S]*?)<\/h3>/)[1]),
      whatItIs: text(dd('What it is')),
      bullets,
      whenToUse: text(dd('When to use it')),
      example: text(dd('Example')),
      shot: img ? { src: new URL(img[3], SITE).href, width: +img[1], height: +img[2] } : null,
      box: spot ? { x: pct(spot[1], 'left'), y: pct(spot[1], 'top'), w: pct(spot[1], 'width'), h: pct(spot[1], 'height') } : null,
    });
  }
  if (!steps.length) throw new Error(`${url}: no numbered steps found`);
  return { slug, url, title, description: howto?.description ?? intro, intro, need, steps, related };
}

// ---------- 2. words (rule-based) ----------
function writeNarration(g) {
  const cues = [];
  const say = (id, kind, step, t) => cues.push({ id, kind, step, text: t.replace(/\s+/g, ' ').trim() });
  const short = g.title.replace(/^How to /, '');
  say('intro', 'intro', null, `${g.description} In this video, we'll ${short.charAt(0).toLowerCase() + short.slice(1)}, step by step.`);
  if (g.need.length) say('need', 'need', null, `Before you start, keep these ready. ${g.need.slice(0, 4).join(' ')}`);
  for (const s of g.steps) {
    say(`s${s.n}`, 'step', s.n, `Step ${s.n}: ${s.title}. ${s.whatItIs}`);
    s.bullets.forEach((b, i) => say(`s${s.n}b${i + 1}`, 'bullet', s.n, b.text));
    if (s.whenToUse) say(`s${s.n}tip`, 'tip', s.n, `Tip: ${s.whenToUse}`);
  }
  const next = g.related[0]?.title;
  say('outro', 'outro', null, `That's it. ${next ? `Next, watch: ${next}.` : ''} Find all guides at smsport.in, and subscribe so you don't miss the next episode.`);
  return cues;
}
const srt = (cues) => cues.map((c, i) => `${i + 1}\n${toTs(i * 5000)} --> ${toTs(i * 5000 + 4500)}\n${c.text}\n`).join('\n');
const parseSrtTexts = (s) => s.replace(/\r/g, '').trim().split(/\n\s*\n/).map((b) => b.split('\n').slice(2).join(' ').trim());

// ---------- 3. voice ----------
async function voiceLine(dir, settings, line) {
  const t = TTS_REPLACE.reduce((s, [a, b]) => s.replace(a, b), line);
  const hash = createHash('sha1').update(JSON.stringify({ settings, t })).digest('hex').slice(0, 16);
  const mp3 = path.join(dir, `${hash}.mp3`);
  if (!existsSync(mp3)) {
    const txt = path.join(dir, `${hash}.txt`);
    await writeFile(txt, t, 'utf8');
    if (settings.provider === 'sarvam') await run('python', [path.join(STUDIO, 'tools', 'tts_sarvam.py'), txt, mp3, settings.speaker, '--lang', settings.language_code, '--pace', String(settings.pace)]);
    else await run('python', [path.join(STUDIO, 'tools', 'tts_hi.py'), txt, mp3]);
  }
  return { mp3, dur: await probe(mp3) };
}

// ---------- 4. composition ----------
const FRAME = { maxW: 1600, maxH: 770, top: 118 };
function frameFor(shot) {
  const s = Math.min(FRAME.maxW / shot.width, FRAME.maxH / shot.height);
  const w = Math.round(shot.width * s), h = Math.round(shot.height * s);
  return { w, h, x: Math.round((W - w) / 2), y: FRAME.top };
}
function zoomFor(box, f) {
  if (!box) return { s: 1.12, x: -f.w * 0.06, y: -f.h * 0.06 }; // gentle centred Ken Burns
  const bw = box.w * f.w, bh = box.h * f.h, cx = (box.x + box.w / 2) * f.w, cy = (box.y + box.h / 2) * f.h;
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  let s = clamp(Math.min(0.85 * f.w / bw, 0.85 * f.h / bh), 1.5, 2.2); // docs UI text is small: zoom in enough to read it
  let tx = f.w / 2 - s * cx;
  if (s * bw > 0.92 * f.w) {
    // A wide box (a whole card): zoom by its height and start at its left edge, where its labels begin.
    s = clamp(0.8 * f.h / bh, 1.35, 1.8);
    tx = -s * (box.x * f.w) + 0.04 * f.w;
  }
  return { s, x: clamp(tx, f.w - s * f.w, 0), y: clamp(f.h / 2 - s * cy, f.h - s * f.h, 0) };
}
/** Split a caption into <= 2-line chunks with times proportional to their length. */
function chunks(t, start, dur, max = 95) {
  if (t.length <= max) return [{ t, start, dur }];
  const parts = t.split(/(?<=[.!?;:,])\s+/).map((p) => p.trim()).filter(Boolean); // split at punctuation + space only (keeps smsport.in)
  const out = []; let cur = '';
  for (const p of parts) { if (cur && (cur + ' ' + p).length > max) { out.push(cur); cur = p; } else cur = cur ? `${cur} ${p}` : p; }
  if (cur) out.push(cur);
  const total = out.reduce((a, c) => a + c.length, 0); let at = start;
  return out.map((c) => { const d = dur * c.length / total; const r = { t: c, start: at, dur: d }; at += d; return r; });
}

function buildHtml({ g, name, cues, L, total }) {
  const els = [], tl = [];
  const ep = name.match(/^yt-(\d+)/)?.[1];
  const tw = (sel, from, to, at) => tl.push(`tl.fromTo(${JSON.stringify(sel)}, ${JSON.stringify(from)}, ${JSON.stringify(to)}, ${at.toFixed(2)});`);
  const scene = (id, start, end, inner, cls = '') => els.push(`<div id="${id}" class="clip scene ${cls}" data-start="${start.toFixed(2)}" data-duration="${(end - start).toFixed(2)}" data-track-index="1">${inner}</div>`);
  const span = (pred) => { const cs = cues.filter(pred); return [cs[0].start, cs.at(-1).end]; };

  // title card
  { const [a, b] = span((c) => c.kind === 'intro');
    scene('sc-intro', 0, b, `<div class="card-wrap"><img class="logo" src="assets/logo-wide.png"><div class="kicker">${ep ? `EPISODE ${+ep} · ` : ''}STEP-BY-STEP GUIDE</div><h1>${esc(g.title)}</h1><div class="sub">smsport.in/docs</div></div>`, 'card');
    tw('#sc-intro .logo', { opacity: 0, y: -20 }, { opacity: 1, y: 0, duration: 0.6, ease: 'power2.out' }, 0.1);
    tw('#sc-intro .kicker', { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.5 }, 0.4);
    tw('#sc-intro h1', { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.7, ease: 'power3.out' }, 0.6);
    tw('#sc-intro .sub', { opacity: 0 }, { opacity: 1, duration: 0.5 }, 1.2); }
  // what you need
  if (cues.some((c) => c.kind === 'need')) {
    const [a, b] = span((c) => c.kind === 'need');
    const items = g.need.slice(0, 4).map((n, i) => `<div class="need" id="need-${i}"><span class="tick">✓</span>${esc(n.replace(/\.$/, ''))}</div>`).join('');
    scene('sc-need', a - 0.3, b + 0.3, `<div class="need-wrap"><h2>Before you start</h2>${items}</div>`, 'card');
    tw('#sc-need h2', { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.5 }, a - 0.2);
    g.need.slice(0, 4).forEach((_, i) => tw(`#need-${i}`, { opacity: 0, x: -30 }, { opacity: 1, x: 0, duration: 0.45, ease: 'power2.out' }, a + 0.6 + i * ((b - a - 1) / Math.min(4, g.need.length))));
  }
  // steps
  for (const s of g.steps) {
    const [a, b] = span((c) => c.step === s.n);
    const f = frameFor(s.shot);
    const z = zoomFor(s.box, f);
    const id = `st${s.n}`;
    const box = s.box ? `<div class="hl" id="${id}-hl" style="left:${(s.box.x * f.w).toFixed(0)}px;top:${(s.box.y * f.h).toFixed(0)}px;width:${(s.box.w * f.w).toFixed(0)}px;height:${(s.box.h * f.h).toFixed(0)}px"></div>` : '';
    scene(`sc-${id}`, a - 0.35, b + 0.35, `
      <div class="stepchip"><span class="n">${s.n}</span>${esc(s.title)}<span class="of">Step ${s.n} of ${g.steps.length}</span></div>
      <div class="frame" style="left:${f.x}px;top:${f.y}px;width:${f.w}px;height:${f.h}px">
        <div class="zoom" id="${id}-z"><img src="assets/step-${s.n}.webp" style="width:${f.w}px;height:${f.h}px">${box}</div>
      </div>`);
    tw(`#sc-${id} .frame`, { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.5, ease: 'power3.out' }, a - 0.3);
    tw(`#sc-${id} .stepchip`, { opacity: 0, x: -24 }, { opacity: 1, x: 0, duration: 0.45, ease: 'power2.out' }, a - 0.2);
    const bullets = cues.filter((c) => c.step === s.n && c.kind === 'bullet');
    const tip = cues.find((c) => c.step === s.n && c.kind === 'tip');
    const zIn = bullets[0]?.start ?? a + 1.5;
    tw(`#${id}-z`, { x: 0, y: 0, scale: 1 }, { x: z.x, y: z.y, scale: z.s, duration: 1.3, ease: 'power2.inOut' }, zIn - 0.2);
    if (s.box) {
      tw(`#${id}-hl`, { opacity: 0, scale: 1.15 }, { opacity: 1, scale: 1, duration: 0.5, ease: 'back.out(2)' }, zIn + 0.9);
      bullets.slice(1).forEach((c) => tw(`#${id}-hl`, { scale: 1 }, { scale: 1.04, duration: 0.3, yoyo: true, repeat: 1, ease: 'sine.inOut' }, c.start));
    }
    if (tip) tw(`#${id}-z`, { x: z.x, y: z.y, scale: z.s }, { x: 0, y: 0, scale: 1, duration: 1.1, ease: 'power2.inOut' }, tip.start - 0.1);
    if (tip) {
      tw(`#${id}-tip`, { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.45 }, tip.start);
      els.push(`<div id="${id}-tip" class="clip tipcard" data-start="${tip.start.toFixed(2)}" data-duration="${(tip.end - tip.start + 0.35).toFixed(2)}" data-track-index="4"><b>TIP</b>${esc(tip.text.replace(/^Tip:\s*/, ''))}</div>`);
    }
  }
  // end card
  { const [a] = span((c) => c.kind === 'outro');
    const next = g.related.slice(0, 3).map((r, i) => `<div class="ep" id="nx-${i}"><span class="n">▶</span>${esc(r.title)}</div>`).join('');
    scene('sc-outro', a - 0.3, total, `<div class="end-wrap"><div class="left"><img class="logo" src="assets/logo-wide.png"><h2>You're all set.</h2><div class="url">smsport.in</div><div class="subscribe">▶ Subscribe</div></div>${next ? `<div class="right"><div class="hd">WATCH NEXT</div>${next}</div>` : ''}</div>`, 'card');
    tw('#sc-outro .left', { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.6 }, a - 0.2);
    g.related.slice(0, 3).forEach((_, i) => tw(`#nx-${i}`, { opacity: 0, x: 30 }, { opacity: 1, x: 0, duration: 0.45 }, a + 0.6 + i * 0.5));
    tw('#sc-outro .subscribe', { opacity: 0, scale: 0.8 }, { opacity: 1, scale: 1, duration: 0.5, ease: 'back.out(2)' }, a + 2.5); }

  // captions + voice
  const caps = [], audio = [];
  cues.forEach((c, i) => {
    audio.push(`<audio id="vo-${i}" src="voice/${path.basename(c.mp3)}" data-start="${c.start.toFixed(2)}" data-duration="${c.dur.toFixed(2)}" data-track-index="2"></audio>`);
    chunks(c.text, c.start, c.end - c.start).forEach((k, j) => {
      caps.push(`<div id="cap-${i}-${j}" class="clip caption" data-start="${k.start.toFixed(2)}" data-duration="${Math.max(0.5, k.dur).toFixed(2)}" data-track-index="3"><span>${esc(k.t)}</span></div>`);
    });
  });

  return `<!doctype html>
<html lang="${lang === 'hi' ? 'hi' : 'en'}" data-resolution="landscape">
<head><meta charset="UTF-8"><meta name="viewport" content="width=${W}, height=${H}">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<link rel="stylesheet" href="assets/docs-video.css">
<style>.caption span{font-family:${L.font};}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="${total.toFixed(2)}" data-width="${W}" data-height="${H}">
<div id="pill" class="clip" data-start="0" data-duration="${total.toFixed(2)}" data-track-index="5"><img src="assets/logo-wide.png" alt="SMSPort"></div>
${els.join('\n')}
${caps.join('\n')}
${audio.join('\n')}
</div>
<script>
window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true });
${tl.join('\n')}
window.__timelines["main"] = tl;
tl.seek(0);
</script></body></html>`;
}

// ---------- main ----------
async function make(job) {
  const t0 = Date.now();
  const [slug, nameArg] = job.split('=');
  const name = nameArg ?? `docs-${slug.split('/').pop()}`;
  const dir = path.join(STUDIO, 'videos', name);
  const demo = path.join(dir, 'demo');
  await mkdir(path.join(demo, 'assets'), { recursive: true });
  await mkdir(path.join(demo, 'voice'), { recursive: true });
  console.log(`\n=== ${slug} -> ${name} (${lang}) ===`);

  const g = await readGuide(slug);
  await writeFile(path.join(dir, 'guide.json'), JSON.stringify(g, null, 2) + '\n');
  const base = writeNarration(g);
  await writeFile(path.join(dir, 'cues.json'), JSON.stringify(base.map(({ id, kind, step }) => ({ id, kind, step })), null, 2) + '\n');
  const enSrt = path.join(dir, 'narration.en.srt');
  if (!existsSync(enSrt) || flag('--refresh-text')) await writeFile(enSrt, srt(base), 'utf8');
  const srtFile = path.join(dir, `narration.${lang}.srt`);
  if (!existsSync(srtFile)) throw new Error(`Missing ${srtFile}: translate narration.en.srt (same ${base.length} cues, same order).`);
  const texts = parseSrtTexts(await readFile(srtFile, 'utf8'));
  if (texts.length !== base.length) throw new Error(`${srtFile} has ${texts.length} cues, expected ${base.length} (see cues.json).`);

  // screenshots + brand assets
  for (const s of g.steps) {
    const out = path.join(demo, 'assets', `step-${s.n}.webp`);
    const r = await fetch(s.shot.src);
    if (!r.ok) throw new Error(`screenshot ${s.shot.src}: HTTP ${r.status}`);
    await writeFile(out, Buffer.from(await r.arrayBuffer()));
  }
  for (const f of ['docs-video.css', 'logo-wide.png']) await copyFile(path.join(TEMPLATE, f), path.join(demo, 'assets', f));
  await copyFile(path.join(STUDIO, 'brand', 'fonts', 'PlusJakartaSans.ttf'), path.join(demo, 'assets', 'PlusJakartaSans.ttf'));

  // voice + timeline
  const L = LANGS[lang];
  const vdir = path.join(dir, 'voice', lang);
  await mkdir(vdir, { recursive: true });
  const cues = [];
  let t = 0.9;
  for (const [i, c] of base.entries()) {
    const v = await voiceLine(vdir, L.voice, texts[i]);
    const prev = base[i - 1];
    if (prev) t += prev.step !== c.step || c.kind === 'step' ? 1.0 : 0.35; // longer breath between steps
    if (c.kind === 'outro') t += 0.4;
    cues.push({ ...c, text: texts[i], mp3: v.mp3, dur: v.dur, start: t, end: t + v.dur });
    await copyFile(v.mp3, path.join(demo, 'voice', path.basename(v.mp3)));
    t += v.dur;
  }
  const total = t + 3.5;
  console.log(`voice: ${cues.length} lines, ${total.toFixed(1)}s`);
  await writeFile(path.join(demo, 'index.html'), buildHtml({ g, name, cues, L, total }), 'utf8');

  // render
  const outDir = path.join(STUDIO, 'output');
  const raw = path.join(outDir, `${name}.${lang}.raw.mp4`);
  const out = path.join(outDir, `${name}.${lang}.mp4`);
  await sh('npx', ['hyperframes', 'render', '-q', flag('--draft') ? 'draft' : 'looks', '-o', raw], demo);

  // music under the voice, ducked with a sidechain compressor
  const music = path.join(STUDIO, MUSIC);
  if (existsSync(music)) {
    const fo = Math.max(0, total - 3);
    await run('ffmpeg', ['-y', '-v', 'error', '-i', raw, '-stream_loop', '-1', '-i', music, '-filter_complex',
      `[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.2,afade=t=in:st=0:d=1,afade=t=out:st=${fo.toFixed(2)}:d=3[bed];` +
      `[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[fg][sc];` +
      `[bed][sc]sidechaincompress=threshold=0.02:ratio=5:attack=40:release=400:knee=4[duck];` +
      `[fg][duck]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]`,
      '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out]);
    await rm(raw);
  } else {
    console.warn(`music missing (${MUSIC}); run python tools/fetch_audio_pack.py --music-only`);
    await copyFile(raw, out); await rm(raw);
  }

  // chapters, timed captions, check frames
  const ch = [['Intro', 0]];
  const need = cues.find((c) => c.kind === 'need'); if (need) ch.push(['What you need', need.start - 0.3]);
  for (const s of g.steps) ch.push([`Step ${s.n}: ${s.title}`, cues.find((c) => c.step === s.n).start - 0.35]);
  ch.push(["What's next", cues.find((c) => c.kind === 'outro').start - 0.3]);
  const chTxt = ch.map(([n, s]) => `${fmtCh(Math.max(0, s))} ${n}`).join('\n') + '\n';
  await writeFile(path.join(outDir, `${name}.${lang}.chapters.txt`), chTxt, 'utf8');
  await writeFile(path.join(outDir, `${name}.${lang}.srt`), cues.map((c, i) => `${i + 1}\n${toTs(Math.round(c.start * 1000))} --> ${toTs(Math.round(c.end * 1000))}\n${c.text}\n`).join('\n'), 'utf8');
  const fdir = path.join(outDir, `${name}-frames`);
  await rm(fdir, { recursive: true, force: true }); await mkdir(fdir, { recursive: true });
  const picks = [cues[0], need, ...g.steps.map((s) => cues.filter((c) => c.step === s.n && c.kind === 'bullet')[1] ?? cues.find((c) => c.step === s.n)), cues.at(-1)].filter(Boolean);
  for (const [i, c] of picks.entries()) {
    const at = Math.min(total - 0.5, c.start + Math.min(2.5, c.dur * 0.7));
    await run('ffmpeg', ['-y', '-v', 'error', '-ss', at.toFixed(2), '-i', out, '-frames:v', '1', path.join(fdir, `f${String(i).padStart(2, '0')}_${at.toFixed(0)}s.png`)]);
  }
  const secs = ((Date.now() - t0) / 1000).toFixed(0);
  console.log(`Chapters:\n${chTxt}Done: ${out} (${(await probe(out)).toFixed(1)}s video, made in ${secs}s)`);
}

for (const job of jobs) await make(job);

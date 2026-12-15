// SMSPort Studio: turn a recorded Playwright flow + narration into an MP4.
//
//   node tools/render-video.mjs <video-name>                  # legacy: narration.srt, Hindi voice, output/<name>.mp4
//   node tools/render-video.mjs <video-name> --lang en         # narration.en.srt, Sarvam en-IN, output/<name>.en.mp4
//   node tools/render-video.mjs <video-name> --lang hi         # narration.hi.srt (or narration.srt), Hindi voice
//   node tools/render-video.mjs <video-name> --lang hinglish   # narration.hinglish.srt, Sarvam hi-IN
//   node tools/render-video.mjs <video-name> --lang en --voice-only   # only make/cached voice lines, print durations
//
// Expects a recording made by `npm run record -- <name>`
// (videos/<name>/test-results/*/trace.zip + video.webm).
//
// With --lang, the same footage serves every language:
//   - words:    videos/<name>/narration.<lang>.srt (one cue per paragraph, same cue count in every language)
//   - timing:   videos/<name>/cues.json (written by the recording) overrides the SRT times by cue number,
//               so a translated SRT never needs re-timing. If a line runs long, the footage pauses.
//   - options:  videos/<name>/render.json (music, voice overrides, TTS word replacements, zoom/click stages)
//   - chapters: videos/<name>/chapters.json -> output/<name>.<lang>.chapters.txt (YouTube chapters)
//   - voice lines are cached in videos/<name>/voice/<lang>/ by text + settings hash.
import { Recast } from 'playwright-recast';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { createHash } from 'node:crypto';
import { mkdtemp, writeFile, readdir, readFile, mkdir, copyFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const run = promisify(execFile);
const STUDIO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const VOICE_HELPER = path.join(STUDIO, 'tools', 'tts_hi.py');
const SARVAM_HELPER = path.join(STUDIO, 'tools', 'tts_sarvam.py');

// Per-language defaults. render.json "voice" entries override these per video.
const LANGS = {
  en: {
    srt: ['narration.en.srt'],
    voice: { provider: 'sarvam', language_code: 'en-IN', speaker: 'aryaman_hi_ads', pace: 1.0 },
    font: 'Segoe UI',
  },
  hi: {
    srt: ['narration.hi.srt', 'narration.srt'],
    voice: { provider: 'edge' }, // tools/tts_hi.py (hi-IN-MadhurNeural), the existing Hindi voice
    font: 'Nirmala UI',
  },
  hinglish: {
    srt: ['narration.hinglish.srt'],
    voice: { provider: 'sarvam', language_code: 'hi-IN', speaker: 'aryaman_hi_ads', pace: 1.0 },
    font: 'Segoe UI',
  },
};

const args = process.argv.slice(2);
const name = args.find((a, i) => !a.startsWith('--') && args[i - 1] !== '--lang');
const langIdx = args.indexOf('--lang');
const lang = langIdx >= 0 ? args[langIdx + 1] : null;
const voiceOnly = args.includes('--voice-only');
if (!name || (langIdx >= 0 && !LANGS[lang])) {
  console.error(`Usage: node tools/render-video.mjs <video-name> [--lang ${Object.keys(LANGS).join('|')}] [--voice-only]`);
  process.exit(1);
}
const videoDir = path.join(STUDIO, 'videos', name);
const readJson = async (f, fallback) => (existsSync(f) ? JSON.parse(await readFile(f, 'utf8')) : fallback);

// ---------- SRT helpers ----------
const toMs = (t) => { const [h, m, s] = t.replace(',', '.').split(':'); return Math.round((+h * 3600 + +m * 60 + +s) * 1000); };
const toTs = (ms) => {
  const h = Math.floor(ms / 3600000), m = Math.floor(ms / 60000) % 60, s = Math.floor(ms / 1000) % 60, r = ms % 1000;
  const p = (n, w = 2) => String(n).padStart(w, '0');
  return `${p(h)}:${p(m)}:${p(s)},${p(r, 3)}`;
};
function parseSrt(text) {
  return text.replace(/\r/g, '').trim().split(/\n\s*\n/).map((block) => {
    const lines = block.split('\n');
    const ti = lines.findIndex((l) => l.includes('-->'));
    const [a, b] = lines[ti].split('-->').map((s) => s.trim());
    return { index: +lines[0] || null, startMs: toMs(a), endMs: toMs(b), text: lines.slice(ti + 1).join(' ').trim() };
  });
}
const writeSrt = (cues) => cues.map((c, i) => `${i + 1}\n${toTs(c.startMs)} --> ${toTs(c.endMs)}\n${c.text}\n`).join('\n');

// ---------- voice ----------
function makeVoice(settings, { cacheDir, replace = {} } = {}) {
  const ttsText = (t) => Object.entries(replace).reduce((s, [from, to]) => s.split(from).join(to), t);
  return {
    name: `smsport-${settings.provider}`,
    async isAvailable() { return true; },
    async synthesize(texts, options = {}) {
      const dir = cacheDir ?? options.workDir ?? (await mkdtemp(path.join(tmpdir(), 'studio-voice-')));
      await mkdir(dir, { recursive: true });
      const out = [];
      for (const [i, raw] of texts.entries()) {
        const text = ttsText(raw);
        const hash = createHash('sha1').update(JSON.stringify({ settings, text })).digest('hex').slice(0, 16);
        const mp3 = path.join(dir, cacheDir ? `${hash}.mp3` : `line-${i}.mp3`);
        if (!cacheDir || !existsSync(mp3)) {
          const txt = path.join(dir, `${hash}.txt`);
          await writeFile(txt, text, 'utf8');
          if (settings.provider === 'sarvam') {
            const extra = ['--lang', settings.language_code, '--pace', String(settings.pace ?? 1)];
            if (settings.pitch != null) extra.push('--pitch', String(settings.pitch));
            if (settings.loudness != null) extra.push('--loudness', String(settings.loudness));
            await run('python', [SARVAM_HELPER, txt, mp3, settings.speaker, ...extra]);
          } else {
            await run('python', [VOICE_HELPER, txt, mp3]);
          }
          console.log(`  voice ${i + 1}/${texts.length}: ${mp3}`);
        }
        const { stdout } = await run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', mp3]);
        out.push({ path: mp3, durationMs: Math.round(parseFloat(stdout) * 1000), format: { sampleRate: 24000, channels: 1, codec: 'mp3' } });
      }
      return out;
    },
  };
}

// ---------- legacy (no --lang): unchanged behaviour ----------
async function findRecording() {
  const results = path.join(videoDir, 'test-results');
  const recordings = existsSync(results)
    ? (await readdir(results, { withFileTypes: true })).filter((d) => d.isDirectory()).map((d) => path.join(results, d.name))
    : [];
  if (recordings.length === 0) {
    console.error(`No recording in ${results}. Run: npm run record -- ${name}`);
    process.exit(1);
  }
  return recordings[0];
}

const subtitleStyle = (font) => ({
  fontFamily: font,
  fontSize: 40,
  primaryColor: '#FFFFFF',
  backgroundColor: '#000000',
  backgroundOpacity: 0.62,
  padding: 18,
  bold: true,
  position: 'bottom',
  marginVertical: 50,
  chunkOptions: { maxCharsPerLine: 60, minCharsPerChunk: 15 },
});

if (!lang) {
  const outFile = path.join(STUDIO, 'output', `${name}.mp4`);
  await Recast
    .from(await findRecording())
    .parse()
    .speedUp({ duringIdle: 1.0, duringUserAction: 1.0, duringNetworkWait: 2.0, minSegmentDuration: 500 })
    .subtitlesFromSrt(path.join(videoDir, 'narration.srt'))
    .voiceover(makeVoice({ provider: 'edge' }))
    .autoZoom({ inputLevel: 1.4, clickLevel: 1.15, centerBias: 0.3 })
    .clickEffect({ color: '#10B981', opacity: 0.5, radius: 32, duration: 450, sound: false })
    .render({ format: 'mp4', resolution: '1080p', fps: 30, burnSubtitles: true, subtitleStyle: subtitleStyle('Nirmala UI') })
    .toFile(outFile);
  console.log(`Done: ${outFile}`);
  process.exit(0);
}

// ---------- --lang ----------
const cfg = await readJson(path.join(videoDir, 'render.json'), {});
const L = LANGS[lang];
const voiceSettings = { ...L.voice, ...(cfg.voice?.[lang] ?? {}) };
const srtFile = L.srt.map((f) => path.join(videoDir, f)).find((f) => existsSync(f));
if (!srtFile) {
  console.error(`Missing narration for ${lang}: write videos/${name}/${L.srt[0]} (same cue count as the other languages).`);
  process.exit(1);
}
const cues = parseSrt(await readFile(srtFile, 'utf8'));
const timing = await readJson(path.join(videoDir, 'cues.json'), null);
if (timing) {
  const byCue = new Map(timing.cues.map((c) => [c.cue, c]));
  cues.forEach((c, i) => {
    const t = byCue.get(i + 1);
    if (t) { c.startMs = t.startMs; c.endMs = t.endMs; } else console.warn(`cues.json has no cue ${i + 1}; keeping SRT time`);
  });
  if (timing.cues.length !== cues.length) console.warn(`cue count differs: SRT ${cues.length}, cues.json ${timing.cues.length}`);
}

const voice = makeVoice(voiceSettings, { cacheDir: path.join(videoDir, 'voice', lang), replace: cfg.tts_replace?.[lang] });

if (voiceOnly) {
  const res = await voice.synthesize(cues.map((c) => c.text));
  const durations = res.map((r, i) => ({ cue: i + 1, voiceMs: r.durationMs, windowMs: cues[i].endMs - cues[i].startMs }));
  await writeFile(path.join(videoDir, 'voice', lang, 'durations.json'), JSON.stringify(durations, null, 2));
  for (const d of durations) console.log(`cue ${d.cue}: voice ${(d.voiceMs / 1000).toFixed(2)}s, window ${(d.windowMs / 1000).toFixed(2)}s${d.voiceMs > d.windowMs ? '  (footage will pause)' : ''}`);
  console.log(`total voice ${(durations.reduce((s, d) => s + d.voiceMs, 0) / 1000).toFixed(1)}s`);
  process.exit(0);
}

const work = await mkdtemp(path.join(tmpdir(), 'studio-render-'));
const timedSrt = path.join(work, `narration.${lang}.srt`);
await writeFile(timedSrt, writeSrt(cues), 'utf8');

let pipeline = Recast
  .from(await findRecording())
  .parse()
  .speedUp(cfg.speedUp ?? { duringIdle: 1.0, duringUserAction: 1.0, duringNetworkWait: 2.0, minSegmentDuration: 500 })
  .subtitlesFromSrt(timedSrt)
  .voiceover(voice, { normalize: { targetLufs: -16, truePeakDb: -1.5 } });
if (cfg.autoZoom !== false) pipeline = pipeline.autoZoom(cfg.autoZoom ?? { inputLevel: 1.4, clickLevel: 1.15, centerBias: 0.3 });
if (cfg.clickEffect !== false) pipeline = pipeline.clickEffect(cfg.clickEffect ?? { color: '#10B981', opacity: 0.5, radius: 32, duration: 450, sound: false });
if (cfg.music) {
  const music = path.resolve(STUDIO, cfg.music.path);
  if (existsSync(music)) pipeline = pipeline.backgroundMusic({ ...cfg.music, path: music });
  else console.warn(`music not found (${cfg.music.path}); run: python tools/fetch_audio_pack.py --music-only`);
}

const outDir = path.join(STUDIO, 'output');
const outFile = path.join(outDir, `${name}.${lang}.mp4`);
await pipeline
  .render({ format: 'mp4', resolution: '1080p', fps: 30, burnSubtitles: true, subtitleStyle: { ...subtitleStyle(L.font), ...(cfg.subtitleStyle ?? {}) } })
  .toFile(outFile);

const renderedSrt = path.join(outDir, `${name}.${lang}.srt`);

// The recording keeps running a few seconds while Playwright closes the test: cut the video
// `tailMs` after the last line ends (render.json), with a short audio/video fade.
if (cfg.tailMs != null && existsSync(renderedSrt)) {
  const lastEnd = Math.max(...parseSrt(await readFile(renderedSrt, 'utf8')).map((c) => c.endMs));
  const T = (lastEnd + cfg.tailMs) / 1000;
  const { stdout } = await run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', outFile]);
  if (parseFloat(stdout) > T + 0.5) {
    const tmp = path.join(work, 'trimmed.mp4');
    await run('ffmpeg', ['-y', '-v', 'error', '-i', outFile, '-t', T.toFixed(3),
      '-vf', `fade=t=out:st=${(T - 0.8).toFixed(3)}:d=0.8`, '-af', `afade=t=out:st=${(T - 2.5).toFixed(3)}:d=2.5`,
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp]);
    await copyFile(tmp, outFile);
    console.log(`Trimmed to ${T.toFixed(1)}s`);
  }
}

// YouTube chapters from the rendered subtitle times (recast writes output/<name>.<lang>.srt).
const chapters = await readJson(path.join(videoDir, 'chapters.json'), null);
if (chapters && existsSync(renderedSrt)) {
  const rendered = parseSrt(await readFile(renderedSrt, 'utf8'));
  const fmt = (ms) => { const s = Math.floor(ms / 1000); const h = Math.floor(s / 3600); const m = Math.floor(s / 60) % 60; const r = String(s % 60).padStart(2, '0'); return h ? `${h}:${String(m).padStart(2, '0')}:${r}` : `${m}:${r}`; };
  const lines = chapters.chapters.map((c, i) => {
    const at = i === 0 ? 0 : rendered[c.cue - 1]?.startMs ?? 0; // YouTube needs the first chapter at 0:00
    return `${fmt(at)} ${c.title[lang] ?? c.title.en}`;
  });
  const chaptersFile = path.join(outDir, `${name}.${lang}.chapters.txt`);
  await writeFile(chaptersFile, lines.join('\n') + '\n', 'utf8');
  console.log(`Chapters: ${chaptersFile}\n${lines.join('\n')}`);
}
console.log(`Done: ${outFile}`);

// SMSPort Studio: turn a recorded Playwright flow + Hindi narration into an MP4.
//
//   node tools/render-video.mjs <video-name>
//
// Expects videos/<name>/narration.srt and a recording made by
// `npm run record -- <name>` (videos/<name>/test-results/*/trace.zip + video.webm).
// Output: output/<name>.mp4
import { Recast } from 'playwright-recast';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { mkdtemp, writeFile, readdir } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const run = promisify(execFile);
const STUDIO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const VOICE_HELPER = path.join(STUDIO, 'tools', 'tts_hi.py');

const name = process.argv[2];
if (!name) {
  console.error('Usage: node tools/render-video.mjs <video-name>');
  process.exit(1);
}
const videoDir = path.join(STUDIO, 'videos', name);
const results = path.join(videoDir, 'test-results');
const recordings = (await readdir(results, { withFileTypes: true }))
  .filter((d) => d.isDirectory())
  .map((d) => path.join(results, d.name));
if (recordings.length === 0) {
  console.error(`No recording in ${results}. Run: npm run record -- ${name}`);
  process.exit(1);
}

/** Hindi voice (tools/tts_hi.py) as a playwright-recast TtsProvider. */
const SmsPortHindiVoice = {
  name: 'smsport-hindi',
  async isAvailable() { return true; },
  async synthesize(texts, options = {}) {
    const dir = options.workDir ?? (await mkdtemp(path.join(tmpdir(), 'studio-voice-')));
    const out = [];
    for (const [i, text] of texts.entries()) {
      const txt = path.join(dir, `line-${i}.txt`);
      const mp3 = path.join(dir, `line-${i}.mp3`);
      await writeFile(txt, text, 'utf8');
      await run('python', [VOICE_HELPER, txt, mp3]);
      const { stdout } = await run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', mp3]);
      out.push({ path: mp3, durationMs: Math.round(parseFloat(stdout) * 1000), format: { sampleRate: 24000, channels: 1, codec: 'mp3' } });
    }
    return out;
  },
};

const outFile = path.join(STUDIO, 'output', `${name}.mp4`);
await Recast
  .from(recordings[0])
  .parse()
  .speedUp({ duringIdle: 1.0, duringUserAction: 1.0, duringNetworkWait: 2.0, minSegmentDuration: 500 })
  .subtitlesFromSrt(path.join(videoDir, 'narration.srt'))
  .voiceover(SmsPortHindiVoice)
  .autoZoom({ inputLevel: 1.4, clickLevel: 1.15, centerBias: 0.3 })
  .clickEffect({ color: '#10B981', opacity: 0.5, radius: 32, duration: 450, sound: false })
  .render({
    format: 'mp4',
    resolution: '1080p',
    fps: 30,
    burnSubtitles: true,
    subtitleStyle: {
      fontFamily: 'Nirmala UI',
      fontSize: 40,
      primaryColor: '#FFFFFF',
      backgroundColor: '#000000',
      backgroundOpacity: 0.62,
      padding: 18,
      bold: true,
      position: 'bottom',
      marginVertical: 50,
      chunkOptions: { maxCharsPerLine: 60, minCharsPerChunk: 15 },
    },
  })
  .toFile(outFile);

console.log(`Done: ${outFile}`);

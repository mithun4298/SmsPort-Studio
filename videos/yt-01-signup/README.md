# YouTube Ep. 1 — Sign up for SMSPort and create your workspace (16:9)

Footage and words are separate, so a new language needs **no re-recording**.

| File | What |
|---|---|
| `tests/yt-01-signup.spec.mjs` | The recording: scene cards + the real smsport.in signup form with dummy data. Never clicks *Create workspace*. |
| `scenes/` | Title, checklist, address bar, verify-email, dashboard and end cards + `studio-overlay.js` (camera zoom, cursor, ripples, callouts, SMSPort pill). |
| `narration.en.srt` | English words, one cue per paragraph (times are overwritten from `cues.json`). |
| `cues.json` | Written by the recording: when each cue's footage starts/ends. |
| `chapters.json` | YouTube chapter titles → first cue of each chapter. |
| `render.json` | Music, voice per language, TTS pronunciation fixes. |

## Make it

```powershell
node tools/render-video.mjs yt-01-signup --lang en --voice-only   # voice lines (cached) + durations.json
npm run record -- yt-01-signup                                    # ~4 min, writes test-results/ + cues.json
node tools/render-video.mjs yt-01-signup --lang en                # output/yt-01-signup.en.mp4 + .chapters.txt
```

## Add Hindi or Hinglish

1. Copy `narration.en.srt` to `narration.hi.srt` (or `narration.hinglish.srt`) and translate each cue. Keep the **same 14 cues in the same order**; times don't matter.
2. Optional: add `"hi"` titles in `chapters.json`.
3. `node tools/render-video.mjs yt-01-signup --lang hi` → `output/yt-01-signup.hi.mp4`. If a line runs longer than its footage, the video pauses on that frame until the line ends.

The on-screen callouts (scene cards, tips) are English. For a fully Hindi video, translate the strings in the spec/scenes and record again.

## Dashboard shot

The workspace/dashboard scene uses the public docs screenshot `01-dashboard-overview.png` (blurred account) because recording needs a signed-in demo workspace. To replace it: sign in to a demo workspace with sample data, save a 1920×1080 screenshot as `scenes/assets/dashboard-docs.png` (check for real data first), record again.

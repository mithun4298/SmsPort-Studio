# SMSPort Studio

One place to make **9:16 Hindi/Hinglish marketing reels** (`HyperFrames` + `Sarvam AI` + `CC0 Audio`), **step-by-step docs screenshots**, and **Hindi tutorial videos** for SMSPort.

- **AI Assistant Guide (for Claude Code / Agents):** [CLAUDE.md](CLAUDE.md)
- **Playbook (docs & tutorial workflow):** [docs/PLAYBOOK.md](docs/PLAYBOOK.md)
- **Decisions and why:** [docs/DECISIONS.md](docs/DECISIONS.md)
- **Future plan:** [docs/PLAN.md](docs/PLAN.md)

## Folder map

| Folder | What goes here | In git? |
|---|---|---|
| `brand/` | Logos, `brand.json`, `fonts/`, `audio/sfx/` (15 CC0 UI SFX), `audio/music/` (166 CC0 tracks via script) | yes (except `music/*.mp3`) |
| `templates/vextro-reel/` | Primary 9:16 Hinglish motion-UI reel template (Sarvam + CC0 SFX/music + HyperFrames) | yes (`demo/` & `voice/` ignored) |
| `templates/hyperframes-steps/` | 16:9 screenshot-steps tutorial template | yes |
| `videos/<name>/` | Individual video projects (`clinic-booking-reel`, `smsport-promo-9x16`, `site-tour`) | yes (`demo/`, `voice/`, `test-results/` ignored) |
| `avatars/` | Presenter portraits (optional, CTA only) | yes |
| `tools/` | `tts_sarvam.py`, `fetch_audio_pack.py`, `tts_hi.py`, `record.mjs`, `render-video.mjs`, `docs-blur.js` | yes |
| `references/` | Reference reels (gitignored) | no |
| `screens/` | App screenshots | no |
| `voices/`, `models/`, `output/` | Generated voices, offline models, rendered `.mp4` files | no |

## One-time setup on a new computer

Requires **Node.js**, **Python 3.10+**, and **FFmpeg**.

```powershell
git clone https://github.com/mithun4298/SmsPort-Studio.git
cd SmsPort-Studio
npm install
python -m pip install -r requirements.txt
winget install --id Gyan.FFmpeg -e
```

1. **Add your Sarvam AI key** (for natural Hindi/Hinglish voiceovers):
   Copy `.env.example` to `.env` and set `SARVAM_API_KEY=...`, then test:
   ```powershell
   python tools/sarvam_test.py
   ```
2. **Download the 166 CC0 background music tracks** (`brand/audio/music/`):
   ```powershell
   python tools/fetch_audio_pack.py --music-only
   ```

## Make a 9:16 Marketing Reel (`templates/vextro-reel/`)

```powershell
python templates/vextro-reel/make_voice.py          # 1. Generate Sarvam ritu_hi_social clips + timings
python templates/vextro-reel/build_composition.py   # 2. Build 1080x1920 HyperFrames HTML + GSAP + SFX
cd templates/vextro-reel/demo
$env:DO_NOT_TRACK="1"; $env:HYPERFRAMES_NO_TELEMETRY="1"
npx hyperframes render -o ../../../output/my-reel.mp4
```

To make a new reel, copy `templates/vextro-reel/` to `videos/<new-name>/`, update the beats in `make_voice.py`, pick a music track from `brand/audio/music/<category>/`, and customize the animated UI scenes in `build_composition.py`.

## Make a 16:9 Tutorial Video (`playwright-recast`)

```powershell
npm run record -- site-tour     # 1. Playwright clicks through the flow (video + trace)
npm run render -- site-tour     # 2. Hindi voice + subtitles + click ripples + zoom → output/site-tour.mp4
```

Details: [docs/PLAYBOOK.md](docs/PLAYBOOK.md).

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
| `templates/reel-engine/` | Modular 9:16 engine (`themes/` + `blocks/` + `engine.py`) | yes |
| `templates/vextro-reel/` | Standalone 9:16 clinic reel example | yes (`demo/` & `voice/` ignored) |
| `templates/hyperframes-steps/` | 16:9 screenshot-steps tutorial template | yes |
| `videos/<name>/` | Video projects (`whatsapp-bulk-reel`, `clinic-booking-reel`, `smsport-promo-9x16`, `site-tour`) | yes (`demo/`, `voice/`, `test-results/` ignored) |
| `avatars/` | Presenter portraits (optional, CTA only) | yes |
| `tools/` | `make_reel.py`, `tts_sarvam.py`, `fetch_audio_pack.py`, `tts_hi.py`, `record.mjs`, `render-video.mjs` | yes |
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

## Make a 9:16 Marketing Reel in 1 Command (`templates/reel-engine/`)

Create a short `videos/<new-name>/reel.json` picking a theme (`mint`, `tech-grid`, `paper-kit`, `dark-neon`), music track, and modular scene blocks (`hook_phone`, `myth_galat`, `list_cards`, `api_connect`, `whatsapp_flow`, `live_dashboard`, `flow_diagram`, `pricing_compare`, `industry_grid`, `cta_brand`, `custom`), then run:

```powershell
python tools/make_reel.py videos/whatsapp-bulk-reel/reel.json
```

Use `--draft` for fast preview renders or `--skip-voice` when tweaking visuals. Details: [CLAUDE.md](CLAUDE.md).

## Make a 16:9 Tutorial Video (`playwright-recast`)

```powershell
npm run record -- site-tour     # 1. Playwright clicks through the flow (video + trace)
npm run render -- site-tour     # 2. Hindi voice + subtitles + click ripples + zoom → output/site-tour.mp4
```

Details: [docs/PLAYBOOK.md](docs/PLAYBOOK.md).

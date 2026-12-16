# CLAUDE.md — SMSPort Studio Instructions

This file gives Claude Code (or any AI coding assistant) everything needed to create new **SMSPort 9:16 marketing reels** and **16:9 product tutorials** automatically and consistently.

---

## 0. First-Time Setup Check on a New Machine

Before building a reel on a brand-new computer, check and fix missing dependencies automatically (only ask the user once for `SARVAM_API_KEY`):
1. **`node_modules/` missing** → run `npm install`
2. **`sarvamai` Python package missing** → run `python -m pip install -r requirements.txt`
3. **`ffmpeg` missing** → run `winget install --id Gyan.FFmpeg -e`
4. **`brand/audio/music/` empty** → run `python tools/fetch_audio_pack.py --music-only`
5. **`.env` missing `SARVAM_API_KEY`** → copy `.env.example` to `.env` and ask the user once to provide their key.

---

## 1. Studio Rules & Creative Standards (Must Follow)

1. **Always include the SMSPort logo:** Use the small top pill `<img src="assets/logo-wide.png" alt="SMSPort" />` across scenes and the brand logo + `smsport.in` in the CTA.
2. **No unnecessary steps / progress bars:** Do **not** add `Part 1/5`, `01 / 10`, top progress bars, or step-tracker pills (`Step 1 | Step 2 | Step 3`) to marketing reels unless the user explicitly asks for a numbered tutorial.
3. **Signature 9:16 Visual Style (`templates/vextro-reel/`):**
   - Light-mint/white gradient canvas (`#e6f9ef` → `#ffffff` → `#f1f5f9`), colors from `brand/brand.json`, display font `brand/fonts/PlusJakartaSans.ttf`.
   - **Hinglish on-screen text in Latin script** (e.g. `"Clinic mein calls miss?"`, `"Galat."`, `"Sahi tarika dekho."`) with bold `Plus Jakarta Sans`, red (`#ef4444`) for pain points/strikethroughs and emerald (`#059669`) for solutions.
   - **Pure motion UI over static avatars:** Build animated SaaS/WhatsApp cards, cursor click ripples, status flips (`Connecting... → Connected`), live metric bars, and word-by-word text reveals. Keep presenter portraits (`avatars/`) out of middle scenes; only use them in the final CTA if the user asks.
4. **Always pick fresh music for unique reel patterns:**
   - Pick an appropriate CC0 track from `brand/audio/manifest.json` (`brand/audio/music/<category>/<track>.mp3`) — e.g. `chillhop/` for clean SaaS explainers, `funk-soul/` for energetic promos, `ambient-lofi/` for healthcare/calm topics, `activities/` for workflow/tech demos.
   - Mix music softly (`data-volume="0.14"`–`"0.18"`) under voice (`data-volume="1.05"`).
   - Pair visual actions with normalized UI SFX from `brand/audio/sfx/` (`pop`, `pop_soft`, `pluck`, `click`, `tick`, `switch`, `toggle`, `swoosh_in`, `swoosh_out`, `open`, `close`, `scroll`, `ding`, `confirm`, `error`).
5. **Safety & Privacy (from `docs/PLAYBOOK.md`):**
   - **Never commit `.env`** or print/hardcode `SARVAM_API_KEY`.
   - Never expose real customer data in screenshots or videos; use fake demo data or `tools/docs-blur.js`.

---

## 2. How to Create a New 9:16 Reel Fast (Low-Token Modular Engine)

Use the modular **`reel-engine`** (`templates/reel-engine/`) + **`tools/make_reel.py`** so you only write a short `reel.json` (~40 lines) instead of full HTML/CSS (or run `python tools/auto_reel.py --topic "..." --name <slug>` for **zero-coding-token** Sarvam-powered creation):

1. **Token-Saver Rule — Read ONLY `BLOCKS_CHEATSHEET.md` first:**
   Before reading individual `.py` or `.html` block files, read **`templates/reel-engine/BLOCKS_CHEATSHEET.md`** — it contains the visually verified dimensions, aspect-ratio flags (`9:16` vs `16:9`), exact JSON keys, and gotchas for all **28 native blocks** and **87 `hf-catalog` blocks**.
   Use starter presets in `templates/reel-engine/presets/` (`whatsapp-bot-demo`, `digital-agency-3d`, `client-roi-proof`, `wabsyin-story`).

1. **Ensure music library exists locally:**
   If `brand/audio/music/` has no `.mp3` files yet, run:
   ```powershell
   python tools/fetch_audio_pack.py --music-only
   ```
2. **Create `videos/<reel-name>/reel.json`:**
   - Start from **`templates/reel-engine/presets/wabsyin-story.json`** for high-retention storytelling arcs (Hook Chat → Night Contrast → System Beat → AI Orb → Proof Card → Sunburst Twist → Payoff → Action CTA).
   - Pick a **`theme`** (`templates/reel-engine/themes/`): `tech-grid` (`Wabsyin`-style), `mint` (`Vextro`-style), `paper-kit` (`WA CRM`-style), or `dark-neon`.
   - Use **at least 1 dark pattern interrupt** (`"mood": "night"` or `"mood": "sunburst"`) in every 5+ scene reel (`tools/reel_lint.py` enforces this automatically).
   - Pick a **`music`** track or category folder (e.g. `"hybrid/cassette-pastel-nights.mp3"`, `"chillhop"`, `"activities/2-am-debug-loop.mp3"`).
   - **Global Audio Dynamics (Automatic):** `make_reel.py` automatically modulates voice energy per scene (`auto_dynamics` in `brand/brand.json` — faster/brighter `pace=1.08, pitch=0.08` on hooks/twists/CTAs, calmer/deeper `pace=0.92, pitch=-0.08` on `night`/`dark` scenes; override any scene directly via `pace`, `pitch`, `loudness`, or `speaker`) and applies FFmpeg `sidechaincompress` music auto-ducking (`auto_duck: true`, music ducks cleanly under voice/SFX and swells in pauses and outro).
   - Optional **`voice`** override (defaults to `brand/brand.json` `"aryaman_hi_ads"`).
   - Assemble **`scenes`** cleanly **without repeating back-to-back layouts**:
     - **First check local engines & installed catalog (`templates/reel-engine/` + `templates/hf-catalog/`):**
       - **SMSPort native blocks (`templates/reel-engine/blocks/`):** `wa_chat_phone`, `lead_drain_hook`, `kinetic_stat`, `drip_timeline`, `focus_beat` (`statement`, `orb`, `proof_card`, `bulb`), `twist_banner`, `wabsyin_scan`, `industry_grid`, `cta_actions`, `hook_phone`, `myth_galat`, `list_cards`, `api_connect`, `whatsapp_flow`, `live_dashboard`, `flow_diagram`, `pricing_compare`, `cta_brand`, `custom`.
       - **87 Installed Official HyperFrames Blocks, 3D & Digital Solutions (`templates/hf-catalog/` via `hf_block`):** `vfx-iphone-device`, `ios26-liquid-glass`, `liquid-glass-widgets`, `exploded-stack`, `extruded-logo`, `apple-money-count`, `social-proof-card`, `star-rating-fill`, `product-turntable`, `code-3d-extrude`, `terminal-simulator`, `notification-cascade`, `message-thread-reveal`, `ai-chat-reveal`, `flowchart-vertical`, `bar-chart-race`, `carousel-vision-1`, etc. (see `templates/hf-catalog/CATALOG.md`). Always override `vars.brandLogo` → `"assets/logo-wide.png"`, `appName` → `"SMSPort"`, and domain → `"smsport.in"`.
     - **Need a brand-new style not in local templates/hf-catalog?** Browse/install from the 447-item official catalog:
       ```powershell
       npx hyperframes catalog
       npx hyperframes add <name> --dir=templates/hf-catalog --no-clipboard
       ```
   - Use `[em:...]` (brand accent), `[red:...]` (danger), and **`[it:...]`** (`Playfair Display` serif-italic editorial contrast) inline tags in titles/captions.
   - Keep **1 concept per beat** (max 3 items on card blocks; zero walls of text).
3. **Run 1 command to lint + generate cached Sarvam voices + build HTML + render + verify MP4:**
   ```powershell
   python tools/make_reel.py videos/<reel-name>/reel.json
   ```
   *(Add `--draft` for fast timing previews, or `--skip-voice` if only tweaking `reel.json` visuals/music; unchanged voice lines are cached by SHA1 hash in `voice/cache.json`. `tools/reel_lint.py` automatically verifies pre-render diversity and post-render `1080x1920`, loudness, and contrast scene cuts.)*
4. **If adding a brand-new reusable block or theme:**
   - Add a single small file in `templates/reel-engine/blocks/<name>.py` or `themes/<name>.css` (never bloat one monolith).
   - Follow HyperFrames v0.10.7 rules: paused GSAP timeline on `window.__timelines["main"]`, only animate `opacity, x, y, scale, scaleX, scaleY, rotation, width, height, visibility` (no CSS `@keyframes` or GSAP `onUpdate`), and avoid CSS `transform: translateX(-50%)` on GSAP-animated elements.
5. **Mandatory Post-Render Verification:** Extract 6+ scene frames via `ffmpeg` and visually confirm: zero half-empty phones, crisp serif-italic highlights, dark/sunburst contrast cuts working, zero clipped elements, and clear top SMSPort pill.

---

## 3. Key Paths Reference

| What | Path |
|---|---|
| Modular 9:16 engine (themes + blocks) | `templates/reel-engine/` |
| Verified block & `vars` reference (read first!) | `templates/reel-engine/BLOCKS_CHEATSHEET.md` |
| 1-command zero-coding-token reel generator | `tools/auto_reel.py` |
| 1-command 9:16 reel builder | `tools/make_reel.py` |
| Sample `tech-grid` reel spec | `videos/whatsapp-bulk-reel/reel.json` |
| Brand palette, font, voice & audio defaults | `brand/brand.json` |
| Audio manifest (166 tracks + 15 SFX metadata) | `brand/audio/manifest.json` |
| Sarvam TTS helper (`bulbul:v4-flash`) | `tools/tts_sarvam.py` |
| CC0 Music & SFX downloader | `tools/fetch_audio_pack.py` |
| Free fallback Hindi TTS (`edge-tts`) | `tools/tts_hi.py` |
| 9:16 Hinglish template | `templates/vextro-reel/` |
| 16:9 screenshot-steps template | `templates/hyperframes-steps/` |
| Browser-recorded tutorials (`playwright-recast`) | `tools/record.mjs`, `tools/render-video.mjs` |

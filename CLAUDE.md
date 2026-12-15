# CLAUDE.md — SMSPort Studio Instructions

This file gives Claude Code (or any AI coding assistant) everything needed to create new **SMSPort 9:16 marketing reels** and **16:9 product tutorials** automatically and consistently.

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

Use the modular **`reel-engine`** (`templates/reel-engine/`) + **`tools/make_reel.py`** so you only write a short `reel.json` (~40 lines) instead of full HTML/CSS:

1. **Ensure music library exists locally:**
   If `brand/audio/music/` has no `.mp3` files yet, run:
   ```powershell
   python tools/fetch_audio_pack.py --music-only
   ```
2. **Create `videos/<reel-name>/reel.json`:**
   - Pick a **`theme`** (`templates/reel-engine/themes/`): `mint` (`Vextro`-style), `tech-grid` (`Wabsyin`-style), `paper-kit` (`WA CRM`-style), or `dark-neon`.
   - Pick a **`music`** track or category folder (e.g. `"chillhop"`, `"activities/2-am-debug-loop.mp3"`, `"funk-soul"`).
   - Optional **`voice`** override (defaults to `brand/brand.json` `"ritu_mr_insurance"`, or set `"speaker": "ritu_hi_social"`, `"sunny_hi_reels"`, `"shubh_enhi_ads"`, `"ritu_hi_medical"`, etc.).
   - Assemble **`scenes`** from modular blocks in `templates/reel-engine/blocks/`:
     - `hook_phone`, `myth_galat`, `list_cards`, `api_connect`, `whatsapp_flow`, `live_dashboard`, `flow_diagram`, `pricing_compare`, `industry_grid`, `cta_brand`, or `custom` (for one-off bespoke HTML/GSAP scenes).
   - Use `[em:...]` (brand accent) and `[red:...]` (danger/highlight) inline tags in titles for automatic word-by-word kinetic reveals.
   - See `videos/whatsapp-bulk-reel/reel.json` for a complete working example.
3. **Run 1 command to generate cached Sarvam voices + build HTML + render MP4:**
   ```powershell
   python tools/make_reel.py videos/<reel-name>/reel.json
   ```
   *(Add `--draft` for fast timing previews, or `--skip-voice` if only tweaking `reel.json` visuals/music; unchanged voice lines are cached by SHA1 hash in `voice/cache.json`.)*
4. **If adding a brand-new reusable block or theme:**
   - Add a single small file in `templates/reel-engine/blocks/<name>.py` or `themes/<name>.css` (never bloat one monolith).
   - Follow HyperFrames v0.10.7 rules: paused GSAP timeline on `window.__timelines["main"]`, only animate `opacity, x, y, scale, scaleX, scaleY, rotation, width, height, visibility` (no CSS `@keyframes` or GSAP `onUpdate`), and avoid CSS `transform: translateX(-50%)` on GSAP-animated elements.
5. **Quick verification:** Check `ffprobe` (`1080x1920`, `30fps`) and `ffmpeg -af volumedetect`; spot-check 1–2 frames if you created a new `custom` or newly authored block.

---

## 3. Key Paths Reference

| What | Path |
|---|---|
| Modular 9:16 engine (themes + blocks) | `templates/reel-engine/` |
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

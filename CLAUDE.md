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

## 2. How to Create a New 9:16 Marketing Reel Automatically

When the user asks for a new reel (e.g. *"Make a 9:16 reel for SMSPort Bulk Broadcast / Restaurant / Real Estate"*):

1. **Ensure music library exists locally:**
   If `brand/audio/music/` has no `.mp3` files yet, run:
   ```powershell
   python tools/fetch_audio_pack.py --music-only
   ```
2. **Copy the template:**
   Copy `templates/vextro-reel/` to `videos/<reel-name>/`.
   *(Adjust `STUDIO = ROOT.resolve().parents[1]` if depth matches `videos/<reel-name>/` — both `templates/<name>/` and `videos/<name>/` are 2 levels below repo root.)*
3. **Write Hindi spoken beats + Hinglish display text in `make_voice.py`:**
   - Spoken `tts` should be **natural Devanagari Hindi** (with English product terms written phonetically where clearer, e.g. `एसएमएस पोर्ट`, `व्हाट्सऐप एपीआई`) so Sarvam pronounces everything smoothly.
   - On-screen `display` should be **punchy Hinglish in Latin script**.
   - Keep each beat short (1.5–4.5s) so visual cuts and SFX sync tightly to `ffprobe` beat durations.
   - Run `python videos/<reel-name>/make_voice.py` (calls `tools/tts_sarvam.py` using `bulbul:v4-flash`, `speaker="ritu_hi_social"`, trims silence edges, writes `scenes.json`).
   - *Free fallback if user has no Sarvam key:* `tools/tts_hi.py` (`edge-tts`).
4. **Design the animated scenes in `build_composition.py`:**
   - Copy `brand/fonts/PlusJakartaSans.ttf`, `logo-wide.png`, `sp-emblem.png`, `node_modules/hyperframes/dist/vendor/npm/gsap@3.15.0/dist/gsap.min.js`, chosen `brand/audio/music/<cat>/<track>.mp3`, and `brand/audio/sfx/*.mp3` into `demo/assets/`.
   - Pick a unique background track & fresh UI layout pattern fitting the topic (WhatsApp chat bot flow, broadcast wave, team inbox routing, CRM webhook, pricing comparison, etc.).
   - Match each SFX `<audio>` `data-duration` to its actual file duration from `brand/audio/manifest.json` (avoids compile warnings).
5. **Follow HyperFrames v0.10.7 rules strictly:**
   - Root element: `<div id="root" data-composition-id="main" data-start="0" data-duration="..." data-width="1080" data-height="1920" data-fps="30">`.
   - Timeline: `const tl = gsap.timeline({ paused: true }); ... window.__timelines["main"] = tl; tl.seek(0);`.
   - **Only animate HyperFrames-supported GSAP properties:** `opacity`, `x`, `y`, `scale`, `scaleX`, `scaleY`, `rotation`, `width`, `height`, `visibility`. Never use CSS `@keyframes` or GSAP `onUpdate` counters (HyperFrames renders by seeking the GSAP timeline frame-by-frame).
   - Never apply CSS `transform: translateX(-50%)` on an element that GSAP also animates with `x`/`y`/`scale` (unless GSAP owns `xPercent`), or GSAP will overwrite the centering.
   - Run `python videos/<reel-name>/build_composition.py`.
6. **Render with telemetry disabled:**
   ```powershell
   cd videos/<reel-name>/demo
   $env:DO_NOT_TRACK="1"; $env:HYPERFRAMES_NO_TELEMETRY="1"
   npx hyperframes render -o ../../../output/<reel-name>.mp4
   ```
7. **Always visually & audio-verify the output MP4 before finishing:**
   - Extract 1 frame per scene via `ffmpeg -ss <t> -i output/<reel-name>.mp4 -frames:v 1 ...` and inspect them to confirm zero text overlap, zero clipped cards, and proper logo placement.
   - Check `ffprobe` resolution (`1080x1920`, `30fps`) and `ffmpeg -af volumedetect` (target mean around `-15` to `-21 dB`, max `< -1 dB`).

---

## 3. Key Paths Reference

| What | Path |
|---|---|
| Brand palette, font, voice & audio defaults | `brand/brand.json` |
| Audio manifest (166 tracks + 15 SFX metadata) | `brand/audio/manifest.json` |
| Sarvam TTS helper (`bulbul:v4-flash`) | `tools/tts_sarvam.py` |
| CC0 Music & SFX downloader | `tools/fetch_audio_pack.py` |
| Free fallback Hindi TTS (`edge-tts`) | `tools/tts_hi.py` |
| 9:16 Hinglish template | `templates/vextro-reel/` |
| 16:9 screenshot-steps template | `templates/hyperframes-steps/` |
| Browser-recorded tutorials (`playwright-recast`) | `tools/record.mjs`, `tools/render-video.mjs` |

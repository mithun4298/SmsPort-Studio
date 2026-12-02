# Decisions (Dec 2026)

## Video tool: playwright-recast
- Reviewed by reading the code before installing (2026-12-02): MIT, 66★, 130 test files,
  3 small dependencies, no install scripts, no tracking. Only outside call: an optional
  "Jev" AI director (api.typesafe.ai), used only with its own API key.
- Trial on smsport.in public pages: real recording, Hindi burned subtitles, click
  ripples, auto-zoom on typing, auto-pause when the voice runs long. Chosen.
- **Argo** (MIT, 246★) also worked (cards/callouts, built on HyperFrames, Sarvam Hindi
  support) but needed float32 WAV and more setup. Kept as an alternative.
- **HyperFrames** (HeyGen, MIT) for title cards / screenshot-step videos.
  Telemetry turned off with `DO_NOT_TRACK=1 HYPERFRAMES_NO_TELEMETRY=1`.
- **Remotion** avoided: paid license for companies over 3 people.
- **Playwright** (not the Chrome extension) for final capture: repeatable, 1920×1080,
  runs headless. Chrome extension is for exploring and checking pages.

## Voice: Madhur "T3"
- Only Indian voices; male. Tested Madhur, Prabhat, Andrew/Brian (multilingual),
  Kokoro (hm_omega, hm_psi). The person chose Madhur confident, then lighter/younger → **T3**.
- Paid options if more human is needed: ElevenLabs (most human, voice cloning),
  Sarvam AI Bulbul (Indian), Azure styles.

## Costs
- All tools free. Voice: edge-tts free but unofficial; Azure free tier recommended for
  public videos. Kokoro free (Apache).

## Findings to fix in SMSPort itself
- smsport.in header **"Pricing" link does nothing** on desktop (href /pricing, URL stays /).
- Web Live Chat has no **Suggest reply** button (prop never rendered).
- Old docs reference "Chatbot & AI Policy Guide" may be outdated vs Managed AI/BYOK billing.

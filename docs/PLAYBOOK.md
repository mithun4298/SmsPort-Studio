# SMSPort Studio Playbook

Everything needed to repeat the docs and video work without starting from scratch.

---

## A. Public docs with a screenshot per step

**Where docs live (SehatMsg repo, `apps/smsport-web`):**

| What | Path |
|---|---|
| Guides (markdown) | `src/content/docs/<category>/<guide>.md` |
| Screenshots | `public/docs/screenshots/<NN-name>.png` → embed as `![alt](/docs/screenshots/NN-name.png)` |
| Docs menu (sidebar) | `src/lib/docs/markdown-engine.ts` → `getDocsNavigationTree()` (add one `{ title, href, active }` entry) |
| Rendered at | `https://smsport.in/docs/<category>/<guide>` |

First example: `getting-started/workspace-and-live-chat.md` (8 screenshots).

**Article format (AiSensy-style):** title, one-line intro, numbered `###` steps, each with
1–3 short instructions + one screenshot + "What to expect", then tips and "Next steps".

**Capture steps:**

1. Open the screen (Claude in Chrome, or Playwright at 1920×1080).
2. **Privacy:** use the demo workspace (fake data). If a real workspace must be used,
   paste `tools/docs-blur.js` into the page first and check every screenshot by eye:
   names, phone numbers, message text, business name, account IDs.
3. Never send, assign, resolve, create or delete anything in a customer workspace;
   only open menus and dialogs, then Cancel.
4. Save the screenshot, convert to PNG:
   `powershell -File tools/to_png.ps1 <in.jpg> <out.png>`
5. Copy PNGs to `apps/smsport-web/public/docs/screenshots/`, write the guide, add the menu entry.
6. Keep line endings as the file already has them (`markdown-engine.ts` is CRLF).

---

## B. Tutorial video (playwright-recast): the standard

Each video is a folder `videos/<name>/`:

```
videos/<name>/
├── playwright.config.mjs      # 1920×1080, video + trace on, baseURL
├── tests/<name>.spec.mjs      # the clicks; waitForTimeout() per narration line
└── narration.srt              # Hindi lines with start/end times
```

1. **Write the flow** (`tests/*.spec.mjs`). Pause after each step long enough for its line.
   SPA links: wait for the URL with `{ waitUntil: 'commit' }`, not page load.
2. **Write the narration** (`narration.srt`). Casual, confident Hindi
   ("नमस्ते दोस्तों… चलिए देखते हैं!"). English UI words stay English (Live Chat, Send).
3. `npm run record -- <name>` records `test-results/*/video.webm` + `trace.zip`.
4. `npm run render -- <name>` → `output/<name>.mp4` with:
   - Hindi voice (tools/tts_hi.py), video pauses automatically if a line runs long
   - burned-in Hindi subtitles (Nirmala UI), green click ripples, zoom while typing
5. Watch it. Typical fixes: longer pauses, shorter lines, better selectors.

**Sharper zooms:** record at higher scale (`deviceScaleFactor: 1.5`) if recast warns about upscaling.

---

## C. Screenshot-steps video (HyperFrames template)

For videos made from still screenshots (title card, slow zoom + green highlight per step):
`templates/hyperframes-steps/` — see the steps at the top of `build_composition.py`.
Example output: `output/live-chat-hyperframes-demo.mp4`.

---

## D. Voice

- **Chosen:** `hi-IN-MadhurNeural`, rate `+12%`, pitch `+3Hz` ("T3": young, confident).
  Change it only in `tools/tts_hi.py` (and `templates/hyperframes-steps/make_voice.py`).
- **Compare voices:** `npm run voice:test` → `voices/samples/compare/`.
- **Free offline alternative:** `python tools/kokoro_samples.py` (needs `models/kokoro/`).
- **Before public release:** switch to **Azure Speech free tier** (same voice, official,
  ~0.5M characters/month free). The person creates the Azure account and key; never
  commit the key (use `.env`, already git-ignored).
- edge-tts can rate-limit ("closed the connection before sending audio"): tts_hi.py retries;
  otherwise wait a minute.

---

## E. Safety rules (always)

- Customer data never appears unblurred in docs or videos.
- No actions that change a customer's data while capturing.
- No passwords or API keys typed by the assistant; the person signs in.
- Production changes (DB, deploy) only with explicit approval.

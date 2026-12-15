# Docs → video (16:9, from screenshots)

```powershell
npm run docs-video -- integrations/meta-whatsapp-cloud-api=yt-02-connect-whatsapp
npm run docs-video -- templates/create-template=yt-04-first-template campaigns/import-contacts   # batch
npm run docs-video -- <slug>=<name> --lang hi      # needs videos/<name>/narration.hi.srt (same cues as .en)
npm run docs-video -- <slug>=<name> --draft        # faster, lower quality
```

`tools/docs_video.mjs` reads the public guide `https://smsport.in/docs/<slug>`: title, intro, "What you need first",
numbered steps (HowTo data + the step's screenshot and highlight box), related guides. It writes rule-based narration
(`videos/<name>/narration.en.srt`: edit freely, only rewritten with `--refresh-text`), makes the voice (Sarvam, cached),
builds a HyperFrames composition with this folder's `docs-video.css` look, renders, adds ducked chillhop music and writes
`output/<name>.<lang>.mp4`, `.chapters.txt`, `.srt` and check frames in `output/<name>-frames/`.

A ~3.5 min episode takes about 4 minutes on this PC (most of it the HyperFrames render). Look at the check frames before
publishing: screenshots must show demo data only.

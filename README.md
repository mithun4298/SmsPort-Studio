# SMSPort Studio

One place to make **step-by-step docs screenshots** and **Hindi tutorial videos** for SMSPort, the same way every time.

- **Playbook (how to do everything):** [docs/PLAYBOOK.md](docs/PLAYBOOK.md)
- **Decisions and why:** [docs/DECISIONS.md](docs/DECISIONS.md)
- **Future plan:** [docs/PLAN.md](docs/PLAN.md)

## Folder map

| Folder | What goes here | In git? |
|---|---|---|
| `brand/` | Logo, colours, intro/outro music, fonts (**you add**) | yes |
| `references/` | Reference videos + a note on what you like (**you add**) | no (large) |
| `avatars/` | Presenter photo / avatar (optional) | yes |
| `screens/` | Screenshots used in videos | no |
| `videos/<name>/` | One folder per video: Playwright flow + Hindi narration | yes |
| `templates/` | Reusable video styles (HyperFrames "screenshot steps") | yes |
| `tools/` | Voice, record, render, blur, PNG conversion | yes |
| `voices/` | Generated voice clips and samples | no |
| `models/` | Offline voice model (Kokoro, optional) | no |
| `output/` | Finished videos | no |

## Make a video in 3 commands

```powershell
npm run record -- site-tour     # 1. Playwright clicks through the flow (video + trace)
npm run render -- site-tour     # 2. Hindi voice + subtitles + click ripples + zoom → output/site-tour.mp4
```

New video: copy `videos/site-tour/` to `videos/<new-name>/`, edit `tests/*.spec.mjs` (the clicks) and `narration.srt` (the Hindi lines). Details: [docs/PLAYBOOK.md](docs/PLAYBOOK.md).

## One-time setup on a new computer

```powershell
npm install
python -m pip install -r requirements.txt
winget install --id Gyan.FFmpeg -e
```

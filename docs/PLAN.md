# Future Plan

## Phase 1: Foundations (next)
- [ ] **Demo workspace** "SMSPort Demo Clinic" with fake contacts, chats, templates,
      campaigns, bots (needs approval of exactly what is created, then created on
      production or dev). All screenshots/videos then need no blurring.
- [ ] Brand kit in `brand/`: logo, colours, intro/outro music (royalty-free).
- [ ] Switch voice to **Azure Speech free tier** (person creates key; `.env`).
- [ ] Reference videos in `references/` + notes; match pace and look.

## Phase 2: Docs like AiSensy (~60–100 guides)
- [ ] Docs home: search box + category cards with article counts.
- [ ] Article template: subtitle, "Updated" date, numbered steps, screenshot per step,
      common problems, related articles, "Was this helpful?".
- [ ] Highlight box / arrow on the button to click in each screenshot.
- [ ] Order: Getting Started → Live Chat → Contacts → Templates → Campaigns & Drips →
      Chatbot & AI → Flows / Catalogs / Payments → Ads, Link & QR, Forms →
      AI Setup & Billing (Managed vs BYOK) → Integrations & API → Plans & Billing.
- [ ] Screenshot script (Playwright) per guide, so screens refresh when the UI changes.

## Phase 3: Video per guide
- [ ] One `videos/<name>/` per guide (flow + Hindi narration), rendered with recast.
- [ ] Intro/outro title cards (HyperFrames) + background music.
- [ ] Embed each video at the top of its guide.
- [ ] Optional: English versions (same flows, English narration).

## Phase 4: Automation
- [ ] One command to refresh all screenshots + videos after a UI release.
- [ ] Check before publishing: no customer data, no broken steps.

# SMSPort Studio — Verified Blocks Cheat Sheet

> **For AI Assistants:** Read ONLY this file instead of opening individual `.py`/`.html` blocks. Every block, aspect ratio, key schema, and visual caveat below was visually verified via HyperFrames / Playwright snapshots.

---

## 1. Native `reel-engine` Blocks (`templates/reel-engine/blocks/` — 1080×1920 Portrait Ready)

All native blocks accept optional `"mood": "night" | "sunburst" | "dark"` (scene backdrop override), `"enter": "up" | "drop" | "right" | "left" | "zoom"`, `"pad_after"`, and `"pace" | "pitch" | "loudness" | "speaker"`. Headlines support `[em:accent]`, `[red:danger]`, and `[it:Playfair Italic]`.

### Hooks (Opening Pattern Interrupts)
| Block | Visual (Verified) | Exact JSON Keys | Best For |
|---|---|---|---|
| `wa_chat_phone` | Full-height `580×1120` WhatsApp doodle UI, top kicker/time, green/white bubbles, bottom caption | `top_kicker` OR `hero_time`, `contact`, `initials`, `status`, `messages:[{from,text,time}]`, `bottom_caption` | Wabsyin hook & `3:00 AM` night contrast (`mood:"night"`) |
| `lead_drain_hook` | Ticking clock `00:05→2 HRS`, draining gauge bar, lead rows flipping `Wait→Lost ✕` | `title`, `subtitle`, `gauge_label`, `clock_steps:[3]`, `leads:[{badge,name,query,wait,lost}]` | Speed-to-lead / missed inquiries hook |
| `notif_storm` | Dark lockscreen phone (`11:42`) flooded by stacking green WhatsApp notifications | `title`, `clock`, `date`, `badge_final`, `messages:[{app,sender,text,time}]` | Overwhelmed inbox / high-volume hook |
| `pain_popups` | **DARK MOOD ONLY** (`mood:"dark"` — white headline!). Overloaded phone + red slam alerts 😩 | `title`, `face`, `owner`, `alerts:[{icon,title,sub}]`, `start_at`, `gap` | Spam block / manual chaos (`use mood:"dark"`) |
| `hook_phone` | Slim `480×950` phone with single chat + red warning box + 2 toast pills | `title`, `subtitle`, `phone_title`, `chat_msg`, `alert_title`, `alert_sub`, `toasts:[{badge,text}]` | Ban warning / missed-call alert |
| `ad_spend` | Meta Ads card: `₹15,200` counter, 5 rising bars, clicks→WhatsApp conversion row | `title`, `card_title`, `spend_label`, `spend_steps:[3]`, `bars:[5]`, `stats:[{label,val}]`, `flow` | Paid ads ROI / agency hook |
| `split_busy` | Split dashboard (`6:45 PM` clock): Owner/Sales `BUSY` vs WhatsApp unread pile + ₹ wasted | `title`, `left_title`, `right_title`, `right_tag`, `busy:[{icon,role,sub,badge}]`, `chats:[{badge,name,msg,count}]`, `drain_label`, `wasted_steps:[3]` | Staff overload vs automation |
| `myth_galat` | Giant red `GALAT.` + animated red strikethrough pill + bold rebuttal | `headline`, `strike_text`, `subtitle` | Busting a misconception fast |

### Explainers, Flows, Proof & Interrupts
| Block | Visual (Verified) | Exact JSON Keys | Best For |
|---|---|---|---|
| `kinetic_stat` | Full dark card (`mood:"dark"`), giant stat (`78%`), gradient sweep bar + caption | `tag`, `stat`, `percent`, `title` | Contrast stat interrupt beat |
| `focus_beat` | 4 full-frame styles: `statement` (74px + sweep + 3 chips), `orb` (rotating rings + bot), `proof_card`, `bulb` | `style` (`statement\|orb\|proof_card\|bulb`), `tag`, `title`, `chips:[3]`, `icon`, `label`, `value` | Wabsyin 1-beat storytelling |
| `wabsyin_scan` | `146px` AI bot + intent pill + 3 sequential checkmark data cards | `title`, `intent`, `cards:[{icon,title,value}]` | AI intent & CRM lookup |
| `drip_timeline` | Gradient trigger pill + vertical laser beams + 3 timed auto-steps (`0s`, `+2h`, `+24h`) | `title`, `trigger`, `steps:[{time,title,sub}]` | Automated follow-up sequence |
| `flow_diagram` | Stacked vertical node cards connected by animated green/blue beams | `title`, `nodes:[{icon,title,sub,highlight}]` | System architecture (`Msg→API→AI`) |
| `api_connect` | Brand card with amber `Connecting...` → emerald `Connected` badge flip | `title`, `card_title`, `pending_text`, `ready_text` | Official Meta API trust beat |
| `whatsapp_flow` | Interactive bot card with chat bubble, 3 slot buttons, finger tap ripple + green confirm | `title`, `bot_name`, `bot_badge`, `user_msg`, `slots:[3]`, `active_idx`, `confirm_title`, `confirm_sub` | Slot booking / catalogue 1-tap demo |
| `shared_inbox` | Team inbox dashboard: chat rows flipping to green `Auto-replied` + live reply box | `title`, `card_title`, `rows:[{badge,name,msg,status}]`, `auto_reply`, `chips:[2]` | Multi-agent CRM / inbox |
| `live_dashboard` | Rising progress bars + stepped counters (`1.5s`, `100%`, `+42%`) + live footer bar | `title`, `card_title`, `badge`, `metrics:[{label,steps:[3],pct,color}]`, `sync_row:{title,sub,badge}` | Results / ROI proof card |
| `list_cards` | Staggered cards (max 3) with icon, title, subtitle, `✓` or `✕` badge | `title`, `check` (bool), `items:[{icon,title,sub}]` | Benefits / mistake list |
| `pricing_compare` | 2-column side-by-side comparison (`OLD` red vs `NEW` green/blue) | `title`, `left:{badge,name,price,items:[]}`, `right:{badge,name,price,items:[]}` | Cost vs value comparison |
| `industry_grid` | Bold `2×3` tile grid with 1 highlighted gradient tile (`hot:true`) | `title`, `tiles:[{icon,label,hot}]` (up to 6) | Multi-industry proof |
| `twist_banner` | **USE WITH `mood:"sunburst"`**: full-screen rotating rays + diagonal striped ribbon | `kicker`, `word`, `subtitle` | Mid-reel pattern interrupt |
| `screen_tour` | Browser window cutting real product PNGs (`shots` relative to reel dir) + Ken Burns zoom | `title`, `window_h`, `shots:[{img,size:[w,h],url,label,click,toast,enter}]` | Real UI screenshot tour |
| `browser_clip` | Browser window playing recorded capture `.mp4` + capture `.json` zoom stops | `title`, `video`, `capture`, `from_event`, `to_event`, `url`, `focus:[{event,zoom,chip,click}]` | Recorded product walkthrough |
| `custom` / `hf_block` | Raw GSAP snippet OR embed from `templates/hf-catalog/` | `custom`: `html`, `tweens`, `sfx`; `hf_block`: `composition`, `vars` | Custom / HyperFrames embeds |

### CTAs (Closings)
| Block | Visual (Verified) | Exact JSON Keys |
|---|---|---|
| `cta_actions` | Headline + 3 giant blue pills (`Save`, `Share`, `Follow` / custom) + prompt + SMSPort logo | `top_title`, `actions:[{icon:save\|share\|follow\|go,label}]`, `title`, `website` |
| `cta_brand` | Kinetic headline + `Start Free` pill + `Following` pill + ringing bell + logo | `title`, `button`, `follow`, `website` |
| `comment_cta` | Full emerald screen + Instagram-style comment box typing keyword + DM hint + logo | `kicker`, `title`, `box_label`, `keyword`, `dm_title`, `dm_sub`, `website` |

---

## 2. Installed `hf-catalog` Blocks (`hf_block` via `templates/hf-catalog/CATALOG.md`)

> Always override `"brandLogo": "assets/logo-wide.png"`, `"appName": "SMSPort"`, and domain `"smsport.in"` inside `vars` when declared.

### Native 9:16 Portrait Compositions (Drop straight into Reels!)
| Composition | Size & Dur | Verified Visual Look | Key `vars` (partial list) |
|---|---|---|---|
| `notification-cascade` | `1080×1920`, 14s | Photorealistic wooden-desk smartphone + white glass banners stacking + dark end-card | `notifTitle`, `message1`..`message4`, `appName`, `headlineTop`, `headlineAccent`, `footerText`, `brandLogo` |
| `message-thread-reveal` | `1080×1920`, 25.8s | Dark iPhone chat typing, outgoing/incoming bubbles, link preview card, proof end-card | `contactName`, `questionMessage`, `teaserMessage`, `cardTitle`, `cardDomain`, `benefitMessage`, `brandLogo`, `ecProof`, `ecCta` |
| `ai-chat-reveal` | `1080×1920`, 15s+ | Clean light mobile UI, rising iOS keyboard, streaming AI bullet reply + end-card | `botName`, `userMessage`, `answer1`..`answer3`, `bullet1`..`bullet3`, `ecHeadline`, `ecCta`, `ecFooter`, `brandLogo` |
| `chatgpt-exchange` | `1080×1920`, 14.9s | Dark ChatGPT UI + keyboard typing + comparison table reply | `prompt`, `intro1`, `intro2`, `tableHeadUse`, `tableHeadTool`, `tableHeadWhy` |
| `claude-exchange` | `1080×1920`, 21.4s | Dark warm Claude UI + keyboard + reasoning step + detailed card | `prompt`, `thinking`, `lead`, `search`, `answer1`, `answer2` |
| `notes-reveal` | `1080×1920`, 24.9s | iOS Notes app character typing with keyboard → hand-lettered checklist end-card | `titleL1`, `titleL2`, `noteLine1`..`noteLine4` |
| `share-sheet-carousel` | `1080×1920`, 7.2s | Blurred iOS background + springing Share card preview + `Decline/Accept` | `shareTitle`, `senderName`, `itemLabel`, `stripText`, `acceptLabel`, `declineLabel` |
| `slack-notification-ad` | `1080×1920`, 12s | Midnight lockscreen (`9:41`) stacking Slack notifications | `request1Title`, `request1Text`..`request3Text` |
| `instagram-follow` | `1080×1920`, 4.5s | Dark screen + bottom follow overlay pill (`@handle` + `Following`) | *(edit HTML directly — 0 `vars`)* |
| `flowchart-vertical` | `1440×2560`, 12s | Crisp white vertical decision flowchart (`Yes / Not sure` branches) | *(edit HTML directly — 0 `vars`)* |
| `week-in-merges` | `1080×1350`, 16s | Editorial 4:5 light leaderboard showing velocity bubbles | `eyebrow`, `title`, `period`, `total`, `footer`, `source` |

### Square / Landscape / 3D (`1080×1080` or `1920×1080` — Best for 16:9 or Scaled Showcase)
- **Clean 3D & Showcases (Verified Rendering):** `app-showcase` (3 floating phones), `exploded-stack` (`title`, `layer_1..4`, `accent`), `glass-hero` (`CLARITY` 3D refraction, `headline`, `subline`), `extruded-logo` (`text`, `tagline`, `finish`), `code-3d-extrude`, `cuboid-carousel` (`cardsJson`, `heroCard`), `cosmic-orb` (`hue`, `accent`), `gallery-tunnel`, `product-turntable` (`model_url`, `product_name`, `caption`), `ui-3d-reveal`, `wireframe-portal-title` (`title`, `replacementPhrase`), `transitions-3d`.
- **Charts, Code & Proof (Verified Rendering):** `ai-answer-rank` (`1080×1080`), `bar-chart-race` (`title`, `series`), `data-chart`, `apple-money-count`, `mk-line-graph`, `mk-progress-stat`, `mk-specs-list`, `code-diff`, `code-typing`, `code-slice-hero` (`headline`, `reverseHeadline`), `liquid-glass-notification`, `liquid-glass-widgets`, `thread-message-stack`, `beat-freeze-cut`, `hw-text-cloud`, `hw-title`, `yt-comment-card`, `flowchart`, `camera-dolly-zoom`.
- **Experimental WebGPU / Runtime-Sensitive (Check before using):** `vfx-iphone-device` & `ios26-liquid-glass` (3D GLTF shell renders, inner `html-in-canvas` texture stayed black under standard headless Chromium — prefer `wa_chat_phone`, `app-showcase`, or `message-thread-reveal` for reliable phone UIs); `code-snippet-dark-2026`, `editorial-flash-overlay`, `glass-shard-title`, `orbit-card`, `carousel-circle-1`, `carousel-orbit-1`, `carousel-vision-1` require HyperFrames runtime hydration / image vars (`image1..6`).

### 35 Micro-Components (`compositions/components/*.html`)
Self-contained embeddable UI widgets:
- **Social Proof & Marketing:** `social-proof-card` (`brand, proof, cta, f1..f3`), `star-rating-fill` (`rating, starCount`), `marker-checklist-card` (`top, mid, circled, l1..3, v1..3`), `badge-pop`, `avatar-cloud`, `logo-wall`, `thread-message-stack`
- **Data & Code:** `chart-story` (`type, data, labels, unit`), `decline-chart`, `conic-progress-ring`, `animated-bar-chart`, `mk-usage-arc`, `number-wheel`, `slot-machine-roll`, `code-terminal-run`, `terminal-simulator`
- **Chat & Notes:** `chat-message`, `chat-thread`, `typing-indicator`, `notes-typing`
- **Cursors & Text:** `agent-cursor`, `cursor-annotate`, `cursor-drag-drop`, `cursor-marquee-select`, `cursor-text-select`, `cursor-zoom-follow`, `oversized-cursor`, `press-ripple`, `touch-indicator`, `sheet-spring-up`, `shared-axis-y`, `dynamic-grid`, `grid-card-assemble`, `per-word-crossfade`, `type-match-cut`, `typewriter`

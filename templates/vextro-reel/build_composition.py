"""Build a Vextro-style 9:16 (1080x1920) Hinglish Motion-UI Reel for SMSPort.

Combines:
- Sarvam AI voiceover (scenes.json from make_voice.py)
- Brand kit (brand/brand.json + PlusJakartaSans.ttf + SMSPort logos)
- CC0 Lo-Fi background music + synced Kenney UI SFX (pop, click, switch, confirm, error, ding, tick)
- Word-by-word kinetic Hinglish headlines + light-mint SaaS motion UI
"""
import html
import json
import pathlib
import shutil

ROOT = pathlib.Path(__file__).parent
STUDIO = ROOT.resolve().parents[1]
BRAND = json.loads((STUDIO / "brand" / "brand.json").read_text(encoding="utf-8"))
SRC_ASSETS = STUDIO / "videos" / "smsport-promo-9x16" / "demo" / "assets"

DEMO = ROOT / "demo"
ASSETS = DEMO / "assets"
(ASSETS / "fonts").mkdir(parents=True, exist_ok=True)
(ASSETS / "js").mkdir(parents=True, exist_ok=True)
(ASSETS / "sfx").mkdir(parents=True, exist_ok=True)
(ASSETS / "music").mkdir(parents=True, exist_ok=True)
(DEMO / "voice").mkdir(parents=True, exist_ok=True)

# Copy brand font, logos, GSAP, CC0 music & UI SFX
shutil.copy(STUDIO / BRAND["fonts"]["file"], ASSETS / "fonts" / "PlusJakartaSans.ttf")
shutil.copy(SRC_ASSETS / "logo-wide.png", ASSETS / "logo-wide.png")
shutil.copy(SRC_ASSETS / "sp-emblem.png", ASSETS / "sp-emblem.png")
shutil.copy(
    STUDIO / "node_modules" / "hyperframes" / "dist" / "vendor" / "npm" / "gsap@3.15.0" / "dist" / "gsap.min.js",
    ASSETS / "js" / "gsap.min.js",
)
music_src = STUDIO / BRAND["audio"]["music_default"]
shutil.copy(music_src, ASSETS / "music" / music_src.name)
for sfx_file in (STUDIO / BRAND["audio"]["sfx_dir"]).glob("*.mp3"):
    shutil.copy(sfx_file, ASSETS / "sfx" / sfx_file.name)

W, H = 1080, 1920
GAP = 0.14

raw_beats = json.loads((ROOT / "scenes.json").read_text(encoding="utf-8"))
beats = {}
t = 0.25
for b in raw_beats:
    shutil.copy(ROOT / b["audio"], DEMO / b["audio"])
    dur = round(b["duration"], 2)
    beats[b["id"]] = {**b, "start": round(t, 2), "end": round(t + dur, 2), "dur": dur}
    t += dur + GAP

TOTAL = round(t + 0.65, 2)

audio_html = [
    f'<audio id="bg-music" src="assets/music/{music_src.name}" data-start="0.00" '
    f'data-duration="{TOTAL:.2f}" data-volume="{BRAND["audio"]["music_volume"]}" '
    f'data-fade-in="0.3" data-fade-out="1.4" data-track-index="0"></audio>'
]

for bid, b in beats.items():
    audio_html.append(
        f'<audio id="vo-{bid}" src="{b["audio"]}" data-start="{b["start"]:.2f}" '
        f'data-duration="{b["dur"]:.2f}" data-volume="1.05" data-track-index="2"></audio>'
    )

sfx_counter = 0


def add_sfx(name: str, when: float, dur: float = 0.6, vol: float = 0.42) -> None:
    global sfx_counter
    sfx_counter += 1
    audio_html.append(
        f'<audio id="sfx-{sfx_counter}" src="assets/sfx/{name}.mp3" '
        f'data-start="{when:.2f}" data-duration="{dur:.2f}" data-volume="{vol}" data-track-index="4"></audio>'
    )


def kinetic_words(cls_prefix: str, items: list[tuple[str, str]], start_t: float, step_s: float, tweens: list[str]) -> str:
    """Build word spans with staggered GSAP reveal; items = [(word, css_class), ...]."""
    spans = []
    for idx, (word, wcls) in enumerate(items):
        wid = f"{cls_prefix}-w{idx}"
        spans.append(f'<span id="{wid}" class="kw {wcls}">{html.escape(word)}</span>')
        wt = start_t + idx * step_s
        tweens.append(
            f'tl.fromTo("#{wid}", {{opacity:0, y:16, scale:0.94}}, '
            f'{{opacity:1, y:0, scale:1, duration:0.24, ease:"power3.out"}}, {wt:.2f});'
        )
    return " ".join(spans)


tweens = []
scene_html = []

# Ambient gentle background drift + subtle concentric ring pulse
tweens.append(f'tl.fromTo("#orb-l", {{x:-60, y:-40}}, {{x:80, y:120, duration:{TOTAL:.2f}, ease:"sine.inOut"}}, 0);')
tweens.append(f'tl.fromTo("#orb-r", {{x:60, y:80}}, {{x:-80, y:-100, duration:{TOTAL:.2f}, ease:"sine.inOut"}}, 0);')
tweens.append(f'tl.fromTo("#bg-ring", {{scale:0.92, opacity:0.35}}, {{scale:1.08, opacity:0.6, duration:{TOTAL / 2:.2f}, ease:"sine.inOut"}}, 0);')
tweens.append(f'tl.to("#bg-ring", {{scale:0.92, opacity:0.35, duration:{TOTAL / 2:.2f}, ease:"sine.inOut"}}, {TOTAL / 2:.2f});')

# ------------------------------------------------------------------
# SCENE 1: HOOK (hook_1 + hook_2)
# ------------------------------------------------------------------
s1_st = beats["hook_1"]["start"]
s1_end = beats["hook_2"]["end"] + GAP
s1_dur = round(s1_end - s1_st, 2)
h2_st = beats["hook_2"]["start"]

h1_title = kinetic_words(
    "s1a",
    [("Clinic", ""), ("mein", ""), ("calls", "red"), ("miss?", "red")],
    s1_st + 0.05, 0.28, tweens,
)
h2_title = kinetic_words(
    "s1b",
    [("Aur", ""), ("staff", "em"), ("rakhna", ""), ("padega?", "")],
    h2_st + 0.05, 0.30, tweens,
)

add_sfx("pop", s1_st + 0.1)
add_sfx("error", s1_st + 1.55, dur=0.25, vol=0.45)
add_sfx("pop_soft", h2_st + 0.2)
add_sfx("pop_soft", h2_st + 0.7)

scene_html.append(f'''
  <div id="sc-hook" class="clip scene" data-start="{s1_st:.2f}" data-duration="{s1_dur:.2f}" data-track-index="1">
    <div class="head-stack">
      <div class="h-line l1">{h1_title}</div>
      <div class="h-line l2">{h2_title}</div>
    </div>
    <div class="vx-phone">
      <div class="vp-notch"></div>
      <div class="vp-bar"><span>City Care Clinic</span><b>WhatsApp</b></div>
      <div class="vp-body">
        <div class="chat-in ci1">Sir, Dr. Verma ka slot milega?</div>
        <div class="missed-banner">
          <div class="mb-ico">!</div>
          <b>14 Calls Missed Today</b>
          <span>Busy reception · Patients waiting</span>
        </div>
        <div class="toast-pile">
          <div class="tp tp1"><b>R</b> "Busy aa raha hai!"</div>
          <div class="tp tp2"><b>A</b> "Reply kab aayega?"</div>
          <div class="tp tp3"><b>S</b> "Doosre clinic jaa rahe..."</div>
        </div>
      </div>
    </div>
  </div>''')

tweens.append(f'tl.fromTo("#sc-hook", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:0.25}}, {s1_st:.2f});')
tweens.append(f'tl.fromTo("#sc-hook .vx-phone", {{opacity:0, y:45, scale:0.95}}, {{opacity:1, y:0, scale:1, duration:0.4, ease:"power3.out"}}, {s1_st + 0.15:.2f});')
tweens.append(f'tl.fromTo("#sc-hook .ci1", {{opacity:0, x:-24}}, {{opacity:1, x:0, duration:0.28}}, {s1_st + 0.6:.2f});')
tweens.append(f'tl.fromTo("#sc-hook .missed-banner", {{opacity:0, scale:0.86}}, {{opacity:1, scale:1, duration:0.32, ease:"back.out(1.7)"}}, {s1_st + 1.5:.2f});')
for k, dx in enumerate((-7, 7, -5, 5, 0)):
    tweens.append(f'tl.to("#sc-hook .missed-banner", {{x:{dx}, duration:0.06}}, {s1_st + 1.88 + k * 0.06:.2f});')
tweens.append(f'tl.fromTo("#sc-hook .tp1", {{opacity:0, x:-40}}, {{opacity:1, x:0, duration:0.28, ease:"back.out(1.5)"}}, {h2_st + 0.15:.2f});')
tweens.append(f'tl.fromTo("#sc-hook .tp2", {{opacity:0, x:40}}, {{opacity:1, x:0, duration:0.28, ease:"back.out(1.5)"}}, {h2_st + 0.65:.2f});')
tweens.append(f'tl.fromTo("#sc-hook .tp3", {{opacity:0, x:-40}}, {{opacity:1, x:0, duration:0.28, ease:"back.out(1.5)"}}, {h2_st + 1.15:.2f});')
tweens.append(f'tl.to("#sc-hook .vx-phone", {{y:-8, duration:{s1_dur - 1.2:.2f}, ease:"sine.inOut"}}, {s1_st + 1.0:.2f});')
tweens.append(f'tl.to("#sc-hook", {{opacity:0, scale:0.97, duration:0.18}}, {s1_end - 0.18:.2f});')

# ------------------------------------------------------------------
# SCENE 2: MYTH BUST ("Galat.")
# ------------------------------------------------------------------
s2_st = beats["myth"]["start"]
s2_dur = round(beats["myth"]["dur"] + GAP, 2)
s2_end = s2_st + s2_dur

myth_sub = kinetic_words(
    "s2",
    [("Problem", ""), ("staff", ""), ("ki", ""), ("nahi,", ""), ("manual", "red"), ("system", "red"), ("ki", ""), ("hai.", "")],
    s2_st + 0.75, 0.24, tweens,
)
add_sfx("swoosh_in", s2_st, dur=0.4, vol=0.45)
add_sfx("error", s2_st + 0.45, dur=0.25, vol=0.38)

scene_html.append(f'''
  <div id="sc-myth" class="clip scene center-scene" data-start="{s2_st:.2f}" data-duration="{s2_dur:.2f}" data-track-index="1">
    <div class="big-galat">Galat.</div>
    <div class="strike-pill">
      <span>Aur Staff = Zero Missed Calls</span>
      <div class="strike-bar"></div>
    </div>
    <div class="myth-sub">{myth_sub}</div>
  </div>''')

tweens.append(f'tl.fromTo("#sc-myth", {{opacity:0}}, {{opacity:1, duration:0.2}}, {s2_st:.2f});')
tweens.append(f'tl.fromTo("#sc-myth .big-galat", {{opacity:0, scale:1.3, y:-20}}, {{opacity:1, scale:1, y:0, duration:0.35, ease:"back.out(2)"}}, {s2_st + 0.05:.2f});')
tweens.append(f'tl.fromTo("#sc-myth .strike-pill", {{opacity:0, y:16}}, {{opacity:1, y:0, duration:0.25}}, {s2_st + 0.25:.2f});')
tweens.append(f'tl.fromTo("#sc-myth .strike-bar", {{scaleX:0}}, {{scaleX:1, duration:0.32, ease:"power3.out"}}, {s2_st + 0.45:.2f});')
tweens.append(f'tl.to("#sc-myth", {{opacity:0, y:-20, duration:0.18}}, {s2_end - 0.18:.2f});')

# ------------------------------------------------------------------
# SCENE 3: 3 MISTAKES (mistakes_1 + mistakes_2 + mistakes_3)
# ------------------------------------------------------------------
s3_st = beats["mistakes_1"]["start"]
s3_end = beats["mistakes_3"]["end"] + GAP
s3_dur = round(s3_end - s3_st, 2)
m2_st = beats["mistakes_2"]["start"]
m3_st = beats["mistakes_3"]["start"]

m_head = kinetic_words(
    "s3", [("Asli", ""), ("wajah:", ""), ("3", "red"), ("galtiyan", "red")],
    s3_st + 0.05, 0.24, tweens,
)
add_sfx("pop", s3_st + 1.0)
add_sfx("pop", m2_st + 0.1)
add_sfx("pop", m3_st + 0.1)

scene_html.append(f'''
  <div id="sc-mistakes" class="clip scene" data-start="{s3_st:.2f}" data-duration="{s3_dur:.2f}" data-track-index="1">
    <div class="head-stack"><div class="h-line">{m_head}</div></div>
    <div class="mistake-list">
      <div class="mk-card mk1">
        <div class="mk-ico red">📵</div>
        <div class="mk-txt"><b>01 Busy reception par calls miss</b><span>Peak hours mein patients hold par</span></div>
        <div class="mk-x">✕</div>
      </div>
      <div class="mk-card mk2">
        <div class="mk-ico red">📝</div>
        <div class="mk-txt"><b>02 Har booking ki manual confirmation</b><span>Register &amp; follow-up mein time waste</span></div>
        <div class="mk-x">✕</div>
      </div>
      <div class="mk-card mk3">
        <div class="mk-ico red">⏰</div>
        <div class="mk-txt"><b>03 Reminder na jaane se no-shows</b><span>Patients visit time bhool jaate hain</span></div>
        <div class="mk-x">✕</div>
      </div>
    </div>
  </div>''')

tweens.append(f'tl.fromTo("#sc-mistakes", {{opacity:0}}, {{opacity:1, duration:0.2}}, {s3_st:.2f});')
tweens.append(f'tl.fromTo("#sc-mistakes .mk1", {{opacity:0, y:36, scale:0.95}}, {{opacity:1, y:0, scale:1, duration:0.35, ease:"back.out(1.5)"}}, {s3_st + 0.95:.2f});')
tweens.append(f'tl.fromTo("#sc-mistakes .mk2", {{opacity:0, y:36, scale:0.95}}, {{opacity:1, y:0, scale:1, duration:0.35, ease:"back.out(1.5)"}}, {m2_st + 0.08:.2f});')
tweens.append(f'tl.fromTo("#sc-mistakes .mk3", {{opacity:0, y:36, scale:0.95}}, {{opacity:1, y:0, scale:1, duration:0.35, ease:"back.out(1.5)"}}, {m3_st + 0.08:.2f});')
tweens.append(f'tl.to("#sc-mistakes .mistake-list", {{y:-10, duration:1.8, ease:"sine.inOut"}}, {m3_st + 0.5:.2f});')
tweens.append(f'tl.to("#sc-mistakes", {{opacity:0, scale:0.97, duration:0.18}}, {s3_end - 0.18:.2f});')

# ------------------------------------------------------------------
# SCENE 4: SOLUTION ("Sahi tarika dekho.")
# ------------------------------------------------------------------
s4_st = beats["solution"]["start"]
s4_dur = round(beats["solution"]["dur"] + GAP, 2)
s4_end = s4_st + s4_dur

sol_head = kinetic_words(
    "s4", [("Sahi", "em"), ("tarika", ""), ("dekho.", "")],
    s4_st + 0.05, 0.25, tweens,
)
add_sfx("swoosh_in", s4_st, dur=0.4, vol=0.4)
add_sfx("switch", s4_st + 1.45, dur=0.55, vol=0.45)

scene_html.append(f'''
  <div id="sc-solution" class="clip scene" data-start="{s4_st:.2f}" data-duration="{s4_dur:.2f}" data-track-index="1">
    <div class="head-stack"><div class="h-line">{sol_head}</div></div>
    <div class="sol-card">
      <img class="sol-logo" src="assets/logo-wide.png" alt="SMSPort" />
      <h2>Official WhatsApp Business API</h2>
      <div class="status-flip">
        <span class="sf sf-pending">● Connecting...</span>
        <span class="sf sf-ok">✓ Connected · Meta Approved</span>
      </div>
    </div>
  </div>''')

tweens.append(f'tl.fromTo("#sc-solution", {{opacity:0, x:50}}, {{opacity:1, x:0, duration:0.26, ease:"power3.out"}}, {s4_st:.2f});')
tweens.append(f'tl.fromTo("#sc-solution .sol-card", {{opacity:0, y:34, scale:0.94}}, {{opacity:1, y:0, scale:1, duration:0.4, ease:"back.out(1.5)"}}, {s4_st + 0.3:.2f});')
tweens.append(f'tl.to("#sc-solution .sf-pending", {{opacity:0, duration:0.15}}, {s4_st + 1.45:.2f});')
tweens.append(f'tl.fromTo("#sc-solution .sf-ok", {{opacity:0, scale:0.86}}, {{opacity:1, scale:1, duration:0.3, ease:"back.out(1.8)"}}, {s4_st + 1.55:.2f});')
tweens.append(f'tl.to("#sc-solution .sol-card", {{y:-12, scale:1.02, duration:{s4_dur - 2.1:.2f}, ease:"sine.inOut"}}, {s4_st + 1.9:.2f});')
tweens.append(f'tl.to("#sc-solution", {{opacity:0, scale:0.97, duration:0.18}}, {s4_end - 0.18:.2f});')

# ------------------------------------------------------------------
# SCENE 5: BOT FLOW (Interactive WhatsApp + Click + Confirm)
# ------------------------------------------------------------------
s5_st = beats["bot_flow"]["start"]
s5_dur = round(beats["bot_flow"]["dur"] + GAP, 2)
s5_end = s5_st + s5_dur

bot_head = kinetic_words(
    "s5", [("1-Tap", "em"), ("Auto", "em"), ("Booking", "")],
    s5_st + 0.05, 0.24, tweens,
)
add_sfx("pop_soft", s5_st + 0.45)
add_sfx("click", s5_st + 1.95, dur=0.15, vol=0.55)
add_sfx("confirm", s5_st + 2.55, dur=0.56, vol=0.45)

scene_html.append(f'''
  <div id="sc-bot" class="clip scene" data-start="{s5_st:.2f}" data-duration="{s5_dur:.2f}" data-track-index="1">
    <div class="head-stack"><div class="h-line">{bot_head}</div></div>
    <div class="bot-card">
      <div class="bc-head"><span>🏥 City Care Clinic</span><em>Bot Active</em></div>
      <div class="bc-msg user">Hi, Dr. Verma se appointment chahiye</div>
      <div class="bc-slots">
        <div class="bs">11:00 AM</div>
        <div class="bs target">5:30 PM</div>
        <div class="bs">7:00 PM</div>
      </div>
      <div class="bc-confirm">
        <b>✅ Token #APT-204 Confirmed!</b>
        <span>Dr. Verma · Today 5:30 PM · Auto-Reminder ON</span>
      </div>
      <div class="vx-cursor" id="vx-cur">👆</div>
      <div class="vx-ripple" id="vx-rip"></div>
    </div>
  </div>''')

tweens.append(f'tl.fromTo("#sc-bot", {{opacity:0}}, {{opacity:1, duration:0.2}}, {s5_st:.2f});')
tweens.append(f'tl.fromTo("#sc-bot .bot-card", {{opacity:0, y:34, scale:0.96}}, {{opacity:1, y:0, scale:1, duration:0.35}}, {s5_st + 0.15:.2f});')
tweens.append(f'tl.fromTo("#sc-bot .bc-msg", {{opacity:0, x:24}}, {{opacity:1, x:0, duration:0.28}}, {s5_st + 0.45:.2f});')
tweens.append(f'tl.fromTo("#sc-bot .bc-slots", {{opacity:0, y:18}}, {{opacity:1, y:0, duration:0.3}}, {s5_st + 0.95:.2f});')
tweens.append(f'tl.fromTo("#vx-cur", {{opacity:0, x:140, y:90}}, {{opacity:1, x:0, y:0, duration:0.45, ease:"power2.out"}}, {s5_st + 1.45:.2f});')
tweens.append(f'tl.to("#vx-cur", {{scale:0.82, duration:0.1}}, {s5_st + 1.95:.2f});')
tweens.append(f'tl.to("#sc-bot .bs.target", {{scale:1.08, duration:0.18, ease:"back.out(2)"}}, {s5_st + 1.97:.2f});')
tweens.append(f'tl.fromTo("#vx-rip", {{opacity:0.9, scale:0.2}}, {{opacity:0, scale:2.4, duration:0.45}}, {s5_st + 1.97:.2f});')
tweens.append(f'tl.to("#vx-cur", {{opacity:0, duration:0.18}}, {s5_st + 2.3:.2f});')
tweens.append(f'tl.fromTo("#sc-bot .bc-confirm", {{opacity:0, y:24, scale:0.94}}, {{opacity:1, y:0, scale:1, duration:0.36, ease:"back.out(1.6)"}}, {s5_st + 2.5:.2f});')
tweens.append(f'tl.to("#sc-bot .bot-card", {{y:-10, duration:{s5_dur - 2.9:.2f}, ease:"sine.inOut"}}, {s5_st + 2.7:.2f});')
tweens.append(f'tl.to("#sc-bot", {{opacity:0, scale:0.97, duration:0.18}}, {s5_end - 0.18:.2f});')

# ------------------------------------------------------------------
# SCENE 6: LIVE REPORT ON SMSPORT (Counters + Bars)
# ------------------------------------------------------------------
s6_st = beats["live_report"]["start"]
s6_dur = round(beats["live_report"]["dur"] + GAP, 2)
s6_end = s6_st + s6_dur

rep_head = kinetic_words(
    "s6", [("Live", "em"), ("on", ""), ("SMSPort", "em"), ("Dashboard", "")],
    s6_st + 0.05, 0.25, tweens,
)
add_sfx("tick", s6_st + 0.75, dur=0.15, vol=0.4)
add_sfx("tick", s6_st + 1.3, dur=0.15, vol=0.4)
add_sfx("ding", s6_st + 2.1, dur=0.6, vol=0.35)

scene_html.append(f'''
  <div id="sc-report" class="clip scene" data-start="{s6_st:.2f}" data-duration="{s6_dur:.2f}" data-track-index="1">
    <div class="head-stack"><div class="h-line">{rep_head}</div></div>
    <div class="rep-card">
      <div class="rc-top"><span>Today's Clinic Report</span><em>Live Sync</em></div>
      <div class="rc-metric">
        <div class="rc-lbl"><span>Booked via Bot</span><b class="cnt-box"><i class="cn c1a">0</i><i class="cn c1b">24</i><i class="cn c1c">48</i></b></div>
        <div class="rc-track"><div class="rc-fill rf1"></div></div>
      </div>
      <div class="rc-metric">
        <div class="rc-lbl"><span>Auto Confirmed</span><b class="cnt-box"><i class="cn c2a">0</i><i class="cn c2b">22</i><i class="cn c2c">46</i></b></div>
        <div class="rc-track"><div class="rc-fill rf2"></div></div>
      </div>
      <div class="rc-metric">
        <div class="rc-lbl"><span>Reminders Sent</span><b class="cnt-box"><i class="cn c3a">0</i><i class="cn c3b">22</i><i class="cn c3c">46</i></b></div>
        <div class="rc-track"><div class="rc-fill rf3 blue"></div></div>
      </div>
      <div class="rc-sync-row">
        <div><b>Rahul Mehta</b><span>Dr. Verma · 5:30 PM</span></div>
        <em>✓ Bot Confirmed</em>
      </div>
    </div>
  </div>''')

tweens.append(f'tl.fromTo("#sc-report", {{opacity:0, x:50}}, {{opacity:1, x:0, duration:0.25}}, {s6_st:.2f});')
tweens.append(f'tl.fromTo("#sc-report .rep-card", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:0.35}}, {s6_st + 0.2:.2f});')
tweens.append(f'tl.fromTo("#sc-report .rf1", {{width:"0%"}}, {{width:"96%", duration:0.8, ease:"power2.out"}}, {s6_st + 0.6:.2f});')
tweens.append(f'tl.fromTo("#sc-report .rf2", {{width:"0%"}}, {{width:"92%", duration:0.8, ease:"power2.out"}}, {s6_st + 1.0:.2f});')
tweens.append(f'tl.fromTo("#sc-report .rf3", {{width:"0%"}}, {{width:"92%", duration:0.8, ease:"power2.out"}}, {s6_st + 1.4:.2f});')
for idx_k, off_k in ((1, 0.6), (2, 1.0), (3, 1.4)):
    tweens.append(f'tl.to("#sc-report .c{idx_k}a", {{opacity:0, duration:0.05}}, {s6_st + off_k + 0.2:.2f});')
    tweens.append(f'tl.fromTo("#sc-report .c{idx_k}b", {{opacity:0}}, {{opacity:1, duration:0.05}}, {s6_st + off_k + 0.22:.2f});')
    tweens.append(f'tl.to("#sc-report .c{idx_k}b", {{opacity:0, duration:0.05}}, {s6_st + off_k + 0.55:.2f});')
    tweens.append(f'tl.fromTo("#sc-report .c{idx_k}c", {{opacity:0, scale:1.18}}, {{opacity:1, scale:1, duration:0.2, ease:"back.out(1.8)"}}, {s6_st + off_k + 0.57:.2f});')
tweens.append(f'tl.fromTo("#sc-report .rc-sync-row", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:0.35, ease:"back.out(1.6)"}}, {s6_st + 2.0:.2f});')
tweens.append(f'tl.to("#sc-report .rep-card", {{y:-10, duration:{s6_dur - 2.4:.2f}, ease:"sine.inOut"}}, {s6_st + 2.2:.2f});')
tweens.append(f'tl.to("#sc-report", {{opacity:0, scale:0.97, duration:0.18}}, {s6_end - 0.18:.2f});')

# ------------------------------------------------------------------
# SCENE 7: SIMPLE RULE
# ------------------------------------------------------------------
s7_st = beats["rule"]["start"]
s7_dur = round(beats["rule"]["dur"] + GAP, 2)
s7_end = s7_st + s7_dur

rule_head = kinetic_words("s7", [("Simple", ""), ("rule.", "em")], s7_st + 0.05, 0.24, tweens)
add_sfx("pop_soft", s7_st + 0.65)
add_sfx("pop_soft", s7_st + 1.35)
add_sfx("pop_soft", s7_st + 2.05)

scene_html.append(f'''
  <div id="sc-rule" class="clip scene" data-start="{s7_st:.2f}" data-duration="{s7_dur:.2f}" data-track-index="1">
    <div class="head-stack"><div class="h-line">{rule_head}</div></div>
    <div class="rule-stack">
      <div class="rl r1"><span>✓</span> Official WhatsApp Bot</div>
      <div class="rl-plus p1">+</div>
      <div class="rl r2"><span>✓</span> 1-Tap Slot Booking</div>
      <div class="rl-plus p2">+</div>
      <div class="rl r3"><span>✓</span> Auto Reminders</div>
    </div>
  </div>''')

tweens.append(f'tl.fromTo("#sc-rule", {{opacity:0}}, {{opacity:1, duration:0.2}}, {s7_st:.2f});')
tweens.append(f'tl.fromTo("#sc-rule .r1", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.3, ease:"back.out(1.5)"}}, {s7_st + 0.6:.2f});')
tweens.append(f'tl.fromTo("#sc-rule .p1", {{opacity:0}}, {{opacity:1, duration:0.2}}, {s7_st + 1.15:.2f});')
tweens.append(f'tl.fromTo("#sc-rule .r2", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.3, ease:"back.out(1.5)"}}, {s7_st + 1.3:.2f});')
tweens.append(f'tl.fromTo("#sc-rule .p2", {{opacity:0}}, {{opacity:1, duration:0.2}}, {s7_st + 1.85:.2f});')
tweens.append(f'tl.fromTo("#sc-rule .r3", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.3, ease:"back.out(1.5)"}}, {s7_st + 2.0:.2f});')
tweens.append(f'tl.to("#sc-rule", {{opacity:0, scale:0.97, duration:0.18}}, {s7_end - 0.18:.2f});')

# ------------------------------------------------------------------
# SCENE 8: MINIMAL VEXTRO-STYLE CTA END CARD
# ------------------------------------------------------------------
s8_st = beats["cta"]["start"]
s8_dur = round(TOTAL - s8_st, 2)

cta_head = kinetic_words(
    "s8", [("Clinic", ""), ("chalana", ""), ("ab", ""), ("smart", "em"), ("hai.", "em")],
    s8_st + 0.05, 0.25, tweens,
)
add_sfx("click", s8_st + 1.75, dur=0.15, vol=0.5)
add_sfx("ding", s8_st + 2.15, dur=0.65, vol=0.4)

scene_html.append(f'''
  <div id="sc-cta" class="clip scene center-scene" data-start="{s8_st:.2f}" data-duration="{s8_dur:.2f}" data-track-index="1">
    <div class="head-stack"><div class="h-line">{cta_head}</div></div>
    <div class="cta-pills">
      <div class="cp-btn cp1">Start Free Today →</div>
      <div class="cp-row">
        <div class="cp-btn cp2 active">✓ Following</div>
        <div class="cp-bell">🔔</div>
      </div>
    </div>
    <div class="cta-brand">
      <img src="assets/logo-wide.png" alt="SMSPort" />
      <span>{BRAND["website"]}</span>
    </div>
  </div>''')

tweens.append(f'tl.fromTo("#sc-cta", {{opacity:0}}, {{opacity:1, duration:0.25}}, {s8_st:.2f});')
tweens.append(f'tl.fromTo("#sc-cta .cp1", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.32}}, {s8_st + 0.9:.2f});')
tweens.append(f'tl.to("#sc-cta .cp1", {{scale:1.05, duration:0.45, ease:"sine.inOut"}}, {s8_st + 2.8:.2f});')
tweens.append(f'tl.to("#sc-cta .cp1", {{scale:1.0, duration:0.45, ease:"sine.inOut"}}, {s8_st + 3.25:.2f});')
tweens.append(f'tl.fromTo("#sc-cta .cp2", {{opacity:0, scale:0.88}}, {{opacity:1, scale:1, duration:0.32, ease:"back.out(1.8)"}}, {s8_st + 1.65:.2f});')
tweens.append(f'tl.fromTo("#sc-cta .cp-bell", {{opacity:0, scale:0.5, rotation:-18}}, {{opacity:1, scale:1, rotation:0, duration:0.35, ease:"back.out(2)"}}, {s8_st + 2.1:.2f});')
tweens.append(f'tl.to("#sc-cta .cp-bell", {{rotation:14, duration:0.15}}, {s8_st + 2.55:.2f});')
tweens.append(f'tl.to("#sc-cta .cp-bell", {{rotation:-10, duration:0.15}}, {s8_st + 2.7:.2f});')
tweens.append(f'tl.to("#sc-cta .cp-bell", {{rotation:0, duration:0.15}}, {s8_st + 2.85:.2f});')
tweens.append(f'tl.fromTo("#sc-cta .cta-brand", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.4}}, {s8_st + 2.4:.2f});')

C = BRAND["colors"]

page = f'''<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="assets/js/gsap.min.js"></script>
    <style>
      @font-face {{
        font-family:"Plus Jakarta Sans";
        src:url("assets/fonts/PlusJakartaSans.ttf") format("truetype");
        font-weight:100 900;
      }}
      :root {{
        --bg:{C["bg_light"]};
        --mint:{C["bg_mint"]};
        --ink:{C["ink"]};
        --muted:{C["muted"]};
        --em:{C["emerald_dark"]};
        --emerald:{C["emerald"]};
        --blue:{C["blue"]};
        --red:{C["red"]};
        --font:"Plus Jakarta Sans","Segoe UI",sans-serif;
      }}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{
        width:{W}px; height:{H}px; overflow:hidden;
        background:linear-gradient(175deg, var(--mint) 0%, #ffffff 48%, #f1f5f9 100%);
        font-family:var(--font); color:var(--ink);
      }}
      #root {{ width:100%; height:100%; position:relative; overflow:hidden; }}

      .orb {{ position:absolute; border-radius:999px; filter:blur(110px); opacity:0.45; pointer-events:none; }}
      #orb-l {{ width:640px; height:640px; left:-180px; top:-120px; background:#a7f3d0; }}
      #orb-r {{ width:640px; height:640px; right:-180px; bottom:100px; background:#bae6fd; }}
      .bg-ring {{
        position:absolute; left:90px; top:510px; width:900px; height:900px; border-radius:50%;
        border:2px solid rgba(16,185,129,0.12); box-shadow:0 0 0 110px rgba(16,185,129,0.04);
        pointer-events:none;
      }}

      /* Minimal Vextro-style top brand pill */
      .series-pill {{
        position:absolute; top:76px; left:0; right:0; width:fit-content; margin:0 auto;
        background:#fff; padding:12px 28px; border-radius:99px; z-index:30;
        display:flex; align-items:center; justify-content:center;
        box-shadow:0 10px 28px rgba(15,23,42,0.08); border:1px solid rgba(15,23,42,0.06);
      }}
      .series-pill img {{ height:38px; display:block; }}

      .clip {{ position:absolute; inset:0; }}
      .scene {{
        padding:168px 56px 120px 56px; display:flex; flex-direction:column;
        align-items:center; justify-content:center;
      }}
      .scene.center-scene {{ padding-top:160px; }}

      /* Kinetic Headlines */
      .head-stack {{ text-align:center; margin-bottom:38px; }}
      .h-line {{ font-size:66px; font-weight:800; line-height:1.18; letter-spacing:-0.025em; }}
      .h-line.l2 {{ margin-top:12px; font-size:52px; font-weight:700; color:var(--muted); }}
      .kw {{ display:inline-block; }}
      .kw.red {{ color:var(--red); }}
      .kw.em {{ color:var(--em); }}

      /* Scene 1 Phone */
      .vx-phone {{
        width:760px; flex:1; max-height:1120px; background:#fff; border-radius:58px;
        border:14px solid #0f172a; box-shadow:0 36px 80px rgba(15,23,42,0.16);
        overflow:hidden; display:flex; flex-direction:column;
      }}
      .vp-notch {{ width:210px; height:28px; background:#0f172a; border-radius:0 0 18px 18px; margin:0 auto; }}
      .vp-bar {{
        padding:22px 30px; display:flex; justify-content:space-between; align-items:center;
        border-bottom:1px solid #f1f5f9; font-size:28px; font-weight:700;
      }}
      .vp-bar b {{ color:var(--em); font-size:24px; }}
      .vp-body {{ padding:32px; background:#f8fafc; flex:1; display:flex; flex-direction:column; gap:24px; }}
      .chat-in {{
        align-self:flex-start; background:#fff; padding:22px 26px; border-radius:22px;
        font-size:30px; font-weight:600; box-shadow:0 6px 18px rgba(15,23,42,0.06);
      }}
      .missed-banner {{
        background:#fff; border:2px solid #fecaca; border-radius:28px; padding:34px; text-align:center;
        box-shadow:0 16px 36px rgba(239,68,68,0.12);
      }}
      .mb-ico {{
        width:76px; height:76px; border-radius:50%; background:var(--red); color:#fff;
        font-size:44px; font-weight:800; display:flex; align-items:center; justify-content:center;
        margin:0 auto 16px auto;
      }}
      .missed-banner b {{ display:block; font-size:38px; color:var(--ink); margin-bottom:6px; }}
      .missed-banner span {{ font-size:24px; color:var(--muted); }}
      .toast-pile {{ display:flex; flex-direction:column; gap:16px; margin-top:8px; }}
      .tp {{
        background:#fff; padding:20px 24px; border-radius:20px; font-size:26px; font-weight:600;
        display:flex; align-items:center; gap:14px; box-shadow:0 8px 20px rgba(15,23,42,0.06);
      }}
      .tp b {{
        width:42px; height:42px; border-radius:50%; background:#fee2e2; color:var(--red);
        display:flex; align-items:center; justify-content:center; font-size:22px; flex-shrink:0;
      }}

      /* Scene 2: Galat */
      .big-galat {{ font-size:132px; font-weight:800; color:var(--red); letter-spacing:-0.03em; margin-bottom:26px; }}
      .strike-pill {{
        position:relative; background:#fff; padding:22px 38px; border-radius:22px;
        font-size:34px; font-weight:700; color:var(--muted);
        box-shadow:0 16px 40px rgba(15,23,42,0.08); margin-bottom:44px;
      }}
      .strike-bar {{
        position:absolute; left:24px; right:24px; top:50%; height:6px;
        background:var(--red); border-radius:99px; transform-origin:left center;
      }}
      .myth-sub {{ font-size:58px; font-weight:800; text-align:center; line-height:1.25; max-width:900px; }}

      /* Scene 3: Mistakes */
      .mistake-list {{ width:100%; display:flex; flex-direction:column; gap:26px; margin-top:24px; }}
      .mk-card {{
        background:#fff; padding:34px 30px; border-radius:30px; display:flex; align-items:center;
        gap:24px; box-shadow:0 20px 44px rgba(15,23,42,0.08); border:1px solid #f1f5f9;
      }}
      .mk-ico {{
        width:86px; height:86px; border-radius:24px; background:#fef2f2;
        display:flex; align-items:center; justify-content:center; font-size:44px; flex-shrink:0;
      }}
      .mk-txt {{ flex:1; }}
      .mk-txt b {{ display:block; font-size:32px; margin-bottom:6px; }}
      .mk-txt span {{ font-size:24px; color:var(--muted); }}
      .mk-x {{
        width:46px; height:46px; border-radius:50%; background:#fee2e2; color:var(--red);
        display:flex; align-items:center; justify-content:center; font-size:24px; font-weight:800;
      }}

      /* Step track (Vextro style) */
      .step-track {{
        display:flex; gap:18px; margin-bottom:42px; align-items:center;
      }}
      .st-dot {{
        background:#fff; padding:12px 24px; border-radius:99px; font-size:22px; font-weight:700;
        color:var(--muted); border:2px solid #e2e8f0;
      }}
      .st-dot.active {{ border-color:var(--emerald); color:var(--em); background:#ecfdf5; }}
      .st-dot.done {{ background:var(--emerald); color:#fff; border-color:var(--emerald); }}

      /* Scene 4: Solution */
      .sol-card {{
        width:100%; background:#fff; border-radius:36px; padding:64px 44px; text-align:center;
        box-shadow:0 28px 68px rgba(15,23,42,0.1); border:1px solid #e2e8f0;
      }}
      .sol-logo {{ width:420px; margin:0 auto 30px auto; display:block; }}
      .sol-card h2 {{ font-size:44px; font-weight:800; margin-bottom:34px; }}
      .status-flip {{ position:relative; height:76px; display:flex; justify-content:center; align-items:center; }}
      .sf {{
        position:absolute; padding:18px 34px; border-radius:99px; font-size:30px; font-weight:700;
      }}
      .sf-pending {{ background:#fef3c7; color:#b45309; }}
      .sf-ok {{ background:#dcfce7; color:var(--em); border:2px solid #86efac; }}

      /* Scene 5: Bot Card */
      .bot-card {{
        width:100%; background:#fff; border-radius:36px; padding:38px; position:relative;
        box-shadow:0 28px 68px rgba(15,23,42,0.1); border:1px solid #e2e8f0;
        display:flex; flex-direction:column; gap:24px;
      }}
      .bc-head {{
        display:flex; justify-content:space-between; align-items:center;
        padding-bottom:20px; border-bottom:2px solid #f1f5f9; font-size:32px; font-weight:800;
      }}
      .bc-head em {{
        font-style:normal; background:#dcfce7; color:var(--em); padding:8px 20px;
        border-radius:99px; font-size:22px;
      }}
      .bc-msg.user {{
        align-self:flex-end; background:#dcfce7; padding:22px 28px; border-radius:24px;
        font-size:30px; font-weight:700; max-width:86%;
      }}
      .bc-slots {{ display:flex; gap:16px; }}
      .bs {{
        flex:1; background:#f8fafc; border:2px solid #cbd5e1; border-radius:20px;
        padding:24px 10px; text-align:center; font-size:30px; font-weight:700;
      }}
      .bs.target {{ background:var(--emerald); color:#fff; border-color:var(--em); }}
      .bc-confirm {{
        background:#ecfdf5; border:2px solid var(--emerald); border-radius:24px; padding:26px 28px;
      }}
      .bc-confirm b {{ display:block; font-size:32px; color:var(--em); margin-bottom:6px; }}
      .bc-confirm span {{ font-size:24px; color:var(--ink); font-weight:600; }}
      .vx-cursor {{ position:absolute; left:445px; top:305px; font-size:66px; z-index:10; }}
      .vx-ripple {{
        position:absolute; left:442px; top:300px; width:64px; height:64px;
        border-radius:50%; border:5px solid var(--emerald); background:rgba(16,185,129,0.28);
      }}

      /* Scene 6: Live Report */
      .rep-card {{
        width:100%; background:#fff; border-radius:36px; padding:42px;
        box-shadow:0 28px 68px rgba(15,23,42,0.1); border:1px solid #e2e8f0;
        display:flex; flex-direction:column; gap:26px;
      }}
      .rc-top {{ display:flex; justify-content:space-between; align-items:center; font-size:32px; font-weight:800; }}
      .rc-top em {{
        font-style:normal; background:#ecfdf5; color:var(--em); padding:8px 18px;
        border-radius:99px; font-size:22px;
      }}
      .rc-lbl {{ display:flex; justify-content:space-between; align-items:center; font-size:28px; font-weight:700; margin-bottom:10px; }}
      .cnt-box {{ position:relative; width:80px; height:44px; display:inline-block; text-align:right; }}
      .cn {{ position:absolute; right:0; top:0; font-style:normal; font-size:38px; color:var(--ink); }}
      .c1b, .c1c, .c2b, .c2c, .c3b, .c3c {{ opacity:0; }}
      .rc-track {{ width:100%; height:22px; background:#f1f5f9; border-radius:99px; overflow:hidden; }}
      .rc-fill {{ height:100%; background:var(--emerald); border-radius:99px; }}
      .rc-fill.blue {{ background:var(--blue); }}
      .rc-sync-row {{
        margin-top:8px; background:#f0fdf4; border:2px solid #86efac; border-radius:22px;
        padding:22px 26px; display:flex; justify-content:space-between; align-items:center;
      }}
      .rc-sync-row b {{ display:block; font-size:30px; }}
      .rc-sync-row span {{ font-size:22px; color:var(--muted); }}
      .rc-sync-row em {{
        font-style:normal; background:var(--em); color:#fff; padding:10px 18px;
        border-radius:99px; font-size:22px; font-weight:700;
      }}

      /* Scene 7: Simple Rule */
      .rule-stack {{ width:100%; display:flex; flex-direction:column; align-items:center; gap:14px; margin-top:20px; }}
      .rl {{
        width:100%; background:#fff; padding:32px 34px; border-radius:28px; font-size:36px; font-weight:700;
        display:flex; align-items:center; gap:22px; box-shadow:0 18px 42px rgba(15,23,42,0.08);
      }}
      .rl span {{
        width:56px; height:56px; border-radius:50%; background:var(--emerald); color:#fff;
        display:flex; align-items:center; justify-content:center; font-size:30px; flex-shrink:0;
      }}
      .rl-plus {{ font-size:40px; font-weight:800; color:var(--muted); }}

      /* Scene 8: Minimal CTA */
      .cta-pills {{ display:flex; flex-direction:column; align-items:center; gap:24px; margin-top:16px; }}
      .cp-row {{ display:flex; align-items:center; gap:16px; }}
      .cp-btn {{
        background:#fff; padding:24px 44px; border-radius:99px; font-size:34px; font-weight:700;
        box-shadow:0 16px 38px rgba(15,23,42,0.08); border:2px solid #e2e8f0;
      }}
      .cp-btn.active {{ background:#ecfdf5; border-color:var(--emerald); color:var(--em); }}
      .cp-bell {{
        width:84px; height:84px; border-radius:50%; background:#0f172a; color:#fff;
        display:flex; align-items:center; justify-content:center; font-size:38px;
        box-shadow:0 16px 36px rgba(15,23,42,0.2);
      }}
      .cta-brand {{ margin-top:52px; text-align:center; }}
      .cta-brand img {{ width:340px; display:block; margin:0 auto 14px auto; }}
      .cta-brand span {{ font-size:30px; font-weight:700; color:var(--muted); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}" data-fps="30">
      <div class="orb" id="orb-l"></div>
      <div class="orb" id="orb-r"></div>
      <div class="bg-ring" id="bg-ring"></div>
      <div class="series-pill"><img src="assets/logo-wide.png" alt="SMSPort" /></div>
      {"".join(scene_html)}
      {"".join(audio_html)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {chr(10).join("      " + x for x in tweens)}
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
'''

(DEMO / "index.html").write_text(page, encoding="utf-8")
print(f"Built Vextro-style 9:16 reel: {TOTAL}s, {sfx_counter} SFX cues -> {DEMO / 'index.html'}")

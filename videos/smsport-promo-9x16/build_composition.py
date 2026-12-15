"""Build a stylish, fast-paced 9:16 (1080x1920) SMSPort Marketing Reel in Hindi.

Features:
- Zero slide-deck chrome (no top progress bar, no 01/10 step counter)
- Multi-pose Aarohi presenter cutouts (confident, pointing, pointing-flipped, OK, ambassador)
- Kinetic Reels-style 2-part pop captions synced via edge-tts WordBoundary timings
- Whip-slide / scale-punch transitions + dynamic dark/light contrast scenes
- Continuous upbeat background beat (bg-beat.mp3) under Hindi voiceover
"""
import html
import json
import pathlib
import shutil

ROOT = pathlib.Path(__file__).parent
DEMO = ROOT / "demo"
(DEMO / "voice").mkdir(parents=True, exist_ok=True)

W, H = 1080, 1920
GAP = 0.08  # snappy Reels cut pacing

scenes = json.loads((ROOT / "scenes.json").read_text(encoding="utf-8"))
for s in scenes:
    shutil.copy(ROOT / s["audio"], DEMO / s["audio"])

timeline_scenes = []
t = 0.15
for idx, s in enumerate(scenes):
    dur = round(s["duration"] + GAP, 2)
    timeline_scenes.append({**s, "idx": idx + 1, "start": round(t, 2), "dur": dur})
    t += dur

TOTAL = round(t + 0.35, 2)

audio_html = [
    f'<audio id="bg-music" src="assets/bg-beat.mp3" data-start="0.00" '
    f'data-duration="{TOTAL:.2f}" data-volume="0.18" data-fade-in="0.3" '
    f'data-fade-out="1.2" data-track-index="0"></audio>'
]
caption_html = []
scene_html = []
tweens = []

# Dynamic floating background glows across the entire reel
tweens.append(f'tl.fromTo("#glow-a", {{x:-120, y:-80, scale:0.9}}, {{x:160, y:260, scale:1.25, duration:{TOTAL:.2f}, ease:"sine.inOut"}}, 0);')
tweens.append(f'tl.fromTo("#glow-b", {{x:140, y:180, scale:1.1}}, {{x:-150, y:-180, scale:0.85, duration:{TOTAL:.2f}, ease:"sine.inOut"}}, 0);')

for i, s in enumerate(timeline_scenes):
    sid = s["id"]
    st = s["start"]
    dur = s["dur"]
    end = st + dur

    audio_html.append(
        f'<audio id="vo-{sid}" src="{s["audio"]}" data-start="{st:.2f}" '
        f'data-duration="{s["duration"]:.2f}" data-volume="1.05" data-track-index="2"></audio>'
    )

    # Kinetic 2-part Reels pop captions synced to WordBoundary midpoint
    words = s.get("words", [])
    mid_offset = words[len(words) // 2]["start"] if len(words) >= 4 else s["duration"] * 0.48
    mid_offset = max(0.9, min(mid_offset, dur - 0.9))
    c1_text, c2_text = s["chunks"][0], s["chunks"][1]

    caption_html.append(
        f'<div id="cap-{sid}-1" class="clip kcap-wrap" data-start="{st:.2f}" '
        f'data-duration="{mid_offset:.2f}" data-track-index="3">'
        f'<div class="kcap">{html.escape(c1_text)}</div></div>'
    )
    caption_html.append(
        f'<div id="cap-{sid}-2" class="clip kcap-wrap" data-start="{st + mid_offset:.2f}" '
        f'data-duration="{dur - mid_offset:.2f}" data-track-index="3">'
        f'<div class="kcap accent">{html.escape(c2_text)}</div></div>'
    )
    tweens.append(f'tl.fromTo("#cap-{sid}-1 .kcap", {{opacity:0, scale:0.78, y:22}}, {{opacity:1, scale:1, y:0, duration:0.22, ease:"back.out(2.2)"}}, {st:.2f});')
    tweens.append(f'tl.fromTo("#cap-{sid}-2 .kcap", {{opacity:0, scale:0.78, y:22}}, {{opacity:1, scale:1, y:0, duration:0.22, ease:"back.out(2.2)"}}, {st + mid_offset:.2f});')

    # Snappy Reel scene transition (alternating zoom punch & whip-slide)
    if i % 2 == 0:
        tweens.append(f'tl.fromTo("#sc-{sid}", {{opacity:0, scale:1.06}}, {{opacity:1, scale:1, duration:0.26, ease:"power3.out"}}, {st:.2f});')
    else:
        tweens.append(f'tl.fromTo("#sc-{sid}", {{opacity:0, x:90}}, {{opacity:1, x:0, duration:0.26, ease:"power3.out"}}, {st:.2f});')
    tweens.append(f'tl.to("#sc-{sid}", {{opacity:0, scale:0.97, duration:0.16, ease:"power2.in"}}, {end - 0.17:.2f});')

    dark_cls = "dark" if sid in ("hook", "bulk", "chatbot", "integrations", "cta") else "light"

    if sid == "hook":
        body = '''
      <div class="hook-kicker">WAIT — BUSINESS OWNERS! 👇</div>
      <div class="kinetic-title">CUSTOMERS से जुड़ना<br/><span class="neon">मुश्किल</span> लग रहा है?</div>
      <div class="float-q fq1"><span>?</span> Connect कैसे रहें?</div>
      <div class="float-q fq2"><span>?</span> Offers कैसे भेजें?</div>
      <div class="float-q fq3"><span>?</span> Inquiries कैसे handle करें?</div>
      <div class="girl-full center">
        <img src="assets/pose-confident.png" alt="Aarohi" />
      </div>'''
        tweens.append(f'tl.fromTo("#sc-hook .hook-kicker", {{opacity:0, y:-20}}, {{opacity:1, y:0, duration:0.25}}, {st + 0.04:.2f});')
        tweens.append(f'tl.fromTo("#sc-hook .kinetic-title", {{opacity:0, scale:0.86}}, {{opacity:1, scale:1, duration:0.32, ease:"back.out(1.8)"}}, {st + 0.1:.2f});')
        tweens.append(f'tl.fromTo("#sc-hook .girl-full", {{opacity:0, y:80, scale:1.04}}, {{opacity:1, y:0, scale:1, duration:0.45, ease:"power3.out"}}, {st + 0.08:.2f});')
        tweens.append(f'tl.to("#sc-hook .girl-full", {{scale:1.05, y:-12, duration:{dur - 0.5:.2f}, ease:"sine.inOut"}}, {st + 0.55:.2f});')
        tweens.append(f'tl.fromTo("#sc-hook .fq1", {{opacity:0, x:-70, rotation:-6}}, {{opacity:1, x:0, rotation:-3, duration:0.3, ease:"back.out(1.8)"}}, {st + 0.35:.2f});')
        tweens.append(f'tl.fromTo("#sc-hook .fq2", {{opacity:0, x:70, rotation:6}}, {{opacity:1, x:0, rotation:3, duration:0.3, ease:"back.out(1.8)"}}, {st + 0.9:.2f});')
        tweens.append(f'tl.fromTo("#sc-hook .fq3", {{opacity:0, x:-70, rotation:-5}}, {{opacity:1, x:0, rotation:-2, duration:0.3, ease:"back.out(1.8)"}}, {st + 1.45:.2f});')

    elif sid == "intro":
        body = '''
      <div class="burst-ring"></div>
      <div class="hero-logo-pop">
        <img src="assets/logo-stacked.png" alt="SMSPort" />
      </div>
      <div class="stamp-pill">ALL-IN-ONE WHATSAPP PLATFORM</div>
      <div class="girl-point-left">
        <img src="assets/pose-pointing.png" alt="Aarohi pointing" />
      </div>'''
        tweens.append(f'tl.fromTo("#sc-intro .burst-ring", {{opacity:0, scale:0.2}}, {{opacity:1, scale:1.15, duration:0.6, ease:"power2.out"}}, {st + 0.05:.2f});')
        tweens.append(f'tl.fromTo("#sc-intro .hero-logo-pop", {{opacity:0, scale:0.55, y:-40}}, {{opacity:1, scale:1, y:0, duration:0.45, ease:"back.out(1.8)"}}, {st + 0.1:.2f});')
        tweens.append(f'tl.fromTo("#sc-intro .stamp-pill", {{opacity:0, scale:0.8, rotation:-3}}, {{opacity:1, scale:1, rotation:0, duration:0.35, ease:"back.out(1.9)"}}, {st + 0.55:.2f});')
        tweens.append(f'tl.fromTo("#sc-intro .girl-point-left", {{opacity:0, x:-90, y:50}}, {{opacity:1, x:0, y:0, duration:0.45, ease:"power3.out"}}, {st + 0.25:.2f});')
        tweens.append(f'tl.to("#sc-intro .girl-point-left", {{y:-16, scale:1.03, duration:{dur - 0.7:.2f}, ease:"sine.inOut"}}, {st + 0.7:.2f});')

    elif sid == "whatis":
        body = '''
      <div class="kinetic-title dark-ink">OFFICIAL<br/><span class="em">WHATSAPP API</span></div>
      <div class="tilt-laptop">
        <div class="tl-screen">
          <img src="assets/logo-wide.png" alt="SMSPort" />
          <div class="verified-chip"><span class="v-dot"></span> Verified Meta Partner</div>
          <div class="kpi-strip">
            <div><b>99.9%</b><span>Uptime</span></div>
            <div><b>Green Tick</b><span>Ready</span></div>
            <div><b>Instant</b><span>Scale</span></div>
          </div>
        </div>
      </div>
      <div class="girl-point-right-flip">
        <img src="assets/pose-pointing.png" alt="Aarohi" />
      </div>'''
        tweens.append(f'tl.fromTo("#sc-whatis .kinetic-title", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:0.3, ease:"power3.out"}}, {st + 0.05:.2f});')
        tweens.append(f'tl.fromTo("#sc-whatis .tilt-laptop", {{opacity:0, y:50, rotation:-4, scale:0.9}}, {{opacity:1, y:0, rotation:-1.5, scale:1, duration:0.45, ease:"back.out(1.5)"}}, {st + 0.2:.2f});')
        tweens.append(f'tl.to("#sc-whatis .tilt-laptop", {{rotation:0.8, y:-10, duration:{dur - 0.7:.2f}, ease:"sine.inOut"}}, {st + 0.65:.2f});')
        tweens.append(f'tl.fromTo("#sc-whatis .girl-point-right-flip", {{opacity:0, x:80, scaleX:-1}}, {{opacity:1, x:0, scaleX:-1, duration:0.45, ease:"power3.out"}}, {st + 0.3:.2f});')

    elif sid == "bulk":
        body = '''
      <div class="kinetic-title">1 CLICK में<br/><span class="neon">BULK BROADCAST</span></div>
      <div class="bulk-hero-pill">🚀 10,000+ MESSAGES SENT</div>
      <div class="neon-stack">
        <div class="np n1"><span>✓</span> Offers &amp; Flash Deals</div>
        <div class="np n2"><span>✓</span> Order &amp; Delivery Updates</div>
        <div class="np n3"><span>✓</span> Payment &amp; Renewal Alerts</div>
        <div class="np n4"><span>✓</span> Smart Reminders</div>
      </div>
      <div class="girl-bottom-ok">
        <img src="assets/pose-ok.png" alt="Aarohi OK" />
      </div>'''
        tweens.append(f'tl.fromTo("#sc-bulk .kinetic-title", {{opacity:0, scale:0.88}}, {{opacity:1, scale:1, duration:0.3, ease:"back.out(1.7)"}}, {st + 0.05:.2f});')
        tweens.append(f'tl.fromTo("#sc-bulk .bulk-hero-pill", {{opacity:0, scale:0.7}}, {{opacity:1, scale:1, duration:0.35, ease:"back.out(2)"}}, {st + 0.25:.2f});')
        for j, off in enumerate((0.45, 0.85, 1.25, 1.65), start=1):
            tweens.append(f'tl.fromTo("#sc-bulk .n{j}", {{opacity:0, x:-60}}, {{opacity:1, x:0, duration:0.3, ease:"power3.out"}}, {st + off:.2f});')
        tweens.append(f'tl.fromTo("#sc-bulk .girl-bottom-ok", {{opacity:0, y:70}}, {{opacity:1, y:0, duration:0.45, ease:"power3.out"}}, {st + 0.35:.2f});')

    elif sid == "chatbot":
        body = '''
      <div class="kinetic-title">24×7 <span class="neon">SMART CHATBOT</span></div>
      <div class="reel-phone">
        <div class="rp-top">
          <div class="rp-av">SP</div>
          <div><b>SMSPort AI Bot</b><span>● Online · Auto Reply</span></div>
        </div>
        <div class="rp-chat">
          <div class="rm r1 user">Hi! Order status?</div>
          <div class="rm r2 bot">Hello! 👋 How can I help?</div>
          <div class="rm-btns r3">
            <div class="rmb hot">📦 Check Order</div>
            <div class="rmb">🎁 Get Offer</div>
            <div class="rmb">💬 Support</div>
          </div>
          <div class="rm r4 bot">Order #4821 आज deliver होगा! ✅</div>
        </div>
      </div>
      <div class="girl-corner-point">
        <img src="assets/pose-pointing.png" alt="Aarohi" />
      </div>'''
        tweens.append(f'tl.fromTo("#sc-chatbot .kinetic-title", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.28}}, {st + 0.05:.2f});')
        tweens.append(f'tl.fromTo("#sc-chatbot .reel-phone", {{opacity:0, y:70, rotation:3, scale:0.9}}, {{opacity:1, y:0, rotation:-1, scale:1, duration:0.42, ease:"back.out(1.4)"}}, {st + 0.15:.2f});')
        tweens.append(f'tl.fromTo("#sc-chatbot .r1", {{opacity:0, x:40}}, {{opacity:1, x:0, duration:0.26}}, {st + 0.5:.2f});')
        tweens.append(f'tl.fromTo("#sc-chatbot .r2", {{opacity:0, x:-40}}, {{opacity:1, x:0, duration:0.26}}, {st + 1.05:.2f});')
        tweens.append(f'tl.fromTo("#sc-chatbot .r3", {{opacity:0, y:20, scale:0.92}}, {{opacity:1, y:0, scale:1, duration:0.3, ease:"back.out(1.6)"}}, {st + 1.6:.2f});')
        tweens.append(f'tl.fromTo("#sc-chatbot .r4", {{opacity:0, x:-40}}, {{opacity:1, x:0, duration:0.28, ease:"back.out(1.5)"}}, {st + 2.3:.2f});')
        tweens.append(f'tl.fromTo("#sc-chatbot .girl-corner-point", {{opacity:0, x:-60}}, {{opacity:1, x:0, duration:0.4, ease:"power3.out"}}, {st + 0.35:.2f});')

    elif sid == "inbox":
        body = '''
      <div class="kinetic-title dark-ink">SHARED <span class="em">TEAM INBOX</span></div>
      <div class="inbox-float">
        <div class="if-row ir1"><b class="dot g">S</b><div><strong>Sales Team</strong><span>12 live chats</span></div><em>LIVE</em></div>
        <div class="if-row ir2"><b class="dot b">H</b><div><strong>Support Desk</strong><span>Instant assign</span></div><em>LIVE</em></div>
        <div class="if-row ir3"><b class="dot p">B</b><div><strong>Billing</strong><span>Auto-tagged</span></div><em>READY</em></div>
        <div class="if-row ir4"><b class="dot o">O</b><div><strong>Operations</strong><span>Synced 24×7</span></div><em>ACTIVE</em></div>
      </div>
      <div class="girl-full-right">
        <img src="assets/pose-confident.png" alt="Aarohi" />
      </div>'''
        tweens.append(f'tl.fromTo("#sc-inbox .kinetic-title", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.28}}, {st + 0.05:.2f});')
        for j, off in enumerate((0.25, 0.65, 1.05, 1.45), start=1):
            tweens.append(f'tl.fromTo("#sc-inbox .ir{j}", {{opacity:0, x:-50, scale:0.94}}, {{opacity:1, x:0, scale:1, duration:0.3, ease:"back.out(1.6)"}}, {st + off:.2f});')
        tweens.append(f'tl.fromTo("#sc-inbox .girl-full-right", {{opacity:0, x:70}}, {{opacity:1, x:0, duration:0.45, ease:"power3.out"}}, {st + 0.3:.2f});')

    elif sid == "integrations":
        body = '''
      <div class="kinetic-title">CONNECT <span class="neon">EVERY TOOL</span></div>
      <div class="orbit-hub">
        <div class="hub-glow"><img src="assets/sp-emblem.png" alt="SP" /></div>
        <div class="hub-pills">
          <div class="hp h1">⚡ REST API</div>
          <div class="hp h2">🔗 CRM / ERP</div>
          <div class="hp h3">🔄 Automations</div>
          <div class="hp h4">🌐 Website</div>
        </div>
      </div>
      <div class="girl-bottom-ok">
        <img src="assets/pose-ok.png" alt="Aarohi" />
      </div>'''
        tweens.append(f'tl.fromTo("#sc-integrations .kinetic-title", {{opacity:0, scale:0.88}}, {{opacity:1, scale:1, duration:0.3}}, {st + 0.05:.2f});')
        tweens.append(f'tl.fromTo("#sc-integrations .hub-glow", {{opacity:0, scale:0.4, rotation:-12}}, {{opacity:1, scale:1, rotation:0, duration:0.45, ease:"back.out(1.8)"}}, {st + 0.2:.2f});')
        for j, off in enumerate((0.55, 0.95, 1.35, 1.75), start=1):
            tweens.append(f'tl.fromTo("#sc-integrations .h{j}", {{opacity:0, scale:0.75, y:24}}, {{opacity:1, scale:1, y:0, duration:0.3, ease:"back.out(1.9)"}}, {st + off:.2f});')
        tweens.append(f'tl.fromTo("#sc-integrations .girl-bottom-ok", {{opacity:0, y:60}}, {{opacity:1, y:0, duration:0.42}}, {st + 0.35:.2f});')

    elif sid == "benefits":
        body = '''
      <div class="kinetic-title dark-ink">तेज़ <span class="em">BUSINESS GROWTH</span></div>
      <div class="stat-pop sp1"><b>3×</b><span>Engagement</span></div>
      <div class="stat-pop sp2"><b>2.5×</b><span>Sales &amp; Leads</span></div>
      <div class="stat-pop sp3"><b>80%</b><span>Time Saved</span></div>
      <div class="girl-hero-ok">
        <img src="assets/pose-ok.png" alt="Aarohi OK" />
      </div>'''
        tweens.append(f'tl.fromTo("#sc-benefits .kinetic-title", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.28}}, {st + 0.05:.2f});')
        tweens.append(f'tl.fromTo("#sc-benefits .girl-hero-ok", {{opacity:0, scale:0.88, y:50}}, {{opacity:1, scale:1, y:0, duration:0.45, ease:"power3.out"}}, {st + 0.15:.2f});')
        tweens.append(f'tl.to("#sc-benefits .girl-hero-ok", {{scale:1.06, duration:{dur - 0.6:.2f}, ease:"sine.inOut"}}, {st + 0.6:.2f});')
        tweens.append(f'tl.fromTo("#sc-benefits .sp1", {{opacity:0, x:-60, rotation:-6}}, {{opacity:1, x:0, rotation:-3, duration:0.32, ease:"back.out(1.9)"}}, {st + 0.4:.2f});')
        tweens.append(f'tl.fromTo("#sc-benefits .sp2", {{opacity:0, x:60, rotation:6}}, {{opacity:1, x:0, rotation:3, duration:0.32, ease:"back.out(1.9)"}}, {st + 1.05:.2f});')
        tweens.append(f'tl.fromTo("#sc-benefits .sp3", {{opacity:0, x:-60, rotation:-4}}, {{opacity:1, x:0, rotation:-2, duration:0.32, ease:"back.out(1.9)"}}, {st + 1.75:.2f});')

    elif sid == "industries":
        body = '''
      <div class="kinetic-title dark-ink">हर <span class="em">INDUSTRY</span> के लिए</div>
      <div class="ind-reel-grid">
        <div class="ig g1">🛍️ Retail</div>
        <div class="ig g2">🏥 Clinics</div>
        <div class="ig g3">🎓 Education</div>
        <div class="ig g4">🏢 Real Estate</div>
        <div class="ig g5">🍽️ Food &amp; Cafe</div>
        <div class="ig g6 hot">✨ &amp; More!</div>
      </div>
      <div class="girl-point-left-sm">
        <img src="assets/pose-pointing.png" alt="Aarohi" />
      </div>'''
        tweens.append(f'tl.fromTo("#sc-industries .kinetic-title", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.28}}, {st + 0.05:.2f});')
        for j in range(1, 7):
            off = 0.25 + (j - 1) * 0.35
            tweens.append(f'tl.fromTo("#sc-industries .g{j}", {{opacity:0, scale:0.7, y:24}}, {{opacity:1, scale:1, y:0, duration:0.28, ease:"back.out(2)"}}, {st + off:.2f});')
        tweens.append(f'tl.fromTo("#sc-industries .girl-point-left-sm", {{opacity:0, x:-60}}, {{opacity:1, x:0, duration:0.42, ease:"power3.out"}}, {st + 0.3:.2f});')

    elif sid == "cta":
        body = '''
      <div class="cta-top-logo"><img src="assets/logo-wide.png" alt="SMSPort" /></div>
      <div class="kinetic-title">GROW YOUR BUSINESS<br/><span class="neon">ON WHATSAPP</span></div>
      <div class="amb-spotlight">
        <img src="assets/ambassador.png" alt="Aarohi - SMSPort" />
      </div>
      <div class="cta-pulse-btn">Get Started Today →</div>
      <div class="cta-sub">smsport.in · Official &amp; Secure · Easy Setup</div>'''
        tweens.append(f'tl.fromTo("#sc-cta .cta-top-logo", {{opacity:0, y:-20, scale:0.85}}, {{opacity:1, y:0, scale:1, duration:0.35, ease:"back.out(1.7)"}}, {st + 0.05:.2f});')
        tweens.append(f'tl.fromTo("#sc-cta .kinetic-title", {{opacity:0, scale:0.9}}, {{opacity:1, scale:1, duration:0.35}}, {st + 0.2:.2f});')
        tweens.append(f'tl.fromTo("#sc-cta .amb-spotlight", {{opacity:0, scale:0.86, y:30}}, {{opacity:1, scale:1, y:0, duration:0.45, ease:"power3.out"}}, {st + 0.3:.2f});')
        tweens.append(f'tl.fromTo("#sc-cta .cta-pulse-btn", {{opacity:0, scale:0.7}}, {{opacity:1, scale:1, duration:0.4, ease:"back.out(2)"}}, {st + 0.75:.2f});')
        tweens.append(f'tl.to("#sc-cta .cta-pulse-btn", {{scale:1.08, duration:0.42, ease:"sine.inOut"}}, {st + 1.6:.2f});')
        tweens.append(f'tl.to("#sc-cta .cta-pulse-btn", {{scale:1.0, duration:0.42, ease:"sine.inOut"}}, {st + 2.02:.2f});')
        tweens.append(f'tl.to("#sc-cta .cta-pulse-btn", {{scale:1.08, duration:0.42, ease:"sine.inOut"}}, {st + 2.8:.2f});')
        tweens.append(f'tl.to("#sc-cta .cta-pulse-btn", {{scale:1.0, duration:0.42, ease:"sine.inOut"}}, {st + 3.22:.2f});')
        tweens.append(f'tl.fromTo("#sc-cta .cta-sub", {{opacity:0, y:16}}, {{opacity:1, y:0, duration:0.3}}, {st + 1.1:.2f});')

    scene_html.append(f'''
    <div id="sc-{sid}" class="clip scene {dark_cls}" data-start="{st:.2f}" data-duration="{dur:.2f}" data-track-index="1">
      {body}
    </div>''')

page = f'''<!doctype html>
<html lang="hi" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="assets/js/gsap.min.js"></script>
    <style>
      @font-face {{ font-family:"SMS Hindi"; src:url("assets/fonts/Nirmala.ttc"); font-weight:400 700; }}
      :root {{
        --neon:#34d399;
        --em:#059669;
        --blue:#0284c7;
        --font:"SMS Hindi","Segoe UI",sans-serif;
      }}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{
        width:{W}px; height:{H}px; overflow:hidden; background:#041a13;
        font-family:var(--font); color:#fff;
      }}
      #root {{ width:100%; height:100%; position:relative; overflow:hidden; }}

      .glow {{ position:absolute; border-radius:999px; filter:blur(110px); opacity:0.42; pointer-events:none; }}
      #glow-a {{ width:760px; height:760px; left:-180px; top:-120px; background:#10b981; }}
      #glow-b {{ width:780px; height:780px; right:-180px; bottom:80px; background:#0ea5e9; }}

      .clip {{ position:absolute; inset:0; }}
      .scene {{
        padding:88px 48px 240px 48px; display:flex; flex-direction:column; align-items:center;
      }}
      .scene.dark {{
        background:radial-gradient(900px 900px at 50% 25%, rgba(16,185,129,0.22) 0%, rgba(4,26,19,0.92) 72%);
      }}
      .scene.light {{
        background:linear-gradient(165deg, #dcfce7 0%, #ffffff 50%, #e0f2fe 100%);
        color:#062319;
      }}

      .kinetic-title {{
        font-size:74px; line-height:1.12; font-weight:700; text-align:center;
        letter-spacing:-0.015em; z-index:8; text-shadow:0 8px 28px rgba(0,0,0,0.35);
      }}
      .kinetic-title.dark-ink {{ text-shadow:none; color:#062319; }}
      .kinetic-title .neon {{ color:var(--neon); }}
      .kinetic-title .em {{ color:var(--em); }}

      /* Scene 1: Hook */
      .hook-kicker {{
        background:rgba(52,211,153,0.18); border:2px solid rgba(52,211,153,0.5);
        color:#a7f3d0; padding:12px 28px; border-radius:99px; font-size:28px; font-weight:700;
        margin-bottom:24px; z-index:8;
      }}
      .float-q {{
        position:relative; z-index:10; align-self:flex-start;
        background:rgba(255,255,255,0.96); color:#062319; padding:20px 28px; border-radius:24px;
        font-size:32px; font-weight:700; display:flex; align-items:center; gap:14px;
        box-shadow:0 20px 48px rgba(0,0,0,0.35); margin-top:24px;
      }}
      .float-q.fq2 {{ align-self:flex-end; }}
      .float-q span {{
        width:48px; height:48px; border-radius:50%; background:linear-gradient(135deg, #10b981, #0284c7);
        color:#fff; display:flex; align-items:center; justify-content:center; font-size:30px;
      }}
      .girl-full.center {{
        position:absolute; bottom:-30px; left:0; right:0; margin:0 auto; width:740px; z-index:4;
      }}
      .girl-full.center img {{ width:100%; display:block; filter:drop-shadow(0 18px 44px rgba(0,0,0,0.55)); }}

      /* Scene 2: Intro */
      .burst-ring {{
        position:absolute; top:120px; width:720px; height:720px; border-radius:50%;
        background:radial-gradient(circle, rgba(16,185,129,0.28) 0%, rgba(2,132,199,0.1) 50%, transparent 72%);
      }}
      .hero-logo-pop {{
        position:relative; z-index:8; margin-top:40px; background:#fff; padding:42px 54px;
        border-radius:40px; box-shadow:0 30px 70px rgba(4,120,87,0.22);
      }}
      .hero-logo-pop img {{ width:540px; display:block; }}
      .stamp-pill {{
        position:relative; z-index:9; margin-top:34px;
        background:linear-gradient(90deg, #059669, #0284c7); color:#fff;
        padding:18px 38px; border-radius:18px; font-size:34px; font-weight:700;
        box-shadow:0 16px 38px rgba(5,150,105,0.34);
      }}
      .girl-point-left {{
        position:absolute; bottom:-40px; left:40px; width:560px; z-index:6;
      }}
      .girl-point-left img {{ width:100%; display:block; filter:drop-shadow(0 24px 40px rgba(6,35,25,0.25)); }}

      /* Scene 3: What is */
      .tilt-laptop {{
        position:relative; z-index:7; margin-top:44px; width:920px;
      }}
      .tl-screen {{
        background:#fff; border:10px solid #062319; border-radius:36px; padding:40px;
        box-shadow:0 32px 72px rgba(6,35,25,0.2); display:flex; flex-direction:column;
        align-items:center; gap:24px;
      }}
      .tl-screen img {{ width:460px; }}
      .verified-chip {{
        display:flex; align-items:center; gap:12px; background:#ecfdf5; color:#047857;
        padding:14px 30px; border-radius:99px; font-size:32px; font-weight:700; border:2px solid #34d399;
      }}
      .v-dot {{ width:18px; height:18px; border-radius:50%; background:#10b981; }}
      .kpi-strip {{ display:flex; gap:18px; width:100%; }}
      .kpi-strip div {{
        flex:1; background:#f8fafc; padding:18px 10px; border-radius:20px; text-align:center;
      }}
      .kpi-strip b {{ display:block; font-size:34px; color:#059669; }}
      .kpi-strip span {{ font-size:24px; color:#475569; font-weight:600; }}
      .girl-point-right-flip {{
        position:absolute; bottom:-40px; right:30px; width:500px; z-index:8;
      }}
      .girl-point-right-flip img {{ width:100%; display:block; filter:drop-shadow(0 24px 36px rgba(6,35,25,0.26)); }}

      /* Scene 4: Bulk */
      .bulk-hero-pill {{
        margin-top:26px; background:linear-gradient(90deg, #10b981, #0ea5e9); color:#041a13;
        padding:16px 34px; border-radius:99px; font-size:34px; font-weight:700; z-index:8;
      }}
      .neon-stack {{ width:100%; display:flex; flex-direction:column; gap:18px; margin-top:34px; z-index:8; }}
      .np {{
        background:rgba(255,255,255,0.1); border:2px solid rgba(52,211,153,0.45);
        backdrop-filter:blur(12px); padding:22px 28px; border-radius:22px;
        font-size:34px; font-weight:700; display:flex; align-items:center; gap:18px;
      }}
      .np span {{
        width:48px; height:48px; border-radius:50%; background:var(--neon); color:#041a13;
        display:flex; align-items:center; justify-content:center; font-size:30px; flex-shrink:0;
      }}
      .girl-bottom-ok {{
        position:absolute; bottom:-36px; right:20px; width:560px; z-index:6;
      }}
      .girl-bottom-ok img {{ width:100%; display:block; filter:drop-shadow(0 20px 44px rgba(0,0,0,0.55)); }}

      /* Scene 5: Chatbot */
      .reel-phone {{
        margin-top:30px; width:640px; background:#efeae2; border:12px solid #1e293b;
        border-radius:48px; overflow:hidden; box-shadow:0 36px 80px rgba(0,0,0,0.5); z-index:7;
      }}
      .rp-top {{
        background:#075e54; padding:20px 24px; display:flex; align-items:center; gap:16px;
      }}
      .rp-av {{
        width:58px; height:58px; border-radius:50%; background:#10b981; color:#fff;
        display:flex; align-items:center; justify-content:center; font-size:24px; font-weight:700;
      }}
      .rp-top b {{ display:block; font-size:30px; }}
      .rp-top span {{ font-size:22px; color:#a7f3d0; }}
      .rp-chat {{ padding:24px; display:flex; flex-direction:column; gap:16px; color:#062319; }}
      .rm {{
        max-width:82%; padding:18px 22px; border-radius:20px; font-size:28px; font-weight:600;
        box-shadow:0 4px 10px rgba(0,0,0,0.1);
      }}
      .rm.user {{ align-self:flex-end; background:#d9fdd3; }}
      .rm.bot {{ align-self:flex-start; background:#fff; }}
      .rm-btns {{ display:flex; flex-direction:column; gap:10px; width:76%; }}
      .rmb {{
        background:#fff; color:#047857; border:2px solid #10b981; padding:14px 18px;
        border-radius:16px; font-size:26px; font-weight:700; text-align:center;
      }}
      .rmb.hot {{ background:#10b981; color:#fff; }}
      .girl-corner-point {{
        position:absolute; bottom:-40px; left:-20px; width:460px; z-index:9;
      }}
      .girl-corner-point img {{ width:100%; display:block; filter:drop-shadow(0 20px 40px rgba(0,0,0,0.55)); }}

      /* Scene 6: Team Inbox */
      .inbox-float {{ width:100%; display:flex; flex-direction:column; gap:20px; margin-top:38px; z-index:8; }}
      .if-row {{
        background:#fff; padding:24px 28px; border-radius:26px; display:flex; align-items:center;
        gap:18px; box-shadow:0 18px 42px rgba(6,35,25,0.12); border:2px solid rgba(16,185,129,0.2);
      }}
      .dot {{
        width:64px; height:64px; border-radius:50%; color:#fff; font-size:30px;
        display:flex; align-items:center; justify-content:center; flex-shrink:0;
      }}
      .dot.g {{ background:#10b981; }} .dot.b {{ background:#0284c7; }}
      .dot.p {{ background:#8b5cf6; }} .dot.o {{ background:#f59e0b; }}
      .if-row div {{ flex:1; }}
      .if-row strong {{ display:block; font-size:32px; }}
      .if-row span {{ font-size:24px; color:#475569; }}
      .if-row em {{
        font-style:normal; background:#dcfce7; color:#15803d; padding:8px 18px;
        border-radius:99px; font-size:22px; font-weight:700;
      }}
      .girl-full-right {{
        position:absolute; bottom:-40px; right:10px; width:560px; z-index:6;
      }}
      .girl-full-right img {{ width:100%; display:block; filter:drop-shadow(0 20px 36px rgba(6,35,25,0.25)); }}

      /* Scene 7: Integrations */
      .orbit-hub {{ width:100%; display:flex; flex-direction:column; align-items:center; gap:28px; margin-top:34px; z-index:8; }}
      .hub-glow {{
        background:#fff; padding:34px 44px; border-radius:36px;
        box-shadow:0 0 60px rgba(52,211,153,0.55);
      }}
      .hub-glow img {{ width:240px; display:block; }}
      .hub-pills {{ display:grid; grid-template-columns:1fr 1fr; gap:20px; width:100%; }}
      .hp {{
        background:rgba(255,255,255,0.12); border:2px solid rgba(52,211,153,0.45);
        padding:26px 20px; border-radius:24px; font-size:34px; font-weight:700; text-align:center;
      }}

      /* Scene 8: Benefits */
      .stat-pop {{
        position:relative; z-index:9; background:#fff; padding:22px 34px; border-radius:28px;
        box-shadow:0 22px 48px rgba(6,35,25,0.16); border:3px solid #10b981;
        display:flex; align-items:baseline; gap:18px; margin-top:26px; align-self:flex-start;
      }}
      .stat-pop.sp2 {{ align-self:flex-end; border-color:#0284c7; }}
      .stat-pop b {{ font-size:58px; color:#059669; }}
      .stat-pop.sp2 b {{ color:#0284c7; }}
      .stat-pop span {{ font-size:34px; font-weight:700; color:#062319; }}
      .girl-hero-ok {{
        position:absolute; bottom:-36px; left:0; right:0; margin:0 auto; width:700px; z-index:5;
      }}
      .girl-hero-ok img {{ width:100%; display:block; filter:drop-shadow(0 24px 36px rgba(6,35,25,0.24)); }}

      /* Scene 9: Industries */
      .ind-reel-grid {{
        width:100%; display:grid; grid-template-columns:1fr 1fr; gap:20px; margin-top:34px; z-index:8;
      }}
      .ig {{
        background:#fff; padding:34px 20px; border-radius:28px; text-align:center;
        font-size:36px; font-weight:700; box-shadow:0 18px 40px rgba(6,35,25,0.12);
        border:2px solid rgba(16,185,129,0.2);
      }}
      .ig.hot {{ background:linear-gradient(135deg, #10b981, #0284c7); color:#fff; border:none; }}
      .girl-point-left-sm {{
        position:absolute; bottom:-40px; left:20px; width:470px; z-index:9;
      }}
      .girl-point-left-sm img {{ width:100%; display:block; filter:drop-shadow(0 20px 36px rgba(6,35,25,0.25)); }}

      /* Scene 10: CTA */
      .cta-top-logo {{
        background:#fff; padding:18px 34px; border-radius:99px; margin-bottom:24px;
        box-shadow:0 14px 36px rgba(0,0,0,0.25); z-index:8;
      }}
      .cta-top-logo img {{ width:340px; display:block; }}
      .amb-spotlight {{
        margin-top:26px; width:560px; height:640px; border-radius:38px; overflow:hidden;
        border:4px solid var(--neon); box-shadow:0 0 54px rgba(52,211,153,0.45); z-index:7;
      }}
      .amb-spotlight img {{ width:100%; height:100%; object-fit:cover; object-position:top; }}
      .cta-pulse-btn {{
        margin-top:34px; background:linear-gradient(90deg, #34d399, #10b981); color:#041a13;
        padding:26px 64px; border-radius:99px; font-size:42px; font-weight:700;
        box-shadow:0 18px 46px rgba(52,211,153,0.48); z-index:9;
      }}
      .cta-sub {{
        margin-top:20px; font-size:30px; font-weight:700; color:#a7f3d0; z-index:8;
      }}

      /* Kinetic Reels Pop Captions */
      .kcap-wrap {{
        display:flex; align-items:flex-end; justify-content:center;
        padding:0 40px 84px 40px; pointer-events:none; z-index:40;
      }}
      .kcap {{
        background:rgba(4,26,19,0.92); color:#fff; padding:18px 36px; border-radius:22px;
        font-size:46px; font-weight:700; text-align:center; line-height:1.25;
        border:3px solid rgba(255,255,255,0.25); box-shadow:0 18px 44px rgba(0,0,0,0.45);
      }}
      .kcap.accent {{
        background:linear-gradient(90deg, #059669, #0284c7); border-color:#a7f3d0;
      }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}" data-fps="30">
      <div class="glow" id="glow-a"></div>
      <div class="glow" id="glow-b"></div>
      {"".join(scene_html)}
      {"".join(caption_html)}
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
print(f"Built stylish 9:16 Marketing Reel: {TOTAL}s, {len(timeline_scenes)} scenes -> {DEMO / 'index.html'}")

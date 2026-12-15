"""Build a 9:16 (1080x1920) Clinic Appointment Booking Marketing Reel for SMSPort.

- Scenes 1-6: 100% animated UI motion graphics (missed calls hook, live WhatsApp chat,
  automated bot click simulation, instant confirmation + reminder, live SMSPort platform
  dashboard sync, animated video stats).
- Scene 7 (Final CTA): Aarohi Brand Ambassador appears at the end to connect.
"""
import html
import json
import pathlib
import shutil

ROOT = pathlib.Path(__file__).parent
STUDIO = ROOT.resolve().parents[1]
SRC_ASSETS = STUDIO / "videos" / "smsport-promo-9x16" / "demo" / "assets"
DEMO = ROOT / "demo"
ASSETS = DEMO / "assets"
(ASSETS / "fonts").mkdir(parents=True, exist_ok=True)
(ASSETS / "js").mkdir(parents=True, exist_ok=True)
(DEMO / "voice").mkdir(parents=True, exist_ok=True)

# Copy shared prepared brand assets, font, GSAP, and beat bed
for fname in ("logo-wide.png", "logo-stacked.png", "sp-emblem.png", "ambassador.png", "bg-beat.mp3"):
    shutil.copy(SRC_ASSETS / fname, ASSETS / fname)
shutil.copy(SRC_ASSETS / "fonts" / "Nirmala.ttc", ASSETS / "fonts" / "Nirmala.ttc")
shutil.copy(SRC_ASSETS / "js" / "gsap.min.js", ASSETS / "js" / "gsap.min.js")

W, H = 1080, 1920
GAP = 0.08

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

tweens.append(f'tl.fromTo("#glow-a", {{x:-100, y:-80, scale:0.9}}, {{x:150, y:240, scale:1.2, duration:{TOTAL:.2f}, ease:"sine.inOut"}}, 0);')
tweens.append(f'tl.fromTo("#glow-b", {{x:120, y:160, scale:1.1}}, {{x:-140, y:-160, scale:0.88, duration:{TOTAL:.2f}, ease:"sine.inOut"}}, 0);')

for i, s in enumerate(timeline_scenes):
    sid = s["id"]
    st = s["start"]
    dur = s["dur"]
    end = st + dur

    audio_html.append(
        f'<audio id="vo-{sid}" src="{s["audio"]}" data-start="{st:.2f}" '
        f'data-duration="{s["duration"]:.2f}" data-volume="1.05" data-track-index="2"></audio>'
    )

    words = s.get("words", [])
    mid_offset = words[len(words) // 2]["start"] if len(words) >= 4 else s["duration"] * 0.48
    mid_offset = max(0.85, min(mid_offset, dur - 0.85))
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
    tweens.append(f'tl.fromTo("#cap-{sid}-1 .kcap", {{opacity:0, scale:0.8, y:20}}, {{opacity:1, scale:1, y:0, duration:0.2, ease:"back.out(2.1)"}}, {st:.2f});')
    tweens.append(f'tl.fromTo("#cap-{sid}-2 .kcap", {{opacity:0, scale:0.8, y:20}}, {{opacity:1, scale:1, y:0, duration:0.2, ease:"back.out(2.1)"}}, {st + mid_offset:.2f});')

    if i % 2 == 0:
        tweens.append(f'tl.fromTo("#sc-{sid}", {{opacity:0, scale:1.06}}, {{opacity:1, scale:1, duration:0.24, ease:"power3.out"}}, {st:.2f});')
    else:
        tweens.append(f'tl.fromTo("#sc-{sid}", {{opacity:0, x:85}}, {{opacity:1, x:0, duration:0.24, ease:"power3.out"}}, {st:.2f});')
    tweens.append(f'tl.to("#sc-{sid}", {{opacity:0, scale:0.97, duration:0.15, ease:"power2.in"}}, {end - 0.16:.2f});')

    dark_cls = "dark" if sid in ("hook", "bot_start", "confirm", "stats", "cta") else "light"

    if sid == "hook":
        body = '''
      <div class="alert-pill">⚠️ CLINIC RECEPTION ALERT</div>
      <div class="kinetic-title">CALLS <span class="red">MISS</span> हो रही हैं?</div>
      <div class="missed-card">
        <div class="mc-top">
          <div class="mc-ico">📵</div>
          <div><b>14 Missed Calls</b><span>Busy Reception · Last 2 Hrs</span></div>
        </div>
        <div class="mc-badge">❌ Patients Lost to Competitors</div>
      </div>
      <div class="chaos-toast ct1">💬 "Sir, Dr. Verma का slot मिलेगा?" <em>No Reply</em></div>
      <div class="chaos-toast ct2">💬 "Urgent appointment चाहिए!" <em>Line Busy</em></div>'''
        tweens.append(f'tl.fromTo("#sc-hook .alert-pill", {{opacity:0, scale:0.8}}, {{opacity:1, scale:1, duration:0.25, ease:"back.out(2)"}}, {st + 0.04:.2f});')
        tweens.append(f'tl.fromTo("#sc-hook .kinetic-title", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.28}}, {st + 0.1:.2f});')
        tweens.append(f'tl.fromTo("#sc-hook .missed-card", {{opacity:0, scale:0.85, y:30}}, {{opacity:1, scale:1, y:0, duration:0.35, ease:"back.out(1.7)"}}, {st + 0.25:.2f});')
        # Subtle shake on missed call card
        for k, dx in enumerate((-8, 8, -6, 6, 0)):
            tweens.append(f'tl.to("#sc-hook .missed-card", {{x:{dx}, duration:0.07}}, {st + 0.8 + k * 0.07:.2f});')
        tweens.append(f'tl.fromTo("#sc-hook .ct1", {{opacity:0, x:-60}}, {{opacity:1, x:0, duration:0.3, ease:"power3.out"}}, {st + 1.1:.2f});')
        tweens.append(f'tl.fromTo("#sc-hook .ct2", {{opacity:0, x:60}}, {{opacity:1, x:0, duration:0.3, ease:"power3.out"}}, {st + 1.8:.2f});')

    elif sid == "bot_start":
        body = '''
      <div class="kinetic-title">WHATSAPP <span class="neon">AUTO-BOOKING</span></div>
      <div class="wa-phone">
        <div class="wp-head">
          <div class="wp-av">🏥</div>
          <div><b>City Care Clinic <i class="vchk">✓</i></b><span>Powered by SMSPort Bot</span></div>
        </div>
        <div class="wp-body">
          <div class="wm user u1">Hi! मुझे Dr. Verma से appointment चाहिए</div>
          <div class="wm bot typing"><span>• • •</span></div>
          <div class="wm bot b1">नमस्ते! 😊 City Care Clinic में स्वागत है। नीचे से बुकिंग शुरू करें:</div>
          <div class="bot-action-btn">📅 Book Appointment</div>
        </div>
        <div class="tap-cursor" id="cur-1">👆</div>
        <div class="tap-ripple" id="rip-1"></div>
      </div>'''
        tweens.append(f'tl.fromTo("#sc-bot_start .kinetic-title", {{opacity:0, y:22}}, {{opacity:1, y:0, duration:0.28}}, {st + 0.05:.2f});')
        tweens.append(f'tl.fromTo("#sc-bot_start .wa-phone", {{opacity:0, y:60, rotation:2.5, scale:0.92}}, {{opacity:1, y:0, rotation:0, scale:1, duration:0.4, ease:"back.out(1.4)"}}, {st + 0.12:.2f});')
        tweens.append(f'tl.fromTo("#sc-bot_start .u1", {{opacity:0, x:40, scale:0.9}}, {{opacity:1, x:0, scale:1, duration:0.28}}, {st + 0.5:.2f});')
        tweens.append(f'tl.fromTo("#sc-bot_start .typing", {{opacity:0}}, {{opacity:1, duration:0.15}}, {st + 0.95:.2f});')
        tweens.append(f'tl.to("#sc-bot_start .typing", {{opacity:0, duration:0.12}}, {st + 1.45:.2f});')
        tweens.append(f'tl.fromTo("#sc-bot_start .b1", {{opacity:0, x:-40, scale:0.9}}, {{opacity:1, x:0, scale:1, duration:0.3}}, {st + 1.5:.2f});')
        tweens.append(f'tl.fromTo("#sc-bot_start .bot-action-btn", {{opacity:0, y:20, scale:0.9}}, {{opacity:1, y:0, scale:1, duration:0.3, ease:"back.out(1.8)"}}, {st + 2.05:.2f});')
        # Cursor moves & clicks "Book Appointment"
        tweens.append(f'tl.fromTo("#cur-1", {{opacity:0, x:180, y:160}}, {{opacity:1, x:0, y:0, duration:0.55, ease:"power2.out"}}, {st + 2.55:.2f});')
        tweens.append(f'tl.to("#cur-1", {{scale:0.82, duration:0.12}}, {st + 3.2:.2f});')
        tweens.append(f'tl.to("#sc-bot_start .bot-action-btn", {{scale:0.95, duration:0.12}}, {st + 3.2:.2f});')
        tweens.append(f'tl.fromTo("#rip-1", {{opacity:0.9, scale:0.2}}, {{opacity:0, scale:2.4, duration:0.5, ease:"power2.out"}}, {st + 3.22:.2f});')
        tweens.append(f'tl.to("#cur-1", {{scale:1, duration:0.12}}, {st + 3.35:.2f});')

    elif sid == "slot_click":
        body = '''
      <div class="kinetic-title dark-ink">1-TAP <span class="em">SLOT SELECTION</span></div>
      <div class="wa-phone light-shadow">
        <div class="wp-head">
          <div class="wp-av">🏥</div>
          <div><b>City Care Clinic <i class="vchk">✓</i></b><span>Automated Flow</span></div>
        </div>
        <div class="wp-body">
          <div class="flow-card fc1">
            <div class="fc-lbl">1. Select Doctor</div>
            <div class="doc-opt selected-target" id="doc1">
              <span>🩺 Dr. Verma · Cardiology</span><b id="doc-chk">✓</b>
            </div>
            <div class="doc-opt"><span>🦷 Dr. Nair · Dental</span></div>
          </div>
          <div class="flow-card fc2">
            <div class="fc-lbl">2. Choose Today's Slot</div>
            <div class="slot-row">
              <div class="slot-pill">11:00 AM</div>
              <div class="slot-pill slot-target" id="slot2">5:30 PM</div>
              <div class="slot-pill">7:00 PM</div>
            </div>
          </div>
        </div>
        <div class="tap-cursor cur-doc" id="cur-2">👆</div>
        <div class="tap-ripple rip-doc" id="rip-2"></div>
        <div class="tap-cursor cur-slot" id="cur-3">👆</div>
        <div class="tap-ripple rip-slot" id="rip-3"></div>
      </div>'''
        tweens.append(f'tl.fromTo("#sc-slot_click .kinetic-title", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:0.26}}, {st + 0.05:.2f});')
        tweens.append(f'tl.fromTo("#sc-slot_click .wa-phone", {{opacity:0, scale:0.92}}, {{opacity:1, scale:1, duration:0.35, ease:"power3.out"}}, {st + 0.1:.2f});')
        tweens.append(f'tl.fromTo("#sc-slot_click .fc1", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.3}}, {st + 0.35:.2f});')
        # Click Dr. Verma
        tweens.append(f'tl.fromTo("#cur-2", {{opacity:0, x:140, y:100}}, {{opacity:1, x:0, y:0, duration:0.45, ease:"power2.out"}}, {st + 0.75:.2f});')
        tweens.append(f'tl.to("#cur-2", {{scale:0.8, duration:0.12}}, {st + 1.25:.2f});')
        tweens.append(f'tl.to("#doc1", {{scale:0.97, duration:0.12}}, {st + 1.25:.2f});')
        tweens.append(f'tl.fromTo("#rip-2", {{opacity:0.9, scale:0.2}}, {{opacity:0, scale:2.3, duration:0.45}}, {st + 1.28:.2f});')
        tweens.append(f'tl.fromTo("#doc-chk", {{opacity:0, scale:0.3}}, {{opacity:1, scale:1, duration:0.25, ease:"back.out(2)"}}, {st + 1.32:.2f});')
        tweens.append(f'tl.to("#cur-2", {{opacity:0, duration:0.2}}, {st + 1.7:.2f});')
        # Show Slots & click 5:30 PM
        tweens.append(f'tl.fromTo("#sc-slot_click .fc2", {{opacity:0, y:28}}, {{opacity:1, y:0, duration:0.32, ease:"back.out(1.4)"}}, {st + 1.85:.2f});')
        tweens.append(f'tl.fromTo("#cur-3", {{opacity:0, x:140, y:110}}, {{opacity:1, x:0, y:0, duration:0.45, ease:"power2.out"}}, {st + 2.3:.2f});')
        tweens.append(f'tl.to("#cur-3", {{scale:0.8, duration:0.12}}, {st + 2.8:.2f});')
        tweens.append(f'tl.to("#slot2", {{scale:1.08, duration:0.2, ease:"back.out(2)"}}, {st + 2.82:.2f});')
        tweens.append(f'tl.fromTo("#rip-3", {{opacity:0.9, scale:0.2}}, {{opacity:0, scale:2.3, duration:0.45}}, {st + 2.82:.2f});')

    elif sid == "confirm":
        body = '''
      <div class="kinetic-title">INSTANT <span class="neon">CONFIRMATION</span></div>
      <div class="ticket-card">
        <div class="tk-check">✓</div>
        <h2>Appointment Confirmed!</h2>
        <div class="tk-token">Token #APT-204</div>
        <div class="tk-rows">
          <div><span>Doctor</span><b>Dr. Verma (Cardiology)</b></div>
          <div><span>Time</span><b>Today · 5:30 PM</b></div>
          <div><span>Clinic</span><b>City Care Clinic</b></div>
        </div>
      </div>
      <div class="reminder-pop">
        <span class="bell">🔔</span>
        <div><b>Auto-Reminder Scheduled</b><span>Sent on WhatsApp 1 hr before visit</span></div>
      </div>'''
        tweens.append(f'tl.fromTo("#sc-confirm .kinetic-title", {{opacity:0, scale:0.88}}, {{opacity:1, scale:1, duration:0.28}}, {st + 0.05:.2f});')
        tweens.append(f'tl.fromTo("#sc-confirm .ticket-card", {{opacity:0, y:50, scale:0.9}}, {{opacity:1, y:0, scale:1, duration:0.45, ease:"back.out(1.6)"}}, {st + 0.25:.2f});')
        tweens.append(f'tl.fromTo("#sc-confirm .tk-check", {{scale:0, rotation:-45}}, {{scale:1, rotation:0, duration:0.45, ease:"back.out(2.2)"}}, {st + 0.5:.2f});')
        tweens.append(f'tl.fromTo("#sc-confirm .reminder-pop", {{opacity:0, y:36, scale:0.92}}, {{opacity:1, y:0, scale:1, duration:0.4, ease:"back.out(1.7)"}}, {st + 1.85:.2f});')

    elif sid == "platform":
        body = '''
      <div class="kinetic-title dark-ink">LIVE ON <span class="em">SMSPORT</span></div>
      <div class="plat-window">
        <div class="pw-bar">
          <img src="assets/logo-wide.png" alt="SMSPort" />
          <div class="pw-tabs">
            <span>Live Chat</span>
            <span class="active">Bookings</span>
            <span>Chatbot</span>
          </div>
        </div>
        <div class="pw-section-lbl">📅 Today's Live Appointments</div>
        <div class="pw-table">
          <div class="pw-row new-row">
            <div class="pr-left"><b>Rahul Mehta</b><span>Dr. Verma · 5:30 PM</span></div>
            <div class="pr-badge green">✅ Bot Confirmed</div>
          </div>
          <div class="pw-row">
            <div class="pr-left"><b>Ananya Kapoor</b><span>Dr. Nair · 6:00 PM</span></div>
            <div class="pr-badge">✅ Confirmed</div>
          </div>
        </div>
        <div class="pw-section-lbl" style="margin-top:24px;">💬 Synced Live Chat Thread</div>
        <div class="pw-chat-sync">
          <div class="pcs-head"><b>Rahul Mehta</b><span>🤖 Handled by Appointment Bot</span></div>
          <div class="pcs-msg">Bot sent Token #APT-204 + Location Map</div>
          <div class="pcs-tags"><span>#Confirmed</span><span>#DrVerma</span><span>#5:30PM</span></div>
        </div>
      </div>'''
        tweens.append(f'tl.fromTo("#sc-platform .kinetic-title", {{opacity:0, y:22}}, {{opacity:1, y:0, duration:0.26}}, {st + 0.05:.2f});')
        tweens.append(f'tl.fromTo("#sc-platform .plat-window", {{opacity:0, y:50, scale:0.93}}, {{opacity:1, y:0, scale:1, duration:0.42, ease:"power3.out"}}, {st + 0.18:.2f});')
        tweens.append(f'tl.fromTo("#sc-platform .new-row", {{opacity:0, x:-60, scale:0.95}}, {{opacity:1, x:0, scale:1, duration:0.45, ease:"back.out(1.7)"}}, {st + 0.85:.2f});')
        tweens.append(f'tl.fromTo("#sc-platform .pw-chat-sync", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:0.4, ease:"power3.out"}}, {st + 2.0:.2f});')

    elif sid == "stats":
        body = '''
      <div class="kinetic-title">CLINIC <span class="neon">RESULTS</span></div>
      <div class="stats-stage">
        <div class="st-card st1">
          <div class="st-top"><span>Missed Bookings</span><b class="neon-txt">0%</b></div>
          <div class="st-bar-track"><div class="st-bar sb1"></div></div>
        </div>
        <div class="st-card st2">
          <div class="st-top"><span>Patient Attendance</span><b class="neon-txt">95%</b></div>
          <div class="st-bar-track"><div class="st-bar sb2"></div></div>
        </div>
        <div class="st-card st3">
          <div class="st-top"><span>Staff Time Saved</span><b class="neon-txt">80%</b></div>
          <div class="st-bar-track"><div class="st-bar sb3"></div></div>
        </div>
        <div class="live-pulse-pill">⚡ 24×7 Automated Reception</div>
      </div>'''
        tweens.append(f'tl.fromTo("#sc-stats .kinetic-title", {{opacity:0, scale:0.88}}, {{opacity:1, scale:1, duration:0.28}}, {st + 0.05:.2f});')
        for idx_s, (off, w_pct) in enumerate(((0.25, "100%"), (0.9, "95%"), (1.55, "80%")), start=1):
            tweens.append(f'tl.fromTo("#sc-stats .st{idx_s}", {{opacity:0, y:30, scale:0.94}}, {{opacity:1, y:0, scale:1, duration:0.35, ease:"back.out(1.5)"}}, {st + off:.2f});')
            tweens.append(f'tl.fromTo("#sc-stats .sb{idx_s}", {{width:"0%"}}, {{width:"{w_pct}", duration:0.75, ease:"power2.out"}}, {st + off + 0.12:.2f});')
        tweens.append(f'tl.fromTo("#sc-stats .live-pulse-pill", {{opacity:0, scale:0.8}}, {{opacity:1, scale:1, duration:0.35, ease:"back.out(1.8)"}}, {st + 2.4:.2f});')

    elif sid == "cta":
        body = '''
      <div class="cta-top-logo"><img src="assets/logo-wide.png" alt="SMSPort" /></div>
      <div class="kinetic-title">SMART CLINIC<br/><span class="neon">24×7 AUTOMATION</span></div>
      <div class="amb-spotlight">
        <img src="assets/ambassador.png" alt="Aarohi - SMSPort" />
      </div>
      <div class="cta-pulse-btn">Book Free Demo →</div>
      <div class="cta-sub">smsport.in · Official WhatsApp Business API</div>'''
        tweens.append(f'tl.fromTo("#sc-cta .cta-top-logo", {{opacity:0, y:-20, scale:0.85}}, {{opacity:1, y:0, scale:1, duration:0.35, ease:"back.out(1.7)"}}, {st + 0.05:.2f});')
        tweens.append(f'tl.fromTo("#sc-cta .kinetic-title", {{opacity:0, scale:0.9}}, {{opacity:1, scale:1, duration:0.35}}, {st + 0.2:.2f});')
        tweens.append(f'tl.fromTo("#sc-cta .amb-spotlight", {{opacity:0, scale:0.86, y:30}}, {{opacity:1, scale:1, y:0, duration:0.45, ease:"power3.out"}}, {st + 0.3:.2f});')
        tweens.append(f'tl.fromTo("#sc-cta .cta-pulse-btn", {{opacity:0, scale:0.7}}, {{opacity:1, scale:1, duration:0.4, ease:"back.out(2)"}}, {st + 0.75:.2f});')
        tweens.append(f'tl.to("#sc-cta .cta-pulse-btn", {{scale:1.08, duration:0.4, ease:"sine.inOut"}}, {st + 1.6:.2f});')
        tweens.append(f'tl.to("#sc-cta .cta-pulse-btn", {{scale:1.0, duration:0.4, ease:"sine.inOut"}}, {st + 2.0:.2f});')
        tweens.append(f'tl.to("#sc-cta .cta-pulse-btn", {{scale:1.08, duration:0.4, ease:"sine.inOut"}}, {st + 2.8:.2f});')
        tweens.append(f'tl.to("#sc-cta .cta-pulse-btn", {{scale:1.0, duration:0.4, ease:"sine.inOut"}}, {st + 3.2:.2f});')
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
        padding:96px 48px 240px 48px; display:flex; flex-direction:column; align-items:center;
      }}
      .scene.dark {{
        background:radial-gradient(920px 920px at 50% 25%, rgba(16,185,129,0.2) 0%, rgba(4,26,19,0.95) 75%);
      }}
      .scene.light {{
        background:linear-gradient(165deg, #dcfce7 0%, #ffffff 50%, #e0f2fe 100%);
        color:#062319;
      }}

      .kinetic-title {{
        font-size:70px; line-height:1.14; font-weight:700; text-align:center; z-index:8;
        text-shadow:0 8px 28px rgba(0,0,0,0.35);
      }}
      .kinetic-title.dark-ink {{ text-shadow:none; color:#062319; }}
      .kinetic-title .neon {{ color:var(--neon); }}
      .kinetic-title .em {{ color:var(--em); }}
      .kinetic-title .red {{ color:#f87171; }}

      /* Scene 1: Hook */
      .alert-pill {{
        background:rgba(239,68,68,0.2); border:2px solid #f87171; color:#fecaca;
        padding:12px 30px; border-radius:99px; font-size:28px; font-weight:700; margin-bottom:26px;
      }}
      .missed-card {{
        margin-top:46px; width:100%; background:rgba(255,255,255,0.08);
        border:2px solid rgba(248,113,113,0.6); border-radius:34px; padding:42px 36px;
        box-shadow:0 28px 60px rgba(0,0,0,0.45);
      }}
      .mc-top {{ display:flex; align-items:center; gap:26px; }}
      .mc-ico {{
        width:104px; height:104px; border-radius:28px; background:rgba(239,68,68,0.24);
        display:flex; align-items:center; justify-content:center; font-size:56px; flex-shrink:0;
      }}
      .mc-top b {{ display:block; font-size:48px; color:#fca5a5; }}
      .mc-top span {{ font-size:28px; color:#cbd5e1; }}
      .mc-badge {{
        margin-top:28px; background:rgba(239,68,68,0.9); color:#fff; text-align:center;
        padding:16px 24px; border-radius:18px; font-size:32px; font-weight:700;
      }}
      .chaos-toast {{
        margin-top:28px; width:100%; background:#fff; color:#062319; padding:26px 30px;
        border-radius:24px; font-size:30px; font-weight:700; display:flex;
        justify-content:space-between; align-items:center; gap:14px;
        box-shadow:0 18px 40px rgba(0,0,0,0.35);
      }}
      .chaos-toast em {{
        font-style:normal; background:#fee2e2; color:#dc2626; padding:8px 18px;
        border-radius:99px; font-size:24px; flex-shrink:0;
      }}

      /* WhatsApp Phone Mockup (Scenes 2 & 3) */
      .wa-phone {{
        margin-top:34px; width:880px; flex:1; max-height:1220px; background:#efeae2;
        border:14px solid #1e293b; border-radius:54px; overflow:hidden; position:relative;
        box-shadow:0 36px 84px rgba(0,0,0,0.5); display:flex; flex-direction:column;
      }}
      .wa-phone.light-shadow {{ box-shadow:0 34px 78px rgba(6,35,25,0.22); }}
      .wp-head {{
        background:#075e54; color:#fff; padding:28px 32px; display:flex; align-items:center; gap:20px;
      }}
      .wp-av {{
        width:74px; height:74px; border-radius:50%; background:#10b981;
        display:flex; align-items:center; justify-content:center; font-size:38px;
      }}
      .wp-head b {{ display:flex; align-items:center; gap:10px; font-size:34px; }}
      .vchk {{
        font-style:normal; background:#22c55e; color:#fff; width:30px; height:30px;
        border-radius:50%; font-size:20px; display:inline-flex; align-items:center; justify-content:center;
      }}
      .wp-head span {{ font-size:24px; color:#a7f3d0; }}
      .wp-body {{ padding:34px 30px; display:flex; flex-direction:column; gap:24px; flex:1; color:#062319; position:relative; }}
      .wm {{
        max-width:84%; padding:24px 28px; border-radius:26px; font-size:34px; line-height:1.35;
        font-weight:600; box-shadow:0 6px 14px rgba(0,0,0,0.08);
      }}
      .wm.user {{ align-self:flex-end; background:#d9fdd3; border-bottom-right-radius:6px; }}
      .wm.bot {{ align-self:flex-start; background:#fff; border-bottom-left-radius:6px; }}
      .wm.typing {{ position:absolute; left:30px; top:190px; z-index:5; }}
      .wm.typing span {{ letter-spacing:4px; color:#059669; font-weight:700; }}
      .bot-action-btn {{
        align-self:flex-start; background:#fff; color:#047857; border:3px solid #10b981;
        padding:24px 40px; border-radius:22px; font-size:36px; font-weight:700;
        box-shadow:0 12px 28px rgba(16,185,129,0.2);
      }}

      /* Cursor & Click Ripple */
      .tap-cursor {{
        position:absolute; left:270px; top:515px; font-size:74px; z-index:20;
        filter:drop-shadow(0 8px 16px rgba(0,0,0,0.35));
      }}
      .tap-ripple {{
        position:absolute; left:266px; top:509px; width:74px; height:74px;
        border-radius:50%; border:6px solid #10b981; background:rgba(16,185,129,0.32); z-index:19;
      }}
      .cur-doc {{ left:420px; top:280px; }}
      .rip-doc {{ left:416px; top:274px; }}
      .cur-slot {{ left:410px; top:605px; }}
      .rip-slot {{ left:406px; top:599px; }}

      /* Scene 3: Flow Cards */
      .flow-card {{
        background:#fff; border-radius:28px; padding:28px; box-shadow:0 10px 28px rgba(0,0,0,0.08);
        display:flex; flex-direction:column; gap:16px;
      }}
      .fc-lbl {{ font-size:28px; font-weight:700; color:#047857; }}
      .doc-opt {{
        background:#f8fafc; border:2px solid #e2e8f0; border-radius:20px; padding:24px 26px;
        font-size:32px; font-weight:700; display:flex; justify-content:space-between; align-items:center;
      }}
      .doc-opt.selected-target {{ background:#ecfdf5; border-color:#10b981; }}
      .doc-opt b {{
        width:44px; height:44px; border-radius:50%; background:#10b981; color:#fff;
        display:flex; align-items:center; justify-content:center; font-size:26px;
      }}
      .slot-row {{ display:flex; gap:16px; }}
      .slot-pill {{
        flex:1; background:#f8fafc; border:2px solid #cbd5e1; border-radius:18px;
        padding:22px 10px; text-align:center; font-size:30px; font-weight:700;
      }}
      .slot-pill.slot-target {{ background:#10b981; color:#fff; border-color:#059669; }}

      /* Scene 4: Confirm */
      .ticket-card {{
        margin-top:42px; width:100%; background:#fff; color:#062319; border-radius:38px;
        padding:46px 38px; text-align:center; box-shadow:0 32px 80px rgba(0,0,0,0.45);
        border:4px solid var(--neon);
      }}
      .tk-check {{
        width:116px; height:116px; border-radius:50%; background:linear-gradient(135deg, #10b981, #059669);
        color:#fff; font-size:66px; font-weight:700; display:flex; align-items:center;
        justify-content:center; margin:0 auto 22px auto; box-shadow:0 16px 38px rgba(16,185,129,0.4);
      }}
      .ticket-card h2 {{ font-size:48px; margin-bottom:10px; }}
      .tk-token {{
        display:inline-block; background:#ecfdf5; color:#047857; padding:10px 28px;
        border-radius:99px; font-size:30px; font-weight:700; margin-bottom:28px; border:2px solid #6ee7b7;
      }}
      .tk-rows {{ display:flex; flex-direction:column; gap:16px; text-align:left; }}
      .tk-rows div {{
        display:flex; justify-content:space-between; background:#f8fafc; padding:20px 24px;
        border-radius:18px; font-size:30px;
      }}
      .tk-rows span {{ color:#475569; font-weight:600; }}
      .reminder-pop {{
        margin-top:34px; width:100%; background:linear-gradient(90deg, #065f46, #0284c7);
        padding:26px 32px; border-radius:26px; display:flex; align-items:center; gap:22px;
        box-shadow:0 20px 48px rgba(0,0,0,0.35);
      }}
      .bell {{ font-size:50px; }}
      .reminder-pop b {{ display:block; font-size:32px; }}
      .reminder-pop span {{ font-size:24px; color:#e0f2fe; }}

      /* Scene 5: SMSPort Platform */
      .plat-window {{
        margin-top:34px; width:100%; background:#fff; border-radius:36px; padding:34px;
        border:3px solid rgba(16,185,129,0.3); box-shadow:0 32px 76px rgba(6,35,25,0.16);
      }}
      .pw-bar {{
        display:flex; justify-content:space-between; align-items:center;
        padding-bottom:22px; border-bottom:2px solid #f1f5f9; margin-bottom:24px;
      }}
      .pw-bar img {{ height:48px; }}
      .pw-tabs {{ display:flex; gap:10px; }}
      .pw-tabs span {{
        padding:10px 18px; border-radius:12px; font-size:22px; font-weight:700; color:#475569;
        background:#f1f5f9;
      }}
      .pw-tabs span.active {{ background:#10b981; color:#fff; }}
      .pw-section-lbl {{ font-size:28px; font-weight:700; color:#062319; margin-bottom:14px; }}
      .pw-table {{ display:flex; flex-direction:column; gap:14px; }}
      .pw-row {{
        background:#f8fafc; border:2px solid #e2e8f0; border-radius:20px; padding:22px 24px;
        display:flex; justify-content:space-between; align-items:center;
      }}
      .pw-row.new-row {{ background:#ecfdf5; border-color:#10b981; }}
      .pr-left b {{ display:block; font-size:32px; }}
      .pr-left span {{ font-size:24px; color:#475569; }}
      .pr-badge {{
        background:#e2e8f0; color:#334155; padding:10px 18px; border-radius:99px;
        font-size:22px; font-weight:700;
      }}
      .pr-badge.green {{ background:#10b981; color:#fff; }}
      .pw-chat-sync {{
        background:#f0fdf4; border:2px solid #bbf7d0; border-radius:22px; padding:24px;
      }}
      .pcs-head {{ display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; }}
      .pcs-head b {{ font-size:30px; }}
      .pcs-head span {{ font-size:22px; color:#047857; font-weight:700; }}
      .pcs-msg {{ font-size:26px; color:#334155; margin-bottom:14px; }}
      .pcs-tags {{ display:flex; gap:12px; }}
      .pcs-tags span {{
        background:#fff; color:#047857; padding:8px 16px; border-radius:99px;
        font-size:22px; font-weight:700; border:1px solid #6ee7b7;
      }}

      /* Scene 6: Stats */
      .stats-stage {{ width:100%; display:flex; flex-direction:column; gap:26px; margin-top:42px; }}
      .st-card {{
        background:rgba(255,255,255,0.08); border:2px solid rgba(52,211,153,0.42);
        border-radius:30px; padding:34px 36px;
      }}
      .st-top {{ display:flex; justify-content:space-between; align-items:center; margin-bottom:18px; }}
      .st-top span {{ font-size:36px; font-weight:700; }}
      .st-top b.neon-txt {{ font-size:54px; color:var(--neon); }}
      .st-bar-track {{ width:100%; height:24px; background:rgba(255,255,255,0.14); border-radius:99px; overflow:hidden; }}
      .st-bar {{ height:100%; background:linear-gradient(90deg, #34d399, #0ea5e9); border-radius:99px; }}
      .live-pulse-pill {{
        margin-top:16px; align-self:center; background:linear-gradient(90deg, #10b981, #0284c7);
        padding:20px 42px; border-radius:99px; font-size:34px; font-weight:700;
      }}

      /* Scene 7: CTA */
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
      .cta-sub {{ margin-top:20px; font-size:30px; font-weight:700; color:#a7f3d0; z-index:8; }}

      /* Kinetic Pop Captions */
      .kcap-wrap {{
        display:flex; align-items:flex-end; justify-content:center;
        padding:0 40px 84px 40px; pointer-events:none; z-index:40;
      }}
      .kcap {{
        background:rgba(4,26,19,0.92); color:#fff; padding:18px 36px; border-radius:22px;
        font-size:46px; font-weight:700; text-align:center; line-height:1.25;
        border:3px solid rgba(255,255,255,0.25); box-shadow:0 18px 44px rgba(0,0,0,0.45);
      }}
      .kcap.accent {{ background:linear-gradient(90deg, #059669, #0284c7); border-color:#a7f3d0; }}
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
print(f"Built 9:16 Clinic Booking Reel: {TOTAL}s, {len(timeline_scenes)} scenes -> {DEMO / 'index.html'}")

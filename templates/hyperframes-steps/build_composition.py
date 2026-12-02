"""TEMPLATE: HyperFrames "screenshot steps" video (title card, zoom + highlight per step, Hindi subtitles).

1. python make_voice.py  (edit SCENES text)   2. python build_composition.py (edit VISUALS)
3. cd demo && npx hyperframes render -o ../../../output/<name>.mp4
Run `npx hyperframes init demo --example blank --non-interactive --skip-skills` once first.
"""
import json, pathlib, shutil, html

ROOT = pathlib.Path(__file__).parent
DEMO = ROOT / "demo"
# Step screenshots: SmsPort-Studio/screens (the docs ones live in
# SehatMsg/apps/smsport-web/public/docs/screenshots and can be copied here).
SHOTS_SRC = pathlib.Path(__file__).resolve().parents[2] / "screens"
GAP = 0.5            # pause between scenes (s)
W, H = 1920, 1080
SHOT_W, SHOT_H = 1283, 552
FRAME_W = 1680
SCALE = FRAME_W / SHOT_W
FRAME_H = round(SHOT_H * SCALE)
FRAME_X = (W - FRAME_W) // 2
FRAME_Y = 150

# Screenshot + highlight box (in original screenshot pixels) for each scene.
VISUALS = {
    "inbox":    {"shot": "03-live-chat-inbox.png",       "box": (80, 112, 445, 174),  "step": 1, "title": "Live Chat खोलें"},
    "thread":   {"shot": "04-live-chat-thread.png",      "box": (455, 135, 1270, 540), "step": 2, "title": "Chat चुनें"},
    "reply":    {"shot": "04-live-chat-thread.png",      "box": (470, 422, 905, 528), "step": 3, "title": "Reply लिखें और भेजें"},
    "media":    {"shot": "05-live-chat-attachments.png", "box": (668, 2, 908, 416),   "step": 4, "title": "Photo या document भेजें"},
    "template": {"shot": "06-live-chat-template.png",    "box": (386, 55, 898, 463),  "step": 5, "title": "Template भेजें"},
    "assign":   {"shot": "07-live-chat-assign.png",      "box": (528, 128, 783, 326), "step": 6, "title": "Chat assign करें"},
}
TOTAL_STEPS = 6

scenes = json.loads((ROOT / "scenes.json").read_text(encoding="utf-8"))

(DEMO / "assets").mkdir(exist_ok=True)
(DEMO / "voice").mkdir(exist_ok=True)
for v in VISUALS.values():
    shutil.copy(SHOTS_SRC / v["shot"], DEMO / "assets" / v["shot"])
for s in scenes:
    shutil.copy(ROOT / s["audio"], DEMO / s["audio"])

t = 0.6  # short lead-in
elements, audio, captions, tweens = [], [], [], []
for i, s in enumerate(scenes):
    start, dur = t, s["duration"] + GAP
    sid = s["id"]
    audio.append(
        f'<audio id="vo-{sid}" src="{s["audio"]}" data-start="{start:.2f}" '
        f'data-duration="{s["duration"]:.2f}" data-track-index="2"></audio>')
    for j, sen in enumerate(s["sentences"]):
        cs = start + sen["start"]
        nxt = s["sentences"][j + 1]["start"] if j + 1 < len(s["sentences"]) else s["duration"]
        cd = max(0.6, nxt - sen["start"])
        captions.append(
            f'<div id="cap-{sid}-{j}" class="clip caption" data-start="{cs:.2f}" '
            f'data-duration="{cd:.2f}" data-track-index="3"><span>{html.escape(sen["text"])}</span></div>')
        tweens.append(f'tl.fromTo("#cap-{sid}-{j} span", {{opacity:0, y:12}}, {{opacity:1, y:0, duration:0.3, ease:"power2.out"}}, {cs:.2f});')

    if sid in VISUALS:
        v = VISUALS[sid]
        x0, y0, x1, y1 = v["box"]
        bx, by = x0 * SCALE, y0 * SCALE
        bw, bh = (x1 - x0) * SCALE, (y1 - y0) * SCALE
        ox = (bx + bw / 2) / FRAME_W * 100
        oy = (by + bh / 2) / FRAME_H * 100
        elements.append(f'''
      <div id="sc-{sid}" class="clip scene" data-start="{start:.2f}" data-duration="{dur:.2f}" data-track-index="1">
        <div class="stepchip"><b>Step {v["step"]}</b>&nbsp;/ {TOTAL_STEPS} · {html.escape(v["title"])}</div>
        <div class="frame">
          <div class="zoom" id="zm-{sid}" style="transform-origin:{ox:.1f}% {oy:.1f}%">
            <img src="assets/{v["shot"]}" alt="" />
            <div class="hl" id="hl-{sid}" style="left:{bx:.0f}px;top:{by:.0f}px;width:{bw:.0f}px;height:{bh:.0f}px"></div>
          </div>
        </div>
      </div>''')
        tweens.append(f'tl.fromTo("#sc-{sid} .frame", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:0.5, ease:"power3.out"}}, {start:.2f});')
        tweens.append(f'tl.fromTo("#sc-{sid} .stepchip", {{opacity:0, x:-20}}, {{opacity:1, x:0, duration:0.4, ease:"power2.out"}}, {start + 0.15:.2f});')
        tweens.append(f'tl.fromTo("#zm-{sid}", {{scale:1}}, {{scale:1.14, duration:{dur:.2f}, ease:"sine.inOut"}}, {start:.2f});')
        tweens.append(f'tl.fromTo("#hl-{sid}", {{opacity:0, scale:1.08}}, {{opacity:1, scale:1, duration:0.45, ease:"back.out(2)"}}, {start + 1.2:.2f});')
    else:
        title = "Live Chat से customer को reply कैसे करें" if sid == "intro" else "अब आप तैयार हैं!"
        sub = "SMSPort · Step-by-step guide" if sid == "intro" else "smsport.in"
        elements.append(f'''
      <div id="sc-{sid}" class="clip scene card" data-start="{start:.2f}" data-duration="{dur:.2f}" data-track-index="1">
        <div class="brand">SMSPort</div>
        <h1>{html.escape(title)}</h1>
        <p>{html.escape(sub)}</p>
      </div>''')
        tweens.append(f'tl.fromTo("#sc-{sid} .brand", {{opacity:0, y:-16}}, {{opacity:1, y:0, duration:0.5, ease:"power2.out"}}, {start:.2f});')
        tweens.append(f'tl.fromTo("#sc-{sid} h1", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.6, ease:"power3.out"}}, {start + 0.2:.2f});')
        tweens.append(f'tl.fromTo("#sc-{sid} p", {{opacity:0}}, {{opacity:1, duration:0.5}}, {start + 0.6:.2f});')
    t = start + dur

TOTAL = round(t, 2)

page = f'''<!doctype html>
<html lang="hi" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family:"SMS Hindi"; src:url("assets/fonts/Nirmala.ttc"); font-weight:400 700; }}
      :root {{ --ground:#0b1f17; --ink:#ffffff; --brand:#10b981; --muted:#a7c4b8;
               --font-display:"SMS Hindi",sans-serif; }}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:{W}px; height:{H}px; overflow:hidden;
        background: radial-gradient(1200px 700px at 20% 10%, #12352a 0%, var(--ground) 60%); }}
      #root {{ width:100%; height:100%; position:relative; font-family:var(--font-display); color:var(--ink); }}
      .clip {{ position:absolute; inset:0; }}
      .scene .frame {{ position:absolute; left:{FRAME_X}px; top:{FRAME_Y}px; width:{FRAME_W}px; height:{FRAME_H}px;
        border-radius:14px; overflow:hidden; background:#fff;
        box-shadow:0 30px 80px rgba(0,0,0,.45), 0 0 0 1px rgba(255,255,255,.08); }}
      .zoom {{ position:absolute; inset:0; }}
      .zoom img {{ width:{FRAME_W}px; height:{FRAME_H}px; display:block; }}
      .hl {{ position:absolute; border:4px solid var(--brand); border-radius:12px;
        box-shadow:0 0 0 9999px rgba(11,31,23,.28), 0 0 24px rgba(16,185,129,.8); }}
      .stepchip {{ position:absolute; left:{FRAME_X}px; top:72px; font-size:30px; color:var(--muted); }}
      .stepchip b {{ color:var(--brand); }}
      .caption {{ display:flex; align-items:flex-end; justify-content:center; padding-bottom:34px; }}
      .caption span {{ max-width:1500px; text-align:center; font-size:38px; line-height:1.45; font-weight:600;
        background:rgba(0,0,0,.62); padding:12px 28px; border-radius:12px; }}
      .card {{ display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; gap:26px; }}
      .card .brand {{ font-size:40px; font-weight:700; color:var(--brand); letter-spacing:.02em; }}
      .card h1 {{ font-size:76px; font-weight:700; max-width:1500px; line-height:1.3; }}
      .card p {{ font-size:34px; color:var(--muted); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
      {"".join(elements)}
      {"".join(captions)}
      {"".join(audio)}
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
print("total duration", TOTAL, "s;", len(elements), "scenes;", len(captions), "captions")

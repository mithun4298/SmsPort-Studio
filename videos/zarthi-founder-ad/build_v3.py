"""Zarthi v3: "Your website looks great. But is it converting?" (58s, captions + music).

Presenter beats (hook + CTA) are text-led; swap in presenter footage later.
Usage: python videos/zarthi-founder-ad/build_v3.py music.mp3
"""
import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
DEMO = HERE / "demo"
W, H = 1080, 1920
S = {
    "hook": (0.0, 3.6), "funnel": (3.6, 3.4), "problems": (7.0, 8.0), "solution": (15.0, 9.4),
    "services": (24.4, 13.6), "payz": (38.0, 12.0), "cta": (50.0, 8.6),
}
TOTAL = 58.6
tw, audio = [], []
SFX_DUR = {"pop": 0.2, "pop_soft": 0.2, "pluck": 0.11, "click": 0.05, "tick": 0.05, "toggle": 0.14, "switch": 0.62,
           "swoosh_in": 0.39, "swoosh_out": 0.38, "ding": 0.71, "confirm": 0.56, "error": 0.1, "scroll": 1.01}


def sfx(name, t, vol=0.4):
    audio.append(f'<audio id="sfx-{len(audio)}" src="assets/sfx/{name}.mp3" data-start="{t:.2f}" '
                 f'data-duration="{SFX_DUR[name]:.2f}" data-volume="{vol}" data-track-index="{4 + len(audio) % 3}"></audio>')


def T(sel, frm, to, t):
    tw.append(f'tl.fromTo("{sel}", {frm}, {to}, {t:.2f});')


def TO(sel, to, t):
    tw.append(f'tl.to("{sel}", {to}, {t:.2f});')


def words(prefix, text, t0, step=0.13):
    out = []
    for i, w in enumerate(text.split()):
        cls = "kw"
        if w.startswith("*") and w.endswith("*"):
            w, cls = w.strip("*"), "kw it"
        elif w.startswith("!") and w.endswith("!"):
            w, cls = w.strip("!"), "kw red"
        wid = f"{prefix}{i}"
        out.append(f'<span id="{wid}" class="{cls}">{w}</span>')
        T(f"#{wid}", "{opacity:0, y:20}", '{opacity:1, y:0, duration:0.3, ease:"power3.out"}', t0 + i * step)
    return " ".join(out)


def caps(sid, items):
    """items: list of (text, t_in, t_out) -> stacked-in-place caption pills."""
    out = []
    for i, (txt, a, b) in enumerate(items):
        pid = f"cap-{sid}-{i}"
        T(f"#{pid}", "{opacity:0, scale:0.9}", '{opacity:1, scale:1, duration:0.18, ease:"power2.out"}', a)
        TO(f"#{pid}", "{opacity:0, duration:0.12}", b)
        out.append(f'<div class="cap" id="{pid}"><span>{txt}</span></div>')
    return "".join(out)


def scene(sid, inner, cls=""):
    st, du = S[sid]
    T(f"#sc-{sid}", "{opacity:0}", "{opacity:1, duration:0.22}", st)
    TO(f"#sc-{sid}", "{opacity:0, duration:0.2}", st + du - 0.2)
    dark = "dark" in cls or "sun" in cls
    logo = "zarthi-logo-white.png" if dark else "zarthi-logo-dark.png"
    top = "" if sid == "cta" else f'<div class="top-logo"><img src="assets/img/{logo}" alt="Zarthi"/></div>'
    return (f'<div id="sc-{sid}" class="clip scene {cls}" data-start="{st:.2f}" data-duration="{du:.2f}" '
            f'data-track-index="1">{top}{inner}</div>')


def messy_site(cls=""):
    nav = "".join(f"<span>{n}</span>" for n in ["Home", "About", "Services", "Solutions", "Industries", "Resources", "Blog", "Careers", "More ▾"])
    return f'''<div class="win site messy {cls}"><div class="win-dots"><i></i><i></i><i></i></div>
  <div class="m-nav">{nav}</div>
  <div class="m-hero"><div class="m-h1">Innovative Synergistic Digital Solutions For Tomorrow</div>
    <div class="m-btns"><span>Learn more</span><span>Read more</span><span>Know more</span></div></div>
  <div class="m-form"><b>Request info</b><i></i><i></i><i></i><i></i><i></i><i class="s"></i><small>Step 1 of 5</small></div>
</div>'''


def clean_site(cls=""):
    return f'''<div class="win site clean {cls}"><div class="win-dots"><i></i><i></i><i></i></div>
  <div class="c-nav"><b>Brand</b><span>Product</span><span>Pricing</span><em>Get started</em></div>
  <div class="c-hero"><div class="c-h1">Run your business<br/>in one simple place.</div><div class="c-sub">Clear value. One next step.</div>
    <div class="c-cta">Start free trial</div></div>
  <div class="c-row"><i></i><i></i><i></i></div>
</div>'''


sc = []

# 1 HOOK -------------------------------------------------------------------
st, du = S["hook"]
h1 = words("hk1", "Your website looks great.", st + 0.15, 0.14)
h2 = words("hk2", "But is it", st + 1.2, 0.14)
sc.append(scene("hook", f'''
<div class="stack">
  <div class="headline xl">{h1}</div>
  <div class="headline xl">{h2} <span class="punch" id="punch">converting?</span></div>
</div>''', "sun"))
T("#punch", "{opacity:0, scale:0.6}", '{opacity:1, scale:1.18, duration:0.22, ease:"power3.out"}', st + 1.65)
TO("#punch", '{scale:1, duration:0.35, ease:"power2.out"}', st + 2.2)
T("#sc-hook .stack", "{scale:1}", '{scale:1.08, duration:0.3, ease:"power2.out"}', st + 1.65)
sfx("pop", st + 0.15, 0.3)
sfx("error", st + 1.65, 0.55)

# 2 ANALYTICS FUNNEL -------------------------------------------------------
st, du = S["funnel"]
stages = [("Visited", 100), ("Explored", 62), ("Showed interest", 34), ("Became customers", 6)]
rows = "".join(f'<div class="fn-row"><div class="fn-top"><span>{a}</span></div><div class="fn-track"><i class="fn-bar fb{i}{" bad" if i == 4 else ""}" style="width:{p}%"></i></div></div>'
               for i, (a, p) in enumerate(stages, 1))
sc.append(scene("funnel", f'''
<div class="stack">
  <div class="win fn-card"><div class="win-dots"><i></i><i></i><i></i></div><div class="win-title">Website analytics · visitor journey</div>{rows}
  <div class="drop-ring"></div><div class="fn-note">Where do they drop off?</div></div>
</div>
{caps("funnel", [("traffic aa raha hai... customers nahi", st + 1.6, st + du - 0.1)])}'''))
T("#sc-funnel .fn-card", "{opacity:0, y:40}", '{opacity:1, y:0, duration:0.35, ease:"power3.out"}', st + 0.05)
for i in range(1, 5):
    T(f"#sc-funnel .fb{i}", "{scaleX:0}", '{scaleX:1, duration:0.4, ease:"power2.out"}', st + 0.3 + i * 0.2)
    sfx("tick", st + 0.3 + i * 0.2, 0.3)
T("#sc-funnel .drop-ring", "{opacity:0, scale:1.5}", '{opacity:1, scale:1, duration:0.3, ease:"back.out(2)"}', st + 1.4)
T("#sc-funnel .fn-note", "{opacity:0, y:10}", "{opacity:1, y:0, duration:0.25}", st + 1.6)
sfx("error", st + 1.4, 0.45)

# 3 PROBLEMS ---------------------------------------------------------------
st, du = S["problems"]
p_items = [("Confusing navigation.", "pm1"), ("Complicated forms.", "pm2"), ("Unclear CTAs.", "pm3"), ("Lost conversions.", "pm4")]
sc.append(scene("problems", f'''
<div class="stack">
  <div class="headline md">{words("pb", "What's quietly costing you *customers?*", st + 0.15, 0.12)}</div>
  <div class="site-wrap">{messy_site()}
    <div class="mark pm1"></div><div class="mark pm2"></div><div class="mark pm3"></div>
    <div class="leave">✕ Visitor left</div>
    <svg class="cursor c3" viewBox="0 0 24 24" width="64" height="64"><path d="M5 3l14 8-6 1.5L10 19z" fill="#262626" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/></svg>
  </div>
</div>
{caps("problems", [(t, st + 1.3 + i * 1.6, st + 1.3 + (i + 1) * 1.6 - 0.05) for i, (t, _) in enumerate(p_items[:3])] + [(p_items[3][0], st + 6.1, st + du - 0.1)])}'''))
T("#sc-problems .site", "{opacity:0, y:40}", '{opacity:1, y:0, duration:0.4, ease:"power3.out"}', st + 0.5)
T("#sc-problems .cursor", "{opacity:0, x:700, y:120}", '{opacity:1, x:560, y:60, duration:0.5}', st + 1.0)
for i, (tx, ty) in enumerate([(520, 60), (640, 520), (300, 330)], 1):
    t = st + 1.3 + (i - 1) * 1.6
    TO("#sc-problems .cursor", f'{{x:{tx}, y:{ty}, duration:0.5, ease:"power2.inOut"}}', t - 0.4)
    T(f"#sc-problems .pm{i}", "{opacity:0, scale:1.6}", '{opacity:1, scale:1, duration:0.3, ease:"back.out(2)"}', t)
    sfx("error", t, 0.4)
TO("#sc-problems .site", '{opacity:0.45, duration:0.4}', st + 6.0)
T("#sc-problems .leave", "{opacity:0, scale:0.6}", '{opacity:1, scale:1, duration:0.3, ease:"back.out(2)"}', st + 6.1)
TO("#sc-problems .cursor", '{x:960, y:-40, opacity:0, duration:0.5, ease:"power2.in"}', st + 6.0)
sfx("swoosh_out", st + 6.0, 0.4)

# 4 SOLUTION: before -> after ---------------------------------------------
st, du = S["solution"]
sc.append(scene("solution", f'''
<div class="stack">
  <div class="head-swap tall"><div class="headline md hs1">{words("so1", "UI/UX is more than just *good* *design.*", st + 0.15, 0.12)}</div>
    <div class="headline md hs2">{words("so2", "It's about better *user* *experiences.*", st + 5.0, 0.12)}</div></div>
  <div class="ba">
    <div class="ba-before">{messy_site("small")}<div class="ba-tag bad">Before</div></div>
    <div class="ba-after">{clean_site()}<div class="ba-tag good">After</div></div>
    <div class="ba-line"></div>
  </div>
  <div class="chips3"><span>Simpler</span><span>Smarter</span><span>More intuitive</span></div>
</div>
{caps("solution", [("har interaction simple aur smart", st + 3.2, st + 5.0)])}'''))
T("#sc-solution .ba", "{opacity:0, y:40}", '{opacity:1, y:0, duration:0.4, ease:"power3.out"}', st + 0.6)
T("#sc-solution .ba-after", "{width:0}", '{width:860, duration:1.1, ease:"power3.inOut"}', st + 1.6)
T("#sc-solution .ba-line", "{x:0}", '{x:860, duration:1.1, ease:"power3.inOut"}', st + 1.6)
TO("#sc-solution .ba-line", "{opacity:0, duration:0.2}", st + 2.75)
sfx("swoosh_in", st + 1.6, 0.45)
TO("#sc-solution .hs1", "{opacity:0, y:-20, duration:0.25}", st + 4.8)
T("#sc-solution .chips3 span", "{opacity:0, y:20, scale:0.85}", '{opacity:1, y:0, scale:1, duration:0.3, stagger:0.3, ease:"back.out(1.8)"}', st + 6.2)
for i in range(3):
    sfx("pluck", st + 6.2 + i * 0.3, 0.38)

# 5 SERVICES ---------------------------------------------------------------
st, du = S["services"]
services = ["Website UI/UX Design", "Web Application Design", "Mobile App UI/UX", "SaaS Product Design",
            "UX Research & Prototyping", "Design Systems & Optimisation"]
svc = "".join(f'<div class="svc s{i}"><span class="svc-n">0{i}</span><b>{n.replace("&", "&amp;")}</b></div>' for i, n in enumerate(services, 1))
sc.append(scene("services", f'''
<div class="stack">
  <div class="headline md">{words("sv", "Design that *works* for your business.", st + 0.15, 0.12)}</div>
  <div class="svc-stage">
    <div class="devs">
      <div class="lap"><div class="lap-scr"><div class="ds-side"></div><div class="ds-main"><i></i><i></i><i class="w"></i></div></div><div class="lap-base"></div></div>
      <div class="phone mini"><div class="ph-notch"></div><div class="ph-screen"><div class="ph-hero"></div><div class="ph-t">Your orders</div><div class="ph-l"></div><div class="ph-l s"></div><div class="ph-cta">Track</div></div></div>
    </div>
    <div class="svc-list">{svc}</div>
  </div>
  <div class="svc-foot">Websites · Web Apps · Mobile Apps · SaaS Products</div>
</div>
{caps("services", [("startups se enterprises tak", st + 10.6, st + du - 0.1)])}'''))
T("#sc-services .devs", "{opacity:0, y:50}", '{opacity:1, y:0, duration:0.5, ease:"power3.out"}', st + 0.8)
tw.append(f'tl.fromTo("#sc-services .devs", {{rotation:-2}}, {{rotation:2, duration:{du - 1:.2f}, ease:"sine.inOut"}}, {st + 0.8:.2f});')
for i in range(1, 7):
    t = st + 1.5 + (i - 1) * 1.5
    T(f"#sc-services .s{i}", "{opacity:0, x:40}", '{opacity:1, x:0, duration:0.35, ease:"power3.out"}', t)
    T(f"#sc-services .s{i}", "{scale:1}", '{scale:1.04, duration:0.2}', t)
    TO(f"#sc-services .s{i}", "{scale:1, duration:0.25}", t + 1.2)
    sfx("pop_soft", t, 0.32)
T("#sc-services .svc-foot", "{opacity:0, y:14}", "{opacity:1, y:0, duration:0.4}", st + 10.4)

# 6 PAYZ -------------------------------------------------------------------
st, du = S["payz"]
sc.append(scene("payz", f'''
<div class="stack">
  <div class="headline md">{words("pz", "And here's something *different.*", st + 0.15, 0.13)}</div>
  <div class="pz-stage">
    <div class="pz-old">
      <div class="pz-label">TRADITIONAL MODEL</div>
      <div class="pz-big">Large fixed monthly commitments</div>
      <div class="pz-bills"><span>₹ Jan</span><span>₹ Feb</span><span>₹ Mar</span><span>₹ Apr</span></div>
      <div class="pz-x"></div>
    </div>
    <div class="pz-new">
      <div class="pz-label y">ZARTHI PAYZ</div>
      <div class="pz-hero">PAY AS<br/>YOU GO.</div>
      <div class="pz-rows"><span>✓ Pay for the work delivered</span><span>✓ No oversized fixed commitments</span><span>✓ Flexible access to experts</span></div>
    </div>
  </div>
</div>
{caps("payz", [("no oversized fixed commitments", st + 2.2, st + 4.3), ("pay for the work delivered", st + 7.2, st + 9.4), ("Zarthi PAYZ: pay as you go", st + 9.5, st + du - 0.1)])}'''))
T("#sc-payz .pz-old", "{opacity:0, y:40}", '{opacity:1, y:0, duration:0.4, ease:"power3.out"}', st + 1.0)
T("#sc-payz .pz-bills span", "{opacity:0, y:20}", '{opacity:1, y:0, duration:0.25, stagger:0.15}', st + 1.4)
T("#sc-payz .pz-x", "{scaleX:0}", '{scaleX:1, duration:0.35, ease:"power2.out"}', st + 3.0)
sfx("error", st + 3.0, 0.45)
T("#sc-payz .pz-new", "{width:0}", '{width:880, duration:0.7, ease:"power3.inOut"}', st + 4.4)
sfx("swoosh_in", st + 4.4, 0.5)
T("#sc-payz .pz-hero", "{opacity:0, scale:0.7}", '{opacity:1, scale:1, duration:0.5, ease:"back.out(1.8)"}', st + 5.1)
sfx("ding", st + 5.15, 0.45)
T("#sc-payz .pz-rows span", "{opacity:0, x:-30}", '{opacity:1, x:0, duration:0.3, stagger:0.35, ease:"power3.out"}', st + 6.2)
for i in range(3):
    sfx("toggle", st + 6.2 + i * 0.35, 0.38)

# 7 CTA --------------------------------------------------------------------
st, du = S["cta"]
sc.append(scene("cta", f'''
<div class="stack center">
  <div class="headline light md">{words("ct", "Ready to improve your digital *experience?*", st + 0.15, 0.12)}</div>
  <div class="lets">Let's talk.</div>
  <div class="lk-a"><img src="assets/img/zarthi-logo-dark.png" alt="Zarthi"/></div>
  <div class="lk-b">PAYZ · Pay As You Go</div>
  <div class="cta-btn">CONTACT US</div>
  <div class="url">zarthi.com</div>
</div>''', "dark"))
T("#sc-cta .lets", "{opacity:0, scale:0.8}", '{opacity:1, scale:1, duration:0.4, ease:"back.out(2)"}', st + 1.4)
T("#sc-cta .lk-a", "{opacity:0, y:30}", '{opacity:1, y:0, duration:0.4, ease:"power3.out"}', st + 2.2)
T("#sc-cta .lk-b", "{opacity:0, y:30}", '{opacity:1, y:0, duration:0.4, ease:"power3.out"}', st + 2.6)
T("#sc-cta .cta-btn", "{opacity:0, y:30}", '{opacity:1, y:0, duration:0.4, ease:"back.out(1.6)"}', st + 3.1)
T("#sc-cta .url", "{opacity:0}", "{opacity:1, duration:0.4}", st + 3.5)
TO("#sc-cta .cta-btn", "{scale:0.95, duration:0.1}", st + 4.2)
TO("#sc-cta .cta-btn", '{scale:1, duration:0.2, ease:"back.out(2)"}', st + 4.3)
sfx("pop", st + 1.4, 0.35)
sfx("pop", st + 2.2, 0.35)
sfx("click", st + 4.2, 0.6)
sfx("confirm", st + 4.3, 0.35)

music_html = ""
if len(sys.argv) > 1:
    for old in (DEMO / "assets" / "music").glob("*.mp3"):
        old.unlink()
    shutil.copy(sys.argv[1], DEMO / "assets" / "music" / "bed.mp3")
    music_html = (f'<audio id="bg-music" src="assets/music/bed.mp3" data-start="0" data-duration="{TOTAL}" '
                  f'data-volume="0.55" data-fade-in="0.3" data-fade-out="1.8" data-track-index="0"></audio>')

CSS = "".join((HERE / f).read_text(encoding="utf-8") for f in ("style.css", "style_v2.css", "style_v3.css"))
doc = f'''<!doctype html>
<html lang="en" data-resolution="portrait">
<head><meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<script src="assets/js/gsap.min.js"></script><style>{CSS}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}" data-fps="30">
  <div class="bg v2"></div>
  {"".join(sc)}
  {music_html}
  {"".join(audio)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tw)}
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body></html>
'''
(DEMO / "index.html").write_text(doc, encoding="utf-8")
print(f"Built v3 {TOTAL}s, {len(audio)} SFX, music={'yes' if music_html else 'no'}")

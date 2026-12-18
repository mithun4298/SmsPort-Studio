"""Zarthi founder-focused 9:16 ad (text + music + SFX). Builds demo/index.html.

Usage:
  python videos/zarthi-founder-ad/build.py [music.mp3]
  cd videos/zarthi-founder-ad/demo && npx hyperframes render -q looks -o ../../../output/zarthi-founder-ad.mp4
"""
import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
DEMO = HERE / "demo"
W, H = 1080, 1920

# scene timings (start, duration)
S = {
    "hook": (0.0, 4.8),
    "trust": (4.8, 5.0),
    "senior": (9.8, 6.4),
    "flow": (16.2, 7.0),
    "payx": (23.2, 4.4),
    "cta": (27.6, 4.4),
}
TOTAL = 32.0

tw: list[str] = []
audio: list[str] = []
SFX_DUR = {"pop": 0.2, "pop_soft": 0.2, "pluck": 0.11, "click": 0.05, "tick": 0.05, "switch": 0.62,
           "toggle": 0.14, "swoosh_in": 0.39, "swoosh_out": 0.38, "open": 0.32, "ding": 0.71, "confirm": 0.56,
           "error": 0.1}


def sfx(name, t, vol=0.4):
    audio.append(f'<audio id="sfx-{len(audio)}" src="assets/sfx/{name}.mp3" data-start="{t:.2f}" '
                 f'data-duration="{SFX_DUR[name]:.2f}" data-volume="{vol}" data-track-index="{4 + len(audio) % 3}"></audio>')


def T(sel, frm, to, t):
    tw.append(f'tl.fromTo("{sel}", {frm}, {to}, {t:.2f});')


def words(prefix, text, t0, step=0.16):
    """'plain *italic*' -> staggered spans; *x* = serif-italic accent."""
    out = []
    for i, w in enumerate(text.split()):
        cls = "kw"
        if w.startswith("*") and w.endswith("*"):
            w, cls = w.strip("*"), "kw it"
        wid = f"{prefix}{i}"
        out.append(f'<span id="{wid}" class="{cls}">{w}</span>')
        T(f"#{wid}", "{opacity:0, y:22}", '{opacity:1, y:0, duration:0.34, ease:"power3.out"}', t0 + i * step)
    return " ".join(out)


def scene(sid, inner, cls=""):
    st, du = S[sid]
    T(f"#sc-{sid}", "{opacity:0}", "{opacity:1, duration:0.30}", st)
    tw.append(f'tl.to("#sc-{sid}", {{opacity:0, duration:0.25}}, {st + du - 0.25:.2f});')
    logo = "zarthi-logo-white.png" if "dark" in cls else "zarthi-logo-dark.png"
    top = "" if sid == "cta" else f'<div class="top-logo"><img src="assets/img/{logo}" alt="Zarthi"/></div>'
    return (f'<div id="sc-{sid}" class="clip scene {cls}" data-start="{st:.2f}" data-duration="{du:.2f}" '
            f'data-track-index="1">{top}{inner}</div>')


scenes = []

# 1. HOOK (dark) ------------------------------------------------------------
st, _ = S["hook"]
h1 = words("h1w", "The wrong designer doesn't just cost money.", st + 0.25, 0.14)
h2 = words("h2w", "It costs you a *launch.*", st + 1.9, 0.18)
scenes.append(scene("hook", f'''
<div class="stack">
  <div class="eyebrow light">FOR FOUNDERS &amp; PRODUCT LEADERS</div>
  <div class="headline light">{h1}</div>
  <div class="roadmap">
    <div class="rm-row"><span class="rm-dot done"></span><span>Research</span><b class="ok">Done</b></div>
    <div class="rm-row"><span class="rm-dot done"></span><span>Design handoff</span><b class="warn">3 revisions late</b></div>
    <div class="rm-row launch"><span class="rm-dot"></span><span>Public launch</span><b class="date">Mar 14</b>
      <div class="strike"></div><div class="circle"></div></div>
    <div class="delayed">DELAYED</div>
  </div>
  <div class="headline light sub">{h2}</div>
</div>''', "dark"))
T("#sc-hook .eyebrow", "{opacity:0, y:-12}", "{opacity:1, y:0, duration:0.4}", st + 0.1)
T("#sc-hook .roadmap", "{opacity:0, y:40, scale:0.96}", '{opacity:1, y:0, scale:1, duration:0.5, ease:"power3.out"}', st + 1.1)
T("#sc-hook .rm-row", "{opacity:0, x:-24}", '{opacity:1, x:0, duration:0.3, stagger:0.15}', st + 1.25)
T("#sc-hook .circle", "{opacity:0, scale:0.4}", '{opacity:1, scale:1, duration:0.4, ease:"back.out(2)"}', st + 2.5)
T("#sc-hook .strike", "{scaleX:0}", '{scaleX:1, duration:0.35, ease:"power2.out"}', st + 2.8)
T("#sc-hook .delayed", "{opacity:0, scale:1.6, rotation:-14}", '{opacity:1, scale:1, rotation:-8, duration:0.3, ease:"back.out(2)"}', st + 3.1)
sfx("pop_soft", st + 1.15, 0.3)
sfx("tick", st + 2.5, 0.5)
sfx("error", st + 3.1, 0.45)

# 2. TRUST ------------------------------------------------------------------
st, _ = S["trust"]
t1 = words("t1w", "Founders don't need more portfolios.", st + 0.2, 0.14)
t2 = words("t2w", "They need a designer they can *trust* with the product.", st + 2.4, 0.13)
cards = "".join(f'<div class="pf pf{i}"><div class="pf-img g{i}"></div><div class="pf-l"></div><div class="pf-l s"></div></div>' for i in range(1, 6))
scenes.append(scene("trust", f'''
<div class="stack">
  <div class="headline">{t1}</div>
  <div class="pf-stage">{cards}<div class="shield"><svg viewBox="0 0 24 24" width="120" height="120" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg></div></div>
  <div class="headline sm">{t2}</div>
</div>'''))
for i in range(1, 6):
    rot = (i - 3) * 7
    T(f"#sc-trust .pf{i}", "{opacity:0, y:120, rotation:0}", f'{{opacity:1, y:0, rotation:{rot}, x:{(i - 3) * 95}, duration:0.45, ease:"power3.out"}}', st + 0.5 + i * 0.12)
    tw.append(f'tl.to("#sc-trust .pf{i}", {{opacity:0.0, scale:0.8, x:0, rotation:0, duration:0.4, ease:"power2.in"}}, {st + 2.2:.2f});')
    sfx("pop_soft", st + 0.5 + i * 0.12, 0.18)
T("#sc-trust .shield", "{opacity:0, scale:0.3}", '{opacity:1, scale:1, duration:0.5, ease:"back.out(1.8)"}', st + 2.6)
sfx("swoosh_out", st + 2.2, 0.35)
sfx("confirm", st + 2.65, 0.4)

# 3. SENIOR PROCESS ---------------------------------------------------------
st, _ = S["senior"]
s1 = words("s1w", "Senior designers start with", st + 0.2, 0.14)
s2 = words("s2w", "*your* *users,* *your* *business,* *your* *goals.*", st + 0.85, 0.14)
chips = "".join(f'<div class="chip c{i}">{n}</div>' for i, n in enumerate(["Users", "Business", "Goals"], 1))
nodes = "".join(f'<div class="node n{i}"><b>{n}</b></div>' for i, n in enumerate(["Discover", "Sign up", "First value", "Upgrade"], 1))
scenes.append(scene("senior", f'''
<div class="stack">
  <div class="eyebrow">STRATEGY BEFORE PIXELS</div>
  <div class="headline">{s1}<br/>{s2}</div>
  <div class="chips">{chips}</div>
  <div class="board">
    <div class="board-tag">User journey</div>
    <div class="journey">{nodes}</div>
    <div class="wires">
      <div class="wf"><div class="wf-h"></div><div class="wf-b"></div><div class="wf-l"></div><div class="wf-l s"></div><div class="wf-btn"></div></div>
      <div class="wf"><div class="wf-h"></div><div class="wf-l"></div><div class="wf-grid"><i></i><i></i><i></i><i></i></div><div class="wf-btn"></div></div>
      <div class="wf"><div class="wf-h"></div><div class="wf-b tall"></div><div class="wf-l"></div><div class="wf-btn"></div></div>
    </div>
  </div>
</div>'''))
T("#sc-senior .eyebrow", "{opacity:0}", "{opacity:1, duration:0.3}", st + 0.1)
for i in range(1, 4):
    T(f"#sc-senior .c{i}", "{opacity:0, y:20, scale:0.8}", '{opacity:1, y:0, scale:1, duration:0.32, ease:"back.out(1.8)"}', st + 2.0 + i * 0.2)
    sfx("pluck", st + 2.0 + i * 0.2, 0.35)
T("#sc-senior .board", "{opacity:0, y:50}", '{opacity:1, y:0, duration:0.45, ease:"power3.out"}', st + 2.8)
for i in range(1, 5):
    T(f"#sc-senior .n{i}", "{opacity:0, scale:0.6}", '{opacity:1, scale:1, duration:0.3, ease:"back.out(2)"}', st + 3.1 + i * 0.22)
    sfx("tick", st + 3.1 + i * 0.22, 0.35)
tw.append(f'tl.to("#sc-senior .journey", {{opacity:0, y:-30, duration:0.35}}, {st + 4.6:.2f});')
T("#sc-senior .wf", "{opacity:0, y:40, scale:0.9}", '{opacity:1, y:0, scale:1, duration:0.4, stagger:0.15, ease:"power3.out"}', st + 4.75)
sfx("swoosh_in", st + 4.7, 0.35)

# 4. FIRST FLOW ON US -------------------------------------------------------
st, _ = S["flow"]
f1 = words("f1w", "Your first user flow is *on* *us.*", st + 0.2, 0.15)
f2 = words("f2w", "See the thinking and the quality before you commit.", st + 4.3, 0.12)
screens = [
    ("Onboarding", '<div class="ph-hero"></div><div class="ph-t">Welcome to your workspace</div><div class="ph-l"></div><div class="ph-l s"></div><div class="ph-cta">Get started</div>'),
    ("Dashboard", '<div class="ph-t">Good morning, Aisha</div><div class="ph-kpis"><i><b>₹4.2L</b>Revenue</i><i><b>+18%</b>Growth</i></div><div class="ph-chart"><i style="height:40%"></i><i style="height:62%"></i><i style="height:48%"></i><i style="height:80%"></i><i style="height:92%"></i></div><div class="ph-l"></div>'),
    ("Checkout", '<div class="ph-t">Confirm your plan</div><div class="ph-card"><span>Pro plan</span><b>₹2,499</b></div><div class="ph-l"></div><div class="ph-l s"></div><div class="ph-cta">Pay securely</div>'),
]
phones = "".join(f'<div class="phone p{i}"><div class="ph-notch"></div><div class="ph-screen">{body}</div><div class="ph-label">{name}</div></div>'
                 for i, (name, body) in enumerate(screens, 1))
scenes.append(scene("flow", f'''
<div class="stack">
  <div class="headline">{f1}</div>
  <div class="flow-row">{phones}<div class="arrow a1">→</div><div class="arrow a2">→</div></div>
  <div class="badge-free">First flow · Free</div>
  <div class="headline sm">{f2}</div>
</div>'''))
for i in range(1, 4):
    T(f"#sc-flow .p{i}", "{opacity:0, y:80, scale:0.9}", '{opacity:1, y:0, scale:1, duration:0.5, ease:"power3.out"}', st + 1.2 + (i - 1) * 0.6)
    sfx("pop", st + 1.2 + (i - 1) * 0.6, 0.3)
T("#sc-flow .a1", "{opacity:0, x:-14}", "{opacity:1, x:0, duration:0.3}", st + 1.65)
T("#sc-flow .a2", "{opacity:0, x:-14}", "{opacity:1, x:0, duration:0.3}", st + 2.25)
T("#sc-flow .ph-chart i", "{scaleY:0}", '{scaleY:1, duration:0.5, stagger:0.08, ease:"power2.out"}', st + 2.0)
T("#sc-flow .badge-free", "{opacity:0, scale:1.5, rotation:-10}", '{opacity:1, scale:1, rotation:-3, duration:0.4, ease:"back.out(2.2)"}', st + 3.3)
sfx("ding", st + 3.3, 0.4)

# 5. PAYX (dark interrupt) --------------------------------------------------
st, _ = S["payx"]
x1 = words("x1w", "Then continue with *Zarthi* *PayX.*", st + 0.15, 0.13)
rows = [("Pay as you go", "Only for work delivered"), ("₹0 upfront", "No advance, no retainer"), ("No lock-in", "Jitna kaam, utna payment")]
rows_html = "".join(f'<div class="px-row r{i}"><div class="px-check">✓</div><div><b>{a}</b><small>{b}</small></div></div>' for i, (a, b) in enumerate(rows, 1))
scenes.append(scene("payx", f'''
<div class="stack">
  <div class="headline light">{x1}</div>
  <div class="px-card"><div class="px-head"><span>Zarthi <em>PayX</em></span><span class="px-pill">Upfront ₹0</span></div>{rows_html}</div>
</div>''', "dark"))
T("#sc-payx .px-card", "{opacity:0, y:50, scale:0.95}", '{opacity:1, y:0, scale:1, duration:0.45, ease:"power3.out"}', st + 0.9)
for i in range(1, 4):
    T(f"#sc-payx .r{i}", "{opacity:0, x:-30}", '{opacity:1, x:0, duration:0.3, ease:"power3.out"}', st + 1.4 + i * 0.4)
    T(f"#sc-payx .r{i} .px-check", "{scale:0}", '{scale:1, duration:0.3, ease:"back.out(2.5)"}', st + 1.5 + i * 0.4)
    sfx("toggle", st + 1.5 + i * 0.4, 0.4)

# 6. CTA --------------------------------------------------------------------
st, _ = S["cta"]
scenes.append(scene("cta", f'''
<div class="stack center">
  <div class="wordmark"><img src="assets/img/zarthi-logo-white.png" alt="Zarthi"/></div>
  <div class="tagline">Senior UI/UX design partner</div>
  <div class="cta-btn">Book a Strategy Call</div>
  <div class="ripple"></div>
  <svg class="cursor" viewBox="0 0 24 24" width="70" height="70"><path d="M5 3l14 8-6 1.5L10 19z" fill="#0f172a" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/></svg>
  <div class="cta-note">Your first user flow, designed free.</div>
</div>''', "dark"))
T("#sc-cta .wordmark", "{opacity:0, y:30, scale:0.9}", '{opacity:1, y:0, scale:1, duration:0.55, ease:"power3.out"}', st + 0.15)
T("#sc-cta .tagline", "{opacity:0, y:14}", "{opacity:1, y:0, duration:0.4}", st + 0.6)
T("#sc-cta .cta-btn", "{opacity:0, y:30}", '{opacity:1, y:0, duration:0.4, ease:"back.out(1.6)"}', st + 1.0)
T("#sc-cta .cursor", "{opacity:0, x:220, y:260}", '{opacity:1, x:150, y:40, duration:0.6, ease:"power2.out"}', st + 1.4)
tw.append(f'tl.to("#sc-cta .cta-btn", {{scale:0.94, duration:0.1}}, {st + 2.05:.2f});')
tw.append(f'tl.to("#sc-cta .cta-btn", {{scale:1, duration:0.2, ease:"back.out(2)"}}, {st + 2.15:.2f});')
T("#sc-cta .ripple", "{opacity:0.6, scale:0.2}", '{opacity:0, scale:1.6, duration:0.7, ease:"power2.out"}', st + 2.05)
T("#sc-cta .cta-note", "{opacity:0, y:14}", "{opacity:1, y:0, duration:0.4}", st + 2.4)
sfx("swoosh_in", st + 0.1, 0.3)
sfx("click", st + 2.05, 0.6)
sfx("confirm", st + 2.15, 0.35)

# Music ---------------------------------------------------------------------
music_html = ""
if len(sys.argv) > 1:
    src = pathlib.Path(sys.argv[1])
    for old in (DEMO / "assets" / "music").glob("*.mp3"):
        old.unlink()
    shutil.copy(src, DEMO / "assets" / "music" / "bed.mp3")
    music_html = (f'<audio id="bg-music" src="assets/music/bed.mp3" data-start="0" data-duration="{TOTAL}" '
                  f'data-volume="0.55" data-fade-in="0.3" data-fade-out="1.6" data-track-index="0"></audio>')

CSS = (HERE / "style.css").read_text(encoding="utf-8")
doc = f'''<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<script src="assets/js/gsap.min.js"></script>
<style>
{CSS}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}" data-fps="30">
  <div class="bg"></div><div class="glow g-a" id="glow-a"></div><div class="glow g-b" id="glow-b"></div>
  {"".join(scenes)}
  {music_html}
  {"".join(audio)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#glow-a", {{x:-80, y:-60}}, {{x:90, y:120, duration:{TOTAL}, ease:"sine.inOut"}}, 0);
tl.fromTo("#glow-b", {{x:60, y:80}}, {{x:-90, y:-100, duration:{TOTAL}, ease:"sine.inOut"}}, 0);
{chr(10).join(tw)}
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body>
</html>
'''
(DEMO / "index.html").write_text(doc, encoding="utf-8")
print(f"Built {DEMO / 'index.html'} ({TOTAL}s, {len(audio)} SFX, music={'yes' if music_html else 'no'})")

"""Zarthi v2: d2c-podcast style (white UI inserts, serif keyword, dark stat, caption pills). Builds demo/index.html.

Presenter beats are text-led for now; swap them for presenter footage later.
Usage: python videos/zarthi-founder-ad/build_v2.py music.mp3
"""
import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
DEMO = HERE / "demo"
W, H = 1080, 1920

S = {
    "hook": (0.0, 4.6), "funnel": (4.6, 5.0), "users": (9.6, 4.0), "pixels": (13.6, 6.0),
    "flow": (19.6, 6.0), "ring": (25.6, 5.0), "payz": (30.6, 6.0), "cta": (36.6, 5.6),
}
TOTAL = 42.2
tw, audio = [], []
SFX_DUR = {"pop": 0.2, "pop_soft": 0.2, "pluck": 0.11, "click": 0.05, "tick": 0.05, "toggle": 0.14,
           "swoosh_in": 0.39, "swoosh_out": 0.38, "ding": 0.71, "confirm": 0.56, "error": 0.1}


def sfx(name, t, vol=0.4):
    audio.append(f'<audio id="sfx-{len(audio)}" src="assets/sfx/{name}.mp3" data-start="{t:.2f}" '
                 f'data-duration="{SFX_DUR[name]:.2f}" data-volume="{vol}" data-track-index="{4 + len(audio) % 3}"></audio>')


def T(sel, frm, to, t):
    tw.append(f'tl.fromTo("{sel}", {frm}, {to}, {t:.2f});')


def words(prefix, text, t0, step=0.14):
    out = []
    for i, w in enumerate(text.split()):
        cls = "kw"
        if w.startswith("*") and w.endswith("*"):
            w, cls = w.strip("*"), "kw it"
        wid = f"{prefix}{i}"
        out.append(f'<span id="{wid}" class="{cls}">{w}</span>')
        T(f"#{wid}", "{opacity:0, y:20}", '{opacity:1, y:0, duration:0.32, ease:"power3.out"}', t0 + i * step)
    return " ".join(out)


def pill(sid, idx, text, t_in, t_out):
    """Reference-style caption pill (bold italic, dark translucent)."""
    pid = f"cap-{sid}-{idx}"
    T(f"#{pid}", "{opacity:0, scale:0.9}", '{opacity:1, scale:1, duration:0.18, ease:"power2.out"}', t_in)
    tw.append(f'tl.to("#{pid}", {{opacity:0, duration:0.12}}, {t_out:.2f});')
    return f'<div class="cap" id="{pid}"><span>{text}</span></div>'


def scene(sid, inner, cls=""):
    st, du = S[sid]
    T(f"#sc-{sid}", "{opacity:0}", "{opacity:1, duration:0.25}", st)
    tw.append(f'tl.to("#sc-{sid}", {{opacity:0, duration:0.22}}, {st + du - 0.22:.2f});')
    dark = "dark" in cls or "sun" in cls
    logo = "zarthi-logo-white.png" if dark else "zarthi-logo-dark.png"
    top = "" if sid == "cta" else f'<div class="top-logo"><img src="assets/img/{logo}" alt="Zarthi"/></div>'
    return (f'<div id="sc-{sid}" class="clip scene {cls}" data-start="{st:.2f}" data-duration="{du:.2f}" '
            f'data-track-index="1">{top}{inner}</div>')


sc = []

# 1 HOOK: quote on golden yellow ---------------------------------------------
st, du = S["hook"]
q1 = words("q1", "“Design toh sundar hai...", st + 0.2, 0.16)
q2 = words("q2", "par users *signup* hi nahi kar rahe.”", st + 1.5, 0.16)
sc.append(scene("hook", f'''
<div class="stack">
  <div class="quote-mark">“</div>
  <div class="headline xl">{q1}<br/>{q2}</div>
  <div class="who">— har dusra founder</div>
</div>
{pill("hook", 1, "sound familiar?", st + 3.3, st + du - 0.1)}''', "sun"))
T("#sc-hook .quote-mark", "{opacity:0, scale:0.5}", '{opacity:1, scale:1, duration:0.4, ease:"back.out(2)"}', st + 0.05)
T("#sc-hook .who", "{opacity:0, y:12}", "{opacity:1, y:0, duration:0.3}", st + 2.8)
sfx("pop", st + 0.05, 0.4)

# 2 FUNNEL insert (white) ----------------------------------------------------
st, du = S["funnel"]
h = words("fu", "Beautiful UI. *Empty* funnel.", st + 0.15)
rows = [("Visitors", "10,000", 100, ""), ("Started signup", "1,800", 18, ""), ("Completed signup", "200", 2, "bad")]
rows_html = "".join(f'<div class="fn-row"><div class="fn-top"><span>{a}</span><b class="{c}">{b}</b></div>'
                    f'<div class="fn-track"><i class="fn-bar fb{i} {c}" style="width:{max(p, 2)}%"></i></div></div>'
                    for i, (a, b, p, c) in enumerate(rows, 1))
sc.append(scene("funnel", f'''
<div class="stack">
  <div class="headline">{h}</div>
  <div class="win fn-card"><div class="win-dots"><i></i><i></i><i></i></div><div class="win-title">Signup funnel · last 30 days</div>{rows_html}
  <div class="fn-note">2% conversion</div></div>
</div>
{pill("funnel", 1, "design sundar, result zero", st + 2.6, st + du - 0.1)}'''))
T("#sc-funnel .fn-card", "{opacity:0, y:50}", '{opacity:1, y:0, duration:0.45, ease:"power3.out"}', st + 0.7)
for i in range(1, 4):
    T(f"#sc-funnel .fb{i}", "{scaleX:0}", '{scaleX:1, duration:0.55, ease:"power2.out"}', st + 1.0 + i * 0.35)
    sfx("tick", st + 1.0 + i * 0.35, 0.35)
T("#sc-funnel .fn-note", "{opacity:0, scale:1.4}", '{opacity:1, scale:1, duration:0.3, ease:"back.out(2)"}', st + 2.3)
sfx("error", st + 2.3, 0.45)

# 3 SERIF KEYWORD (dark) -----------------------------------------------------
st, du = S["users"]
u = words("us", "Problem design nahi tha.", st + 0.15, 0.13)
sc.append(scene("users", f'''
<div class="stack">
  <div class="headline light md">{u}</div>
  <div class="serif-word">Users.</div>
</div>
{pill("users", 1, "kisi ne users ko samjha hi nahi", st + 1.9, st + du - 0.1)}''', "dark"))
T("#sc-users .serif-word", "{opacity:0, scale:1.25, y:20}", '{opacity:1, scale:1, y:0, duration:0.6, ease:"power3.out"}', st + 1.0)
sfx("swoosh_in", st + 0.95, 0.4)

# 4 PIXELS vs USERS (white) --------------------------------------------------
st, du = S["pixels"]
p1 = words("px1", "Most teams start with *pixels.*", st + 0.15)
p2 = words("px2", "Zarthi starts with *your* *users.*", st + 2.7)
tiles = "".join(f'<div class="tile t{i}"><div class="tile-h"></div><div class="tile-b"></div><div class="tile-l"></div></div>' for i in range(1, 7))
nodes = "".join(f'<div class="node n{i}"><b>{n}</b></div>' for i, n in enumerate(["Who?", "Why?", "Goal", "Flow"], 1))
sc.append(scene("pixels", f'''
<div class="stack">
  <div class="head-swap"><div class="headline hs1">{p1}</div><div class="headline hs2">{p2}</div></div>
  <div class="px-stage">
    <div class="tiles">{tiles}</div>
    <div class="win jr-card"><div class="win-dots"><i></i><i></i><i></i></div><div class="win-title">Discovery · users, business, goals</div><div class="journey">{nodes}</div></div>
  </div>
</div>
{pill("pixels", 1, "pehle samjho, phir design", st + 4.2, st + du - 0.1)}'''))
T("#sc-pixels .tile", "{opacity:0, y:40, scale:0.9}", '{opacity:1, y:0, scale:1, duration:0.35, stagger:0.08, ease:"power3.out"}', st + 0.6)
sfx("pop_soft", st + 0.6, 0.3)
tw.append(f'tl.to("#sc-pixels .tile", {{opacity:0, scale:0.85, duration:0.3, stagger:0.04}}, {st + 2.3:.2f});')
tw.append(f'tl.to("#sc-pixels .hs1", {{opacity:0, y:-20, duration:0.25}}, {st + 2.4:.2f});')
T("#sc-pixels .jr-card", "{opacity:0, y:50}", '{opacity:1, y:0, duration:0.45, ease:"power3.out"}', st + 2.8)
sfx("swoosh_in", st + 2.75, 0.35)
for i in range(1, 5):
    T(f"#sc-pixels .n{i}", "{opacity:0, scale:0.6}", '{opacity:1, scale:1, duration:0.3, ease:"back.out(2)"}', st + 3.2 + i * 0.22)
    sfx("pluck", st + 3.2 + i * 0.22, 0.32)

# 5 ONE COMPLETE FLOW (white) ------------------------------------------------
st, du = S["flow"]
f1 = words("fl", "Then we design one *complete* flow.", st + 0.15)
screens = [
    ("Onboarding", '<div class="ph-hero"></div><div class="ph-t">Welcome to your workspace</div><div class="ph-l"></div><div class="ph-l s"></div><div class="ph-cta">Get started</div>'),
    ("Dashboard", '<div class="ph-t">Good morning, Aisha</div><div class="ph-kpis"><i><b>₹4.2L</b>Revenue</i><i><b>+18%</b>Growth</i></div><div class="ph-chart"><i style="height:40%"></i><i style="height:62%"></i><i style="height:48%"></i><i style="height:80%"></i><i style="height:92%"></i></div><div class="ph-l"></div>'),
    ("Checkout", '<div class="ph-t">Confirm your plan</div><div class="ph-card"><span>Pro plan</span><b>₹2,499</b></div><div class="ph-l"></div><div class="ph-l s"></div><div class="ph-cta">Pay securely</div>'),
]
phones = "".join(f'<div class="phone p{i}"><div class="ph-notch"></div><div class="ph-screen">{body}</div><div class="ph-label">{name}</div></div>'
                 for i, (name, body) in enumerate(screens, 1))
sc.append(scene("flow", f'''
<div class="stack">
  <div class="headline">{f1}</div>
  <div class="flow-row">{phones}<div class="arrow a1">→</div><div class="arrow a2">→</div></div>
</div>
{pill("flow", 1, "research se checkout tak", st + 3.4, st + du - 0.1)}'''))
for i in range(1, 4):
    T(f"#sc-flow .p{i}", "{opacity:0, y:80, scale:0.9}", '{opacity:1, y:0, scale:1, duration:0.5, ease:"power3.out"}', st + 0.9 + (i - 1) * 0.55)
    sfx("pop", st + 0.9 + (i - 1) * 0.55, 0.3)
T("#sc-flow .a1", "{opacity:0, x:-14}", "{opacity:1, x:0, duration:0.3}", st + 1.35)
T("#sc-flow .a2", "{opacity:0, x:-14}", "{opacity:1, x:0, duration:0.3}", st + 1.9)
T("#sc-flow .ph-chart i", "{scaleY:0}", '{scaleY:1, duration:0.5, stagger:0.08, ease:"power2.out"}', st + 1.7)

# 6 RING STAT (dark) ---------------------------------------------------------
st, du = S["ring"]
sc.append(scene("ring", f'''
<div class="stack">
  <div class="ring-wrap"><div class="ring-track"></div><div class="ring-arc"></div>
    <div class="ring-in"><b>₹0</b><span>for your first flow</span></div></div>
  <div class="headline light md">{words("rg", "See the *thinking* before you commit.", st + 1.3)}</div>
</div>
{pill("ring", 1, "pehle kaam dekho, phir decide karo", st + 2.9, st + du - 0.1)}''', "dark"))
T("#sc-ring .ring-arc", "{opacity:0, rotation:-160}", '{opacity:1, rotation:0, duration:0.9, ease:"power3.out"}', st + 0.15)
T("#sc-ring .ring-in", "{opacity:0, scale:0.7}", '{opacity:1, scale:1, duration:0.45, ease:"back.out(2)"}', st + 0.5)
sfx("ding", st + 0.55, 0.4)

# 7 PAYZ calendar (white) ----------------------------------------------------
st, du = S["payz"]
z1 = words("pz", "Then, Zarthi *PayZ.*", st + 0.15, 0.16)
days = ["Mon", "Tue", "Wed", "Thu", "Fri"]
pattern = [["y", "k", "g"], ["k", "y", "y"], ["g", "y", "k"], ["y", "k", "y"], ["k", "y", "g"]]
cols = "".join(f'<div class="cal-col"><small>{d}</small>' + "".join(f'<i class="blk {c} b{di}{ri}"></i>' for ri, c in enumerate(pattern[di])) + "</div>"
               for di, d in enumerate(days))
sc.append(scene("payz", f'''
<div class="stack">
  <div class="headline">{z1}</div>
  <div class="win cal-card"><div class="win-title big">This month</div><div class="cal">{cols}</div>
    <div class="legend"><span><i class="y"></i>Screens delivered</span><span><i class="k"></i>Paid for</span><span><i class="g"></i>₹0 upfront</span></div></div>
  <div class="tags"><span>Pay as you go</span><span>No advance</span><span>No lock-in</span></div>
</div>
{pill("payz", 1, "jitna kaam, utna payment", st + 3.6, st + du - 0.1)}'''))
T("#sc-payz .cal-card", "{opacity:0, y:50}", '{opacity:1, y:0, duration:0.45, ease:"power3.out"}', st + 0.6)
T("#sc-payz .blk", "{opacity:0, scale:0.5}", '{opacity:1, scale:1, duration:0.25, stagger:0.05, ease:"back.out(2)"}', st + 1.0)
T("#sc-payz .tags span", "{opacity:0, y:20}", '{opacity:1, y:0, duration:0.3, stagger:0.18, ease:"power3.out"}', st + 2.3)
for i in range(3):
    sfx("toggle", st + 2.3 + i * 0.18, 0.38)
sfx("pop_soft", st + 1.0, 0.3)

# 8 CTA (dark) ---------------------------------------------------------------
st, du = S["cta"]
c1 = words("ct", "Want a designer you can *trust?*", st + 0.15, 0.15)
sc.append(scene("cta", f'''
<div class="stack center">
  <div class="headline light">{c1}</div>
  <div class="lock">
    <div class="lk-a"><img src="assets/img/zarthi-logo-dark.png" alt="Zarthi"/></div>
    <div class="lk-plus">+</div>
    <div class="lk-b">First flow free · PayZ</div>
  </div>
  <div class="cta-btn">Book a Strategy Call</div>
</div>''', "dark"))
T("#sc-cta .lk-a", "{opacity:0, y:30}", '{opacity:1, y:0, duration:0.4, ease:"power3.out"}', st + 1.2)
T("#sc-cta .lk-plus", "{opacity:0, scale:0, rotation:-90}", '{opacity:1, scale:1, rotation:0, duration:0.4, ease:"back.out(2)"}', st + 1.6)
T("#sc-cta .lk-b", "{opacity:0, y:30}", '{opacity:1, y:0, duration:0.4, ease:"power3.out"}', st + 1.9)
T("#sc-cta .cta-btn", "{opacity:0, y:30}", '{opacity:1, y:0, duration:0.4, ease:"back.out(1.6)"}', st + 2.6)
tw.append(f'tl.to("#sc-cta .cta-btn", {{scale:0.95, duration:0.1}}, {st + 3.4:.2f});')
tw.append(f'tl.to("#sc-cta .cta-btn", {{scale:1, duration:0.2, ease:"back.out(2)"}}, {st + 3.5:.2f});')
sfx("pop", st + 1.2, 0.35)
sfx("pluck", st + 1.6, 0.4)
sfx("pop", st + 1.9, 0.35)
sfx("click", st + 3.4, 0.6)
sfx("confirm", st + 3.5, 0.35)

music_html = ""
if len(sys.argv) > 1:
    for old in (DEMO / "assets" / "music").glob("*.mp3"):
        old.unlink()
    shutil.copy(sys.argv[1], DEMO / "assets" / "music" / "bed.mp3")
    music_html = (f'<audio id="bg-music" src="assets/music/bed.mp3" data-start="0" data-duration="{TOTAL}" '
                  f'data-volume="0.55" data-fade-in="0.3" data-fade-out="1.6" data-track-index="0"></audio>')

CSS = (HERE / "style.css").read_text(encoding="utf-8") + (HERE / "style_v2.css").read_text(encoding="utf-8")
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
print(f"Built v2 {TOTAL}s, {len(audio)} SFX, music={'yes' if music_html else 'no'}")

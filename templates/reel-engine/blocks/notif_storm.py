"""Scene block: notif_storm — phone flooded by 15+ stacking WhatsApp lead notifications + slam headline."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene

CSS = """
<style>
.ns-head { text-align:center; margin-bottom:30px; }
.ns-head .h-line { font-size:84px; font-weight:900; letter-spacing:-0.03em; }
.ns-phone { width:600px; height:1060px; background:#111827; border-radius:64px; padding:13px; box-shadow:0 34px 80px rgba(15,23,42,.28); position:relative; }
.ns-screen { width:100%; height:100%; border-radius:52px; overflow:hidden; position:relative;
  background:linear-gradient(180deg,#0f3d2e 0%,#134e4a 45%,#0f172a 100%); }
.ns-clock { position:absolute; top:70px; left:0; right:0; text-align:center; color:#fff; font-size:92px; font-weight:800; letter-spacing:-0.02em; }
.ns-date { position:absolute; top:182px; left:0; right:0; text-align:center; color:#cbd5e1; font-size:24px; font-weight:600; }
.ns-badge { position:absolute; top:22px; right:30px; min-width:74px; height:52px; border-radius:99px; background:#ef4444; color:#fff;
  font-size:28px; font-weight:800; display:flex; align-items:center; justify-content:center; padding:0 14px; z-index:5; }
.ns-badge i { position:absolute; font-style:normal; }
.ns-viewport { position:absolute; left:22px; right:22px; top:250px; bottom:24px; overflow:hidden; }
.ns-list { position:absolute; left:0; right:0; top:0; }
.ns-card { position:absolute; left:0; right:0; height:96px; background:rgba(255,255,255,.94); border-radius:24px;
  display:flex; align-items:center; gap:16px; padding:0 18px; box-shadow:0 8px 20px rgba(0,0,0,.18); }
.ns-ico { width:58px; height:58px; border-radius:16px; background:#25d366; color:#fff; font-size:30px; font-weight:800;
  display:flex; align-items:center; justify-content:center; flex-shrink:0; }
.ns-txt { flex:1; min-width:0; }
.ns-txt b { display:block; font-size:22px; color:#0f172a; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.ns-txt span { display:block; font-size:19px; color:#475569; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.ns-time { font-size:16px; color:#64748b; align-self:flex-start; margin-top:18px; }
</style>
"""

DEFAULT_MSGS = [
    ("Rahul", "Hi, I'm interested"), ("Priya", "Price kya hai?"), ("Amit", "Demo milega?"),
    ("Sneha", "Is this available?"), ("Karan", "Hello??"), ("Neha", "Details bhejo pls"),
    ("Vikram", "Saw your ad on Insta"), ("Pooja", "What's the offer?"), ("Arjun", "Call me back"),
    ("Riya", "Still open?"), ("Manish", "Interested 👍"), ("Kavya", "Location?"),
    ("Rohit", "Price list?"), ("Simran", "Hi"), ("Dev", "Booking kaise kare?"), ("Anjali", "Reply please"),
]


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    head = kinetic_words(f"{sid}h", cfg.get("title", "You're [red:losing leads!]"), st + 0.05, 0.12, tweens)
    msgs = cfg.get("messages") or [{"name": n, "text": t} for n, t in DEFAULT_MSGS]
    msgs = msgs[:18]
    n = len(msgs)
    step = float(cfg.get("stagger", 0.13))
    row_h = 106
    visible = 7

    cards = []
    for i, m in enumerate(msgs):
        name = html.escape(m.get("name", "Lead"))
        txt = html.escape(m.get("text", ""))
        cards.append(
            f'<div class="ns-card nsc{i}" style="top:{i * row_h}px"><div class="ns-ico">{name[:1]}</div>'
            f'<div class="ns-txt"><b>WhatsApp · {name}</b><span>{txt}</span></div><div class="ns-time">now</div></div>'
        )
        when = st + 0.25 + i * step
        tweens.append(
            f'tl.fromTo("#sc-{sid} .nsc{i}", {{opacity:0, y:-40, scale:0.92}}, '
            f'{{opacity:1, y:0, scale:1, duration:0.18, ease:"back.out(1.6)"}}, {when:.2f});'
        )
        if i % 2 == 0:
            add_sfx(ctx, "pop_soft" if i % 4 else "pop", when, vol=0.36)
        if i >= visible:
            tweens.append(
                f'tl.to("#sc-{sid} .ns-list", {{y:{-(i - visible + 1) * row_h}, duration:0.14, ease:"power2.out"}}, {when:.2f});'
            )

    # stepped unread badge (no onUpdate): show counts at a few beats
    marks = sorted({1, max(2, n // 4), n // 2, (3 * n) // 4, n})
    badge = []
    for j, c in enumerate(marks):
        label = cfg.get("badge_final") if (j == len(marks) - 1 and cfg.get("badge_final")) else c
        badge.append(f'<i class="nsb{j}">{html.escape(str(label))}</i>')
        t_on = st + 0.25 + (c - 1) * step
        tweens.append(f'tl.fromTo("#sc-{sid} .nsb{j}", {{opacity:0, scale:1.5}}, {{opacity:1, scale:1, duration:0.12}}, {t_on:.2f});')
        if j < len(marks) - 1:
            t_off = st + 0.25 + (marks[j + 1] - 1) * step
            tweens.append(f'tl.to("#sc-{sid} .nsb{j}", {{opacity:0, duration:0.05}}, {t_off:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .ns-badge", {{scale:0}}, {{scale:1, duration:0.2, ease:"back.out(2)"}}, {st + 0.25:.2f});')

    # bass-hit style slam at the end of the storm
    t_slam = st + 0.25 + n * step
    add_sfx(ctx, "error", t_slam, vol=0.55)
    add_sfx(ctx, "pop", t_slam, vol=0.65)
    tweens.append(f'tl.fromTo("#sc-{sid} .ns-phone", {{x:0}}, {{x:14, duration:0.05, yoyo:true, repeat:5, ease:"none"}}, {t_slam:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .ns-head", {{scale:1}}, {{scale:1.12, duration:0.12, yoyo:true, repeat:1, ease:"power2.out"}}, {t_slam:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .ns-phone", {{opacity:0, y:60, scale:0.94}}, {{opacity:1, y:0, scale:1, duration:0.3, ease:"power3.out"}}, {st + 0.02:.2f});')

    clock = html.escape(cfg.get("clock", "11:42"))
    date = html.escape(cfg.get("date", "Monday, 15 December"))
    inner = f'''{CSS}
    <div class="ns-head"><div class="h-line">{head}</div></div>
    <div class="ns-phone"><div class="ns-screen">
      <div class="ns-badge">{"".join(badge)}</div>
      <div class="ns-clock">{clock}</div><div class="ns-date">{date}</div>
      <div class="ns-viewport"><div class="ns-list">{"".join(cards)}</div></div>
    </div></div>'''
    return wrap_scene(sid, st, dur, inner, tweens, enter=cfg.get("enter", "zoom"))

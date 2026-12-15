"""Scene block: pain_popups — glitch cut to a stressed owner + one overloaded phone, with red warning
pop-ups slamming in one by one (e.g. "Number blocked", "Missed follow-up", "Chats lost").

cfg:
  title:   kinetic headline
  face:    emoji for the stressed owner (default 😩)
  owner:   caption under the face
  alerts:  [ {icon, title, sub} ]  (max 4)
  start_at: seconds into scene for the first alert (default 0.5)
  gap:     seconds between alerts (default auto-fit)
"""
import html

from helpers import add_sfx, kinetic_words, wrap_scene

CSS = """
<style>
.pp-head { text-align:center; margin-bottom:34px; max-width:940px; }
.pp-head .h-line { font-size:76px; font-weight:900; letter-spacing:-0.03em; line-height:1.08; color:#fff; }
.pp-stage { position:relative; width:940px; height:1180px; }
.pp-phone { position:absolute; left:210px; top:40px; width:520px; height:1080px; background:#111827; border-radius:56px; padding:12px; box-shadow:0 0 0 3px rgba(239,68,68,.35), 0 30px 90px rgba(239,68,68,.25); }
.pp-screen { width:100%; height:100%; border-radius:46px; overflow:hidden; background:#0b141a; position:relative; }
.pp-top { height:110px; background:#1f2c34; display:flex; align-items:flex-end; padding:0 24px 18px; color:#e9edef; font-size:30px; font-weight:800; }
.pp-row { height:92px; display:flex; align-items:center; gap:16px; padding:0 20px; border-bottom:1px solid #1f2c34; }
.pp-row i { width:56px; height:56px; border-radius:50%; background:#2a3942; flex-shrink:0; }
.pp-row div { flex:1; }
.pp-row b { display:block; width:60%; height:16px; border-radius:8px; background:#3b4a54; }
.pp-row s { display:block; width:85%; height:12px; border-radius:6px; background:#26353d; margin-top:10px; }
.pp-row em { width:40px; height:40px; border-radius:50%; background:#25d366; color:#0b141a; font-style:normal; font-size:20px; font-weight:900; display:flex; align-items:center; justify-content:center; }
.pp-face { position:absolute; left:0; top:-10px; width:260px; z-index:3; text-align:center; }
.pp-face .f { font-size:170px; line-height:1; }
.pp-face span { display:block; margin-top:6px; font-size:28px; font-weight:800; color:#fca5a5; }
.pp-alert { position:absolute; width:740px; left:100px; z-index:4; background:#fff; border-radius:28px; padding:22px 26px; display:flex; align-items:center; gap:20px;
  border:4px solid #ef4444; box-shadow:0 24px 60px rgba(239,68,68,.45); opacity:0; }
.pp-alert .ic { width:80px; height:80px; border-radius:22px; background:#ef4444; color:#fff; font-size:44px; display:flex; align-items:center; justify-content:center; flex-shrink:0; }
.pp-alert b { display:block; font-size:38px; color:#991b1b; letter-spacing:-0.01em; }
.pp-alert small { display:block; font-size:24px; color:#b91c1c; font-weight:700; margin-top:4px; }
.pp-red { position:absolute; inset:-200px; background:#ef4444; opacity:0; z-index:9; }
</style>
"""

DEFAULT_ALERTS = [
    {"icon": "⛔", "title": "Number blocked", "sub": "Too many bulk messages"},
    {"icon": "⏰", "title": "Missed follow-up", "sub": "Priya · waiting 2 days"},
    {"icon": "📵", "title": "Chats lost", "sub": "Phone changed · no backup"},
]


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    head = kinetic_words(f"{sid}h", cfg.get("title", "One phone. [red:Zero control.]"), st + 0.1, 0.12, tweens)
    alerts = (cfg.get("alerts") or DEFAULT_ALERTS)[:4]
    a0 = st + float(cfg.get("start_at", 0.55))
    gap = float(cfg.get("gap", max(0.6, min(1.6, (dur - 1.4) / max(1, len(alerts))))))

    rows = "".join(
        f'<div class="pp-row"><i></i><div><b></b><s></s></div><em>{n}</em></div>'
        for n in ("9+", "12", "4", "7", "21", "3", "8")
    )
    cards = []
    for i, a in enumerate(alerts):
        y = 330 + i * 230
        rot = (-3, 2.5, -2, 3)[i % 4]
        cards.append(
            f'<div class="pp-alert ppa{i}" style="top:{y}px"><div class="ic">{html.escape(a.get("icon", "⚠"))}</div>'
            f'<div><b>{html.escape(a["title"])}</b><small>{html.escape(a.get("sub", ""))}</small></div></div>'
        )
        t = a0 + i * gap
        tweens.append(f'tl.fromTo("#sc-{sid} .ppa{i}", {{opacity:0, scale:1.35, rotation:{rot * 3}}}, {{opacity:1, scale:1, rotation:{rot}, duration:0.22, ease:"back.out(2)"}}, {t:.2f});')
        tweens.append(f'tl.fromTo("#sc-{sid} .pp-red", {{opacity:0.35}}, {{opacity:0, duration:0.2, immediateRender:false}}, {t:.2f});')
        tweens.append(f'tl.fromTo("#sc-{sid} .pp-stage", {{x:-16}}, {{x:0, duration:0.05, yoyo:true, repeat:3, ease:"none"}}, {t:.2f});')
        add_sfx(ctx, "error", t, vol=0.5)

    # glitch-in: quick horizontal jitter + flash
    tweens.append(f'tl.fromTo("#sc-{sid} .pp-phone", {{opacity:0, x:-40, scaleX:1.12}}, {{opacity:1, x:0, scaleX:1, duration:0.18, ease:"steps(3)"}}, {st:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .pp-face", {{opacity:0, y:40, scale:0.6}}, {{opacity:1, y:0, scale:1, duration:0.3, ease:"back.out(2)"}}, {st + 0.15:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .pp-face .f", {{rotation:-6}}, {{rotation:6, duration:0.18, yoyo:true, repeat:{max(1, int(dur / 0.36))}, ease:"sine.inOut"}}, {st + 0.4:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .pp-red", {{opacity:0.5}}, {{opacity:0, duration:0.25}}, {st:.2f});')
    add_sfx(ctx, "swoosh_in", st, vol=0.5)

    face = html.escape(cfg.get("face", "😩"))
    owner = html.escape(cfg.get("owner", "Owner, 11 PM"))
    inner = f'''{CSS}
    <div class="pp-head"><div class="h-line">{head}</div></div>
    <div class="pp-stage">
      <div class="pp-phone"><div class="pp-screen"><div class="pp-top">WhatsApp</div>{rows}</div></div>
      <div class="pp-face"><div class="f">{face}</div><span>{owner}</span></div>
      {"".join(cards)}
      <div class="pp-red"></div>
    </div>'''
    return wrap_scene(sid, st, dur, inner, tweens, enter=cfg.get("enter", "zoom"))

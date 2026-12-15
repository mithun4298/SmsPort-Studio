"""Scene block: shared_inbox — SMSPort team-inbox dashboard: chats get auto-replied & assigned (red→green status flips)."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene

CSS = """
<style>
.si-card { width:920px; background:var(--card); border-radius:40px; box-shadow:var(--shadow); border:2px solid var(--card-border); overflow:hidden; }
.si-top { display:flex; align-items:center; gap:18px; padding:24px 30px; background:linear-gradient(90deg,#ecfdf5,#f0f9ff); border-bottom:2px solid var(--card-border); }
.si-top img { height:40px; }
.si-top b { font-size:30px; font-weight:800; flex:1; }
.si-live { font-size:20px; font-weight:800; padding:8px 16px; border-radius:99px; background:#dcfce7; color:#047857; }
.si-row { display:flex; align-items:center; gap:16px; padding:20px 30px; border-bottom:2px solid var(--card-soft); }
.si-av { width:64px; height:64px; border-radius:50%; background:#25d366; color:#fff; font-size:28px; font-weight:800; display:flex; align-items:center; justify-content:center; flex-shrink:0; }
.si-txt { flex:1; min-width:0; }
.si-txt b { display:block; font-size:27px; }
.si-txt span { display:block; font-size:21px; color:var(--muted); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.si-st { position:relative; width:230px; height:48px; }
.si-st i { position:absolute; right:0; top:0; font-style:normal; font-size:20px; font-weight:800; padding:10px 16px; border-radius:99px; white-space:nowrap; }
.si-st i.bad { background:#fee2e2; color:#b91c1c; }
.si-st i.ok { background:#dcfce7; color:#047857; border:2px solid #86efac; }
.si-reply { margin:22px 30px 26px 30px; background:#d9fdd3; border-radius:26px 26px 6px 26px; padding:20px 24px; font-size:25px; font-weight:600; color:#0f172a; position:relative; }
.si-reply small { display:block; font-size:18px; color:#047857; font-weight:800; margin-bottom:6px; }
.si-chips { display:flex; gap:14px; margin-top:28px; flex-wrap:wrap; justify-content:center; }
.si-chip { font-size:27px; font-weight:800; padding:16px 26px; border-radius:99px; background:var(--card); border:2px solid var(--card-border); box-shadow:var(--shadow); }
.si-chip.hi { background:linear-gradient(135deg,var(--em),var(--emerald)); color:#fff; border:none; }
.si-cursor { position:absolute; font-size:60px; z-index:10; }
</style>
"""


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    head = kinetic_words(f"{sid}h", cfg.get("title", "One [em:WhatsApp] platform."), st + 0.05, 0.18, tweens)
    rows = cfg.get("rows", [
        {"name": "Rahul", "text": "Hi, I'm interested", "before": "● Unanswered", "after": "✓ Auto-replied"},
        {"name": "Priya", "text": "Price please?", "before": "● Unassigned", "after": "✓ Assigned · Neha"},
        {"name": "Amit", "text": "Hello?? Anyone?", "before": "● Waiting 3h", "after": "✓ Follow-up set"},
    ])[:3]
    span = max(0.6, (dur - 2.2) / max(1, len(rows)))
    rows_html = []
    for i, r in enumerate(rows):
        rows_html.append(
            f'<div class="si-row sir{i}"><div class="si-av">{html.escape(r["name"][:1])}</div>'
            f'<div class="si-txt"><b>{html.escape(r["name"])}</b><span>{html.escape(r["text"])}</span></div>'
            f'<div class="si-st"><i class="bad sib{i}">{html.escape(r["before"])}</i><i class="ok sio{i}">{html.escape(r["after"])}</i></div></div>'
        )
        tin = st + 0.45 + i * 0.22
        tweens.append(f'tl.fromTo("#sc-{sid} .sir{i}", {{opacity:0, x:-40}}, {{opacity:1, x:0, duration:0.28, ease:"power3.out"}}, {tin:.2f});')
        tweens.append(f'tl.fromTo("#sc-{sid} .sio{i}", {{opacity:0, scale:0.7}}, {{opacity:0, scale:0.7, duration:0.01}}, {st:.2f});')
        tflip = st + 1.4 + i * span
        tweens.append(f'tl.to("#sc-{sid} .sib{i}", {{opacity:0, scale:0.8, duration:0.15}}, {tflip:.2f});')
        tweens.append(f'tl.to("#sc-{sid} .sio{i}", {{opacity:1, scale:1, duration:0.28, ease:"back.out(2)"}}, {tflip + 0.08:.2f});')
        add_sfx(ctx, "switch" if i else "confirm", tflip + 0.08, vol=0.45)

    reply = cfg.get("auto_reply", "Hi Rahul! 👋 Here's our price list & demo link.")
    t_rep = st + 1.25
    tweens.append(f'tl.fromTo("#sc-{sid} .si-reply", {{opacity:0, y:24, scale:0.95}}, {{opacity:1, y:0, scale:1, duration:0.3, ease:"back.out(1.6)"}}, {t_rep:.2f});')
    add_sfx(ctx, "pop", t_rep, vol=0.45)

    # cursor glides to the second row's status and clicks (assign)
    t_cur = st + 1.4 + span - 0.5
    tweens.append(f'tl.fromTo("#sc-{sid} .si-cursor", {{opacity:0, x:660, y:1160}}, {{opacity:1, x:850, y:950, duration:0.45, ease:"power2.out"}}, {t_cur:.2f});')
    tweens.append(f'tl.to("#sc-{sid} .si-cursor", {{scale:0.85, duration:0.08, yoyo:true, repeat:1}}, {t_cur + 0.48:.2f});')
    tweens.append(f'tl.to("#sc-{sid} .si-cursor", {{opacity:0, duration:0.2}}, {t_cur + 1.4:.2f});')
    add_sfx(ctx, "click", t_cur + 0.48, vol=0.5)

    chips = cfg.get("chips", ["Shared inbox", "Auto replies", "Team routing"])[:3]
    chips_html = []
    for i, c in enumerate(chips):
        hi = " hi" if i == 1 else ""
        chips_html.append(f'<div class="si-chip{hi} sic{i}">{html.escape(c)}</div>')
        tc = st + dur - 1.6 + i * 0.22
        tweens.append(f'tl.fromTo("#sc-{sid} .sic{i}", {{opacity:0, y:20, scale:0.85}}, {{opacity:1, y:0, scale:1, duration:0.28, ease:"back.out(1.7)"}}, {tc:.2f});')
        add_sfx(ctx, "pop_soft", tc, vol=0.38)

    inner = f'''{CSS}
    <div class="head-stack"><div class="h-line">{head}</div></div>
    <div class="si-card">
      <div class="si-top"><img src="assets/logo-wide.png" alt="SMSPort" /><b>{html.escape(cfg.get("card_title", "Team Inbox"))}</b><span class="si-live">● Live</span></div>
      {"".join(rows_html)}
      <div class="si-reply"><small>⚡ AUTO-REPLY · 2 sec</small>{html.escape(reply)}</div>
    </div>
    <div class="si-chips">{"".join(chips_html)}</div>
    <div class="si-cursor" style="left:0;top:0;position:absolute">👆</div>'''
    tweens.append(f'tl.fromTo("#sc-{sid} .si-card", {{opacity:0, scale:0.92, y:40}}, {{opacity:1, scale:1, y:0, duration:0.4, ease:"power3.out"}}, {st + 0.15:.2f});')
    add_sfx(ctx, "swoosh_in", st, vol=0.45)
    return wrap_scene(sid, st, dur, inner, tweens, enter=cfg.get("enter", "zoom"))

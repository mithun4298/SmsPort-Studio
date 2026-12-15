"""Scene block: split_busy — split screen: busy owner/team tasks vs piling unanswered chats, ticking clock, ad-money drain."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene

CSS = """
<style>
.sb-clock-row { display:flex; align-items:center; gap:22px; margin-bottom:26px; }
.sb-clock { width:132px; height:132px; border-radius:50%; background:var(--card); border:6px solid var(--ink); position:relative; box-shadow:var(--shadow); }
.sb-hand { position:absolute; left:60px; top:16px; width:6px; height:50px; border-radius:6px; background:var(--red); transform-origin:3px 50px; }
.sb-hand.h2 { top:32px; height:34px; background:var(--ink); transform-origin:3px 34px; }
.sb-dot { position:absolute; left:56px; top:56px; width:14px; height:14px; border-radius:50%; background:var(--ink); }
.sb-times { position:relative; width:320px; height:84px; }
.sb-times i { position:absolute; left:0; top:0; font-style:normal; font-size:68px; font-weight:900; color:var(--red); letter-spacing:-0.02em; }
.sb-split { display:flex; gap:22px; width:960px; }
.sb-col { flex:1; background:var(--card); border-radius:34px; padding:30px 22px 18px 22px; box-shadow:var(--shadow); border:2px solid var(--card-border); }
.sb-col h3 { font-size:34px; font-weight:800; margin-bottom:18px; display:flex; justify-content:space-between; align-items:center; }
.sb-col h3 em { font-style:normal; font-size:20px; padding:6px 14px; border-radius:99px; background:#fee2e2; color:#b91c1c; }
.sb-item { display:flex; align-items:center; gap:12px; background:var(--card-soft); border-radius:22px; padding:22px 14px; margin-bottom:14px; }
.sb-item .ic { font-size:44px; width:58px; text-align:center; }
.sb-item b { display:block; font-size:28px; }
.sb-item span { display:block; font-size:21px; color:var(--muted); }
.sb-item .tag { margin-left:auto; font-size:18px; font-weight:800; padding:6px 10px; border-radius:99px; background:#fee2e2; color:#b91c1c; white-space:nowrap; }
.sb-chat { display:flex; align-items:center; gap:12px; background:#f0fdf4; border-radius:22px; padding:22px 14px; margin-bottom:14px; }
.sb-av { width:62px; height:62px; border-radius:50%; background:#25d366; color:#fff; font-weight:800; font-size:28px; display:flex; align-items:center; justify-content:center; flex-shrink:0; }
.sb-chat .sb-ct { min-width:0; flex:1; }
.sb-chat b { display:block; font-size:28px; }
.sb-chat span { display:block; font-size:21px; color:var(--muted); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.sb-un { min-width:44px; height:44px; flex-shrink:0; border-radius:99px; background:#25d366; color:#fff; font-size:18px; font-weight:800; display:flex; align-items:center; justify-content:center; }
.sb-chat .nf { position:absolute; }
.sb-drain { width:960px; margin-top:30px; background:var(--card); border-radius:30px; padding:22px 28px; box-shadow:var(--shadow); border:2px solid #fecaca; }
.sb-drain-top { display:flex; justify-content:space-between; align-items:center; font-size:32px; font-weight:800; margin-bottom:12px; }
.sb-drain-top .v { position:relative; width:190px; height:40px; }
.sb-drain-top .v i { position:absolute; right:0; top:-4px; font-style:normal; color:var(--red); font-size:44px; font-weight:900; }
.sb-track { height:28px; background:#fee2e2; border-radius:99px; overflow:hidden; }
.sb-fill { height:100%; width:100%; background:linear-gradient(90deg,#f87171,#dc2626); border-radius:99px; transform-origin:left center; }
</style>
"""


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    head = kinetic_words(f"{sid}h", cfg.get("title", "You're [red:busy.] Leads [red:wait.]"), st + 0.05, 0.18, tweens)
    t_end = st + dur

    times = cfg.get("times", ["10:05 AM", "1:30 PM", "6:45 PM"])
    tparts = []
    for i, tx in enumerate(times):
        tparts.append(f'<i class="sbt{i}">{html.escape(tx)}</i>')
        t_on = st + 0.3 + i * (dur - 1.2) / len(times)
        tweens.append(f'tl.fromTo("#sc-{sid} .sbt{i}", {{opacity:0, y:18}}, {{opacity:1, y:0, duration:0.15}}, {t_on:.2f});')
        if i < len(times) - 1:
            tweens.append(f'tl.to("#sc-{sid} .sbt{i}", {{opacity:0, y:-18, duration:0.12}}, {st + 0.3 + (i + 1) * (dur - 1.2) / len(times) - 0.05:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .sb-hand.h1", {{rotation:0}}, {{rotation:1440, duration:{dur - 0.4:.2f}, ease:"none"}}, {st + 0.2:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .sb-hand.h2", {{rotation:60}}, {{rotation:300, duration:{dur - 0.4:.2f}, ease:"none"}}, {st + 0.2:.2f});')
    k = 0
    t = st + 0.4
    while t < t_end - 0.4 and k < 14:
        add_sfx(ctx, "tick", t, vol=0.26)
        t += 0.6
        k += 1

    busy = cfg.get("busy", [
        {"icon": "📞", "title": "Owner", "sub": "On a client call", "tag": "BUSY"},
        {"icon": "🧑‍💼", "title": "Sales team", "sub": "Occupied", "tag": "BUSY"},
        {"icon": "🚚", "title": "Dispatch", "sub": "Orders pending", "tag": "LATER"},
    ])[:3]
    busy_html = []
    for i, b in enumerate(busy):
        busy_html.append(
            f'<div class="sb-item sbb{i}"><div class="ic">{html.escape(b["icon"])}</div><div><b>{html.escape(b["title"])}</b>'
            f'<span>{html.escape(b["sub"])}</span></div><div class="tag">{html.escape(b.get("tag", "BUSY"))}</div></div>'
        )
        tw = st + 0.5 + i * 0.45
        tweens.append(f'tl.fromTo("#sc-{sid} .sbb{i}", {{opacity:0, x:-30}}, {{opacity:1, x:0, duration:0.28, ease:"power3.out"}}, {tw:.2f});')
        add_sfx(ctx, "pop_soft", tw, vol=0.35)

    chats = cfg.get("chats", [
        {"name": "Rahul", "text": "Hi, I'm interested", "unread": "3"},
        {"name": "Priya", "text": "Price please?", "unread": "2"},
        {"name": "Amit", "text": "Hello?? Anyone?", "unread": "5"},
    ])[:3]
    chats_html = []
    for i, c in enumerate(chats):
        chats_html.append(
            f'<div class="sb-chat sbc{i}"><div class="sb-av">{html.escape(c["name"][:1])}</div><div class="sb-ct"><b>{html.escape(c["name"])}</b>'
            f'<span>{html.escape(c["text"])}</span></div><div class="sb-un">{html.escape(str(c.get("unread", "1")))}</div></div>'
        )
        tw = st + 0.75 + i * 0.5
        tweens.append(f'tl.fromTo("#sc-{sid} .sbc{i}", {{opacity:0, x:30}}, {{opacity:1, x:0, duration:0.28, ease:"power3.out"}}, {tw:.2f});')
        add_sfx(ctx, "ding", tw, vol=0.30)
    nf_t = st + 0.75 + len(chats) * 0.5 + 0.2
    tweens.append(f'tl.fromTo("#sc-{sid} .sb-nofollow", {{opacity:0, scale:0.7}}, {{opacity:1, scale:1, duration:0.3, ease:"back.out(2)"}}, {nf_t:.2f});')
    add_sfx(ctx, "error", nf_t, vol=0.40)

    drain_t = st + max(1.8, dur * 0.55)
    wasted = cfg.get("wasted_steps", ["₹2,400", "₹6,900", "₹11,500"])
    wv = []
    for i, w in enumerate(wasted):
        wv.append(f'<i class="sbw{i}">{html.escape(w)}</i>')
        t_on = drain_t + 0.2 + i * 0.6
        tweens.append(f'tl.fromTo("#sc-{sid} .sbw{i}", {{opacity:0}}, {{opacity:1, duration:0.08}}, {t_on:.2f});')
        if i < len(wasted) - 1:
            tweens.append(f'tl.to("#sc-{sid} .sbw{i}", {{opacity:0, duration:0.06}}, {t_on + 0.58:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .sb-drain", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:0.3}}, {drain_t:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .sb-fill", {{scaleX:0.06}}, {{scaleX:0.62, duration:{max(1.0, t_end - drain_t - 0.4):.2f}, ease:"power1.out"}}, {drain_t + 0.2:.2f});')
    add_sfx(ctx, "swoosh_out", drain_t, vol=0.40)

    inner = f'''{CSS}
    <div class="head-stack" style="margin-bottom:18px"><div class="h-line">{head}</div></div>
    <div class="sb-clock-row">
      <div class="sb-clock"><div class="sb-hand h2"></div><div class="sb-hand h1"></div><div class="sb-dot"></div></div>
      <div class="sb-times">{"".join(tparts)}</div>
    </div>
    <div class="sb-split">
      <div class="sb-col sbl"><h3>{html.escape(cfg.get("left_title", "Your business"))}</h3>{"".join(busy_html)}</div>
      <div class="sb-col sbr"><h3>{html.escape(cfg.get("right_title", "WhatsApp"))} <em class="sb-nofollow">{html.escape(cfg.get("right_tag", "No follow-up"))}</em></h3>{"".join(chats_html)}</div>
    </div>
    <div class="sb-drain">
      <div class="sb-drain-top"><span>{html.escape(cfg.get("drain_label", "Ad money wasted"))}</span><div class="v">{"".join(wv)}</div></div>
      <div class="sb-track"><div class="sb-fill"></div></div>
    </div>'''
    tweens.append(f'tl.fromTo("#sc-{sid} .sbl", {{opacity:0, x:-60}}, {{opacity:1, x:0, duration:0.32, ease:"power3.out"}}, {st + 0.25:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .sbr", {{opacity:0, x:60}}, {{opacity:1, x:0, duration:0.32, ease:"power3.out"}}, {st + 0.25:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .sb-clock", {{opacity:0, scale:0.6}}, {{opacity:1, scale:1, duration:0.3, ease:"back.out(2)"}}, {st + 0.15:.2f});')
    return wrap_scene(sid, st, dur, inner, tweens, enter=cfg.get("enter", "up"))

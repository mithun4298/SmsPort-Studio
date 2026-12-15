"""Scene block: ad_spend — ads-manager card with stepped ₹ spend counter, rising bars and click→WhatsApp row."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene

CSS = """
<style>
.as-card { width:900px; background:var(--card); border-radius:40px; padding:40px 44px; box-shadow:var(--shadow); border:2px solid var(--card-border); }
.as-top { display:flex; justify-content:space-between; align-items:center; margin-bottom:26px; }
.as-top b { font-size:34px; font-weight:800; }
.as-chips { display:flex; gap:10px; }
.as-chip { font-size:20px; font-weight:700; padding:8px 16px; border-radius:99px; color:#fff; }
.as-chip.ig { background:linear-gradient(135deg,#f97316,#db2777,#7c3aed); }
.as-chip.fb { background:#2563eb; }
.as-lbl { font-size:26px; font-weight:700; color:var(--muted); }
.as-num { position:relative; height:132px; margin:4px 0 22px 0; }
.as-num i { position:absolute; left:0; top:0; font-style:normal; font-size:124px; font-weight:900; letter-spacing:-0.04em; color:var(--ink); line-height:1.05; }
.as-num i.last { color:var(--red); }
.as-bars { display:flex; align-items:flex-end; gap:18px; height:220px; padding:0 6px; border-bottom:3px solid var(--card-border); }
.as-bar { flex:1; border-radius:14px 14px 4px 4px; background:linear-gradient(180deg,#60a5fa,#2563eb); transform-origin:bottom center; }
.as-stats { display:flex; gap:18px; margin-top:28px; }
.as-stat { flex:1; background:var(--card-soft); border-radius:24px; padding:20px 22px; }
.as-stat span { display:block; font-size:21px; color:var(--muted); font-weight:600; }
.as-stat b { display:block; font-size:42px; font-weight:800; margin-top:4px; }
.as-flow { display:flex; align-items:center; justify-content:center; gap:20px; margin-top:34px; }
.as-step { font-size:30px; font-weight:800; padding:18px 30px; border-radius:99px; background:var(--card); border:2px solid var(--card-border); box-shadow:var(--shadow); }
.as-step.wa { background:#25d366; color:#fff; border-color:#25d366; }
.as-arrow { font-size:40px; font-weight:900; color:var(--em); }
</style>
"""


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    head = kinetic_words(f"{sid}h", cfg.get("title", "[red:₹20,000] on ads"), st + 0.05, 0.20, tweens)
    steps = cfg.get("spend_steps", ["₹0", "₹3,850", "₹9,400", "₹15,200", "₹20,000"])
    span = max(1.6, min(3.2, dur - 1.6))
    nums = []
    for i, s in enumerate(steps):
        last = " last" if i == len(steps) - 1 else ""
        nums.append(f'<i class="asn{i}{last}">{html.escape(s)}</i>')
        t_on = st + 0.45 + i * span / max(1, len(steps) - 1)
        tweens.append(f'tl.fromTo("#sc-{sid} .asn{i}", {{opacity:0, y:22}}, {{opacity:1, y:0, duration:0.12}}, {t_on:.2f});')
        add_sfx(ctx, "tick", t_on, vol=0.40)
        if i < len(steps) - 1:
            t_off = st + 0.45 + (i + 1) * span / max(1, len(steps) - 1)
            tweens.append(f'tl.to("#sc-{sid} .asn{i}", {{opacity:0, y:-22, duration:0.10}}, {t_off - 0.02:.2f});')
    add_sfx(ctx, "ding", st + 0.45 + span, vol=0.45)

    heights = cfg.get("bars", [28, 42, 38, 60, 74, 92])
    bars = []
    for i, h in enumerate(heights):
        bars.append(f'<div class="as-bar asb{i}" style="height:{int(h)}%"></div>')
        tweens.append(f'tl.fromTo("#sc-{sid} .asb{i}", {{scaleY:0}}, {{scaleY:1, duration:0.45, ease:"power3.out"}}, {st + 0.5 + i * span / len(heights):.2f});')

    stats = cfg.get("stats", [{"label": "Ad clicks", "value": "1,284"}, {"label": "WhatsApp chats", "value": "312"}])[:2]
    stats_html = "".join(
        f'<div class="as-stat ass{i}"><span>{html.escape(s["label"])}</span><b>{html.escape(s["value"])}</b></div>'
        for i, s in enumerate(stats)
    )
    for i in range(len(stats)):
        tweens.append(f'tl.fromTo("#sc-{sid} .ass{i}", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:0.3}}, {st + 0.9 + i * 0.3:.2f});')

    flow = cfg.get("flow", ["👆 Ad click", "💬 WhatsApp"])
    t_flow = st + 0.45 + span + 0.15
    flow_html = (
        f'<div class="as-flow"><div class="as-step asf0">{html.escape(flow[0])}</div>'
        f'<div class="as-arrow asa">→</div><div class="as-step wa asf1">{html.escape(flow[1])}</div></div>'
    )
    tweens.append(f'tl.fromTo("#sc-{sid} .asf0", {{opacity:0, scale:0.8}}, {{opacity:1, scale:1, duration:0.25, ease:"back.out(1.8)"}}, {t_flow:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .asa", {{opacity:0, x:-20}}, {{opacity:1, x:0, duration:0.2}}, {t_flow + 0.25:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .asf1", {{opacity:0, scale:0.8}}, {{opacity:1, scale:1, duration:0.25, ease:"back.out(1.8)"}}, {t_flow + 0.4:.2f});')
    add_sfx(ctx, "click", t_flow, vol=0.5)
    add_sfx(ctx, "pop_soft", t_flow + 0.4, vol=0.45)

    inner = f'''{CSS}
    <div class="head-stack"><div class="h-line">{head}</div></div>
    <div class="as-card">
      <div class="as-top"><b>{html.escape(cfg.get("card_title", "Ads Manager"))}</b>
        <div class="as-chips"><span class="as-chip ig">Instagram</span><span class="as-chip fb">Facebook</span></div></div>
      <div class="as-lbl">{html.escape(cfg.get("spend_label", "Amount spent · this month"))}</div>
      <div class="as-num">{"".join(nums)}</div>
      <div class="as-bars">{"".join(bars)}</div>
      <div class="as-stats">{stats_html}</div>
    </div>
    {flow_html}'''
    tweens.append(f'tl.fromTo("#sc-{sid} .as-card", {{opacity:0, y:40}}, {{opacity:1, y:0, duration:0.35, ease:"power3.out"}}, {st + 0.12:.2f});')
    return wrap_scene(sid, st, dur, inner, tweens, enter=cfg.get("enter", "right"))

"""Scene block: wabsyin_scan — AI Agent intent detection + 3-shield data scan beam."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    head = kinetic_words(sid, cfg.get("title", "AI Agent [em:Data Check]"), st + 0.05, 0.24, tweens)

    cards = cfg.get("cards", [])[:3]
    cards_html = []
    for idx, c in enumerate(cards, start=1):
        when = st + 0.95 + (idx - 1) * 0.55
        add_sfx(ctx, "tick", when, vol=0.42)
        cards_html.append(f'''      <div class="mk-card ws{idx}" style="padding:28px 28px;">
        <div class="mk-ico" style="width:78px;height:78px;font-size:40px;">{html.escape(c.get("icon", "📦"))}</div>
        <div class="mk-txt"><b style="font-size:31px;">{html.escape(c.get("title", ""))}</b><span style="font-size:24px;">{html.escape(c.get("value", ""))}</span></div>
        <div class="mk-badge check">✓</div>
      </div>''')
        tweens.append(f'tl.fromTo("#sc-{sid} .ws{idx}", {{opacity:0, x:-36, scale:0.95}}, {{opacity:1, x:0, scale:1, duration:0.32, ease:"back.out(1.6)"}}, {when:.2f});')

    intent_txt = html.escape(cfg.get("intent", "Intent: Check Status"))
    add_sfx(ctx, "switch", st + 0.45, vol=0.40)

    inner = f'''    <div class="head-stack"><div class="h-line">{head}</div></div>
    <div style="width:100%;max-width:860px;display:flex;flex-direction:column;align-items:center;gap:22px;">
      <div class="ws-bot" style="width:146px;height:146px;border-radius:50%;background:linear-gradient(135deg,var(--em),var(--blue));color:#fff;font-size:70px;display:flex;align-items:center;justify-content:center;box-shadow:0 20px 48px rgba(37,99,235,0.30);">🤖</div>
      <div class="ws-intent" style="background:var(--em);color:#fff;padding:14px 32px;border-radius:99px;font-size:27px;font-weight:700;">{intent_txt}</div>
      <div style="width:100%;display:flex;flex-direction:column;gap:18px;margin-top:10px;">
{"".join(cards_html)}
      </div>
    </div>'''

    tweens.append(f'tl.fromTo("#sc-{sid} .ws-bot", {{opacity:0, scale:0.5}}, {{opacity:1, scale:1, duration:0.38, ease:"back.out(1.9)"}}, {st + 0.15:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .ws-intent", {{opacity:0, y:16}}, {{opacity:1, y:0, duration:0.28}}, {st + 0.48:.2f});')
    tweens.append(f'tl.to("#sc-{sid} .ws-bot", {{scale:1.08, duration:{max(0.4, dur - 1.2):.2f}, ease:"sine.inOut"}}, {st + 0.9:.2f});')

    return wrap_scene(sid, st, dur, inner, tweens, enter=cfg.get("enter", "left"))

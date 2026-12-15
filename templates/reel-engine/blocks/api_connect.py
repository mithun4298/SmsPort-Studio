"""Scene block: api_connect — SMSPort brand card with pending->connected status flip."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    head = kinetic_words(sid, cfg.get("title", "[em:Sahi] tarika dekho."), st + 0.05, 0.25, tweens)
    add_sfx(ctx, "swoosh_in", st, vol=0.40)
    add_sfx(ctx, "switch", st + 1.35, vol=0.45)

    inner = f'''    <div class="head-stack"><div class="h-line">{head}</div></div>
    <div class="sol-card">
      <img class="sol-logo" src="assets/logo-wide.png" alt="SMSPort" />
      <h2>{html.escape(cfg.get("card_title", "Official WhatsApp Business API"))}</h2>
      <div class="status-flip">
        <span class="sf sf-pending">{html.escape(cfg.get("pending_text", "● Connecting..."))}</span>
        <span class="sf sf-ok">{html.escape(cfg.get("ready_text", "✓ Connected · Meta Approved"))}</span>
      </div>
    </div>'''

    tweens.append(f'tl.fromTo("#sc-{sid} .sol-card", {{opacity:0, y:34, scale:0.94}}, {{opacity:1, y:0, scale:1, duration:0.4, ease:"back.out(1.5)"}}, {st + 0.28:.2f});')
    tweens.append(f'tl.to("#sc-{sid} .sf-pending", {{opacity:0, duration:0.15}}, {st + 1.35:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .sf-ok", {{opacity:0, scale:0.86}}, {{opacity:1, scale:1, duration:0.3, ease:"back.out(1.8)"}}, {st + 1.45:.2f});')
    tweens.append(f'tl.to("#sc-{sid} .sol-card", {{y:-10, scale:1.02, duration:{max(0.4, dur - 1.9):.2f}, ease:"sine.inOut"}}, {st + 1.75:.2f});')

    return wrap_scene(sid, st, dur, inner, tweens, enter="right")

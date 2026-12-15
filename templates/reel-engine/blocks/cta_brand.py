"""Scene block: cta_brand — kinetic closing headline + CTA pill + Follow/Bell + SMSPort logo."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    head = kinetic_words(sid, cfg.get("title", "Business ab [em:smart hai.]"), st + 0.05, 0.24, tweens)

    add_sfx(ctx, "click", st + 1.50, vol=0.50)
    add_sfx(ctx, "ding", st + 1.95, vol=0.40)

    website = html.escape(cfg.get("website", ctx["brand"]["website"]))
    btn_text = html.escape(cfg.get("button", "Start Free Today →"))
    follow_text = html.escape(cfg.get("follow", "✓ Following"))

    inner = f'''    <div class="head-stack"><div class="h-line">{head}</div></div>
    <div class="cta-pills">
      <div class="cp-btn cp1">{btn_text}</div>
      <div class="cp-row">
        <div class="cp-btn cp2 active">{follow_text}</div>
        <div class="cp-bell">🔔</div>
      </div>
    </div>
    <div class="cta-brand">
      <img src="assets/logo-wide.png" alt="SMSPort" />
      <span>{website}</span>
    </div>'''

    tweens.append(f'tl.fromTo("#sc-{sid} .cp1", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.32}}, {st + 0.85:.2f});')
    tweens.append(f'tl.to("#sc-{sid} .cp1", {{scale:1.05, duration:0.45, ease:"sine.inOut"}}, {st + 2.60:.2f});')
    tweens.append(f'tl.to("#sc-{sid} .cp1", {{scale:1.0, duration:0.45, ease:"sine.inOut"}}, {st + 3.05:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .cp2", {{opacity:0, scale:0.88}}, {{opacity:1, scale:1, duration:0.32, ease:"back.out(1.8)"}}, {st + 1.45:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .cp-bell", {{opacity:0, scale:0.5, rotation:-18}}, {{opacity:1, scale:1, rotation:0, duration:0.35, ease:"back.out(2)"}}, {st + 1.90:.2f});')
    tweens.append(f'tl.to("#sc-{sid} .cp-bell", {{rotation:14, duration:0.15}}, {st + 2.35:.2f});')
    tweens.append(f'tl.to("#sc-{sid} .cp-bell", {{rotation:-10, duration:0.15}}, {st + 2.50:.2f});')
    tweens.append(f'tl.to("#sc-{sid} .cp-bell", {{rotation:0, duration:0.15}}, {st + 2.65:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .cta-brand", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.4}}, {st + 2.15:.2f});')

    return wrap_scene(sid, st, dur, inner, tweens, enter="zoom")

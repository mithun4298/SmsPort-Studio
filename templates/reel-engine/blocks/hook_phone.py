"""Scene block: hook_phone — problem headline + WhatsApp phone + missed alert + toasts."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    headline = kinetic_words(f"{sid}a", cfg.get("title", ""), st + 0.05, 0.25, tweens)
    sub_text = cfg.get("subtitle", "")
    sub_html = ""
    if sub_text:
        sub_html = f'<div class="h-line l2">{kinetic_words(f"{sid}b", sub_text, st + 0.85, 0.25, tweens)}</div>'

    toasts_html = []
    for idx, t in enumerate(cfg.get("toasts", [])[:3], start=1):
        initial = html.escape(t.get("badge", "A"))
        msg = html.escape(t.get("text", ""))
        toasts_html.append(f'<div class="tp tp{idx}"><b>{initial}</b> {msg}</div>')
        when = st + 1.5 + (idx - 1) * 0.45
        add_sfx(ctx, "pop_soft", when)
        direction = -40 if idx % 2 else 40
        tweens.append(
            f'tl.fromTo("#sc-{sid} .tp{idx}", {{opacity:0, x:{direction}}}, '
            f'{{opacity:1, x:0, duration:0.28, ease:"back.out(1.5)"}}, {when:.2f});'
        )

    add_sfx(ctx, "pop", st + 0.15)
    add_sfx(ctx, "error", st + 1.05, vol=0.45)

    inner = f'''    <div class="head-stack">
      <div class="h-line l1">{headline}</div>
      {sub_html}
    </div>
    <div class="vx-phone">
      <div class="vp-notch"></div>
      <div class="vp-bar"><span>{html.escape(cfg.get("phone_title", "SMSPort Business"))}</span><b>WhatsApp</b></div>
      <div class="vp-body">
        <div class="chat-in">{html.escape(cfg.get("chat_msg", "Hi, details chahiye!"))}</div>
        <div class="missed-banner">
          <div class="mb-ico">!</div>
          <b>{html.escape(cfg.get("alert_title", "Calls Missed Today"))}</b>
          <span>{html.escape(cfg.get("alert_sub", "Slow replies · Leads lost"))}</span>
        </div>
        <div class="toast-pile">{"".join(toasts_html)}</div>
      </div>
    </div>'''

    tweens.append(f'tl.fromTo("#sc-{sid} .vx-phone", {{opacity:0, y:45, scale:0.95}}, {{opacity:1, y:0, scale:1, duration:0.4, ease:"power3.out"}}, {st + 0.15:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .chat-in", {{opacity:0, x:-24}}, {{opacity:1, x:0, duration:0.28}}, {st + 0.5:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .missed-banner", {{opacity:0, scale:0.86}}, {{opacity:1, scale:1, duration:0.32, ease:"back.out(1.7)"}}, {st + 1.0:.2f});')
    for k, dx in enumerate((-7, 7, -5, 5, 0)):
        tweens.append(f'tl.to("#sc-{sid} .missed-banner", {{x:{dx}, duration:0.06}}, {st + 1.38 + k * 0.06:.2f});')
    tweens.append(f'tl.to("#sc-{sid} .vx-phone", {{y:-8, duration:{max(0.5, dur - 1.2):.2f}, ease:"sine.inOut"}}, {st + 1.0:.2f});')

    return wrap_scene(sid, st, dur, inner, tweens, enter="up")

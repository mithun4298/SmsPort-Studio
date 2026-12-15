"""Scene block: whatsapp_flow — interactive chat + cursor click ripple + confirmation."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    head = kinetic_words(sid, cfg.get("title", "[em:1-Tap] Auto Flow"), st + 0.05, 0.24, tweens)

    slots = cfg.get("slots", ["11:00 AM", "5:30 PM", "7:00 PM"])
    active_idx = int(cfg.get("active_idx", 1))
    slots_html = "".join(
        f'<div class="bs{" target" if i == active_idx else ""}">{html.escape(s)}</div>'
        for i, s in enumerate(slots)
    )

    add_sfx(ctx, "pop_soft", st + 0.42)
    add_sfx(ctx, "click", st + 1.85, vol=0.55)
    add_sfx(ctx, "confirm", st + 2.40, vol=0.45)

    inner = f'''    <div class="head-stack"><div class="h-line">{head}</div></div>
    <div class="bot-card">
      <div class="bc-head"><span>{html.escape(cfg.get("bot_name", "SMSPort Bot"))}</span><em>{html.escape(cfg.get("bot_badge", "Bot Active"))}</em></div>
      <div class="bc-msg user">{html.escape(cfg.get("user_msg", "Hi, details chahiye!"))}</div>
      <div class="bc-slots">{slots_html}</div>
      <div class="bc-confirm">
        <b>{html.escape(cfg.get("confirm_title", "✅ Confirmed!"))}</b>
        <span>{html.escape(cfg.get("confirm_sub", "Auto-reply & reminder active"))}</span>
      </div>
      <div class="vx-cursor" id="vx-cur-{sid}">👆</div>
      <div class="vx-ripple" id="vx-rip-{sid}"></div>
    </div>'''

    tweens.append(f'tl.fromTo("#sc-{sid} .bot-card", {{opacity:0, y:34, scale:0.96}}, {{opacity:1, y:0, scale:1, duration:0.35}}, {st + 0.15:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .bc-msg", {{opacity:0, x:24}}, {{opacity:1, x:0, duration:0.28}}, {st + 0.42:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .bc-slots", {{opacity:0, y:18}}, {{opacity:1, y:0, duration:0.3}}, {st + 0.90:.2f});')
    tweens.append(f'tl.fromTo("#vx-cur-{sid}", {{opacity:0, x:140, y:90}}, {{opacity:1, x:0, y:0, duration:0.45, ease:"power2.out"}}, {st + 1.35:.2f});')
    tweens.append(f'tl.to("#vx-cur-{sid}", {{scale:0.82, duration:0.1}}, {st + 1.85:.2f});')
    tweens.append(f'tl.to("#sc-{sid} .bs.target", {{scale:1.08, duration:0.18, ease:"back.out(2)"}}, {st + 1.87:.2f});')
    tweens.append(f'tl.fromTo("#vx-rip-{sid}", {{opacity:0.9, scale:0.2}}, {{opacity:0, scale:2.4, duration:0.45}}, {st + 1.87:.2f});')
    tweens.append(f'tl.to("#vx-cur-{sid}", {{opacity:0, duration:0.18}}, {st + 2.20:.2f});')
    tweens.append(f'tl.fromTo("#sc-{sid} .bc-confirm", {{opacity:0, y:24, scale:0.94}}, {{opacity:1, y:0, scale:1, duration:0.36, ease:"back.out(1.6)"}}, {st + 2.40:.2f});')
    tweens.append(f'tl.to("#sc-{sid} .bot-card", {{y:-10, duration:{max(0.4, dur - 2.7):.2f}, ease:"sine.inOut"}}, {st + 2.6:.2f});')

    return wrap_scene(sid, st, dur, inner, tweens, enter="up")

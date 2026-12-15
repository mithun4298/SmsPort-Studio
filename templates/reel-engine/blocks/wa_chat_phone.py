"""Scene block: wa_chat_phone — authentic WhatsApp mobile screen with real doodle chat UI."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    header_html = ""
    if cfg.get("hero_time"):
        t_val = html.escape(cfg["hero_time"])
        parts = t_val.split()
        main_t = parts[0]
        ampm = f"<small>{parts[1]}</small>" if len(parts) > 1 else ""
        header_html = f'<div class="wa-hero-time">{main_t}{ampm}</div>'
        tweens.append(
            f'tl.fromTo("#sc-{sid} .wa-hero-time", {{opacity:0, scale:0.8}}, '
            f'{{opacity:1, scale:1, duration:0.35, ease:"back.out(1.7)"}}, {st + 0.1:.2f});'
        )
    elif cfg.get("top_kicker"):
        kicker = html.escape(cfg["top_kicker"])
        k_style = f' style="color:{html.escape(cfg["kicker_color"])}"' if cfg.get("kicker_color") else ""
        header_html = f'<div class="wa-kicker"{k_style}>{kicker}</div>'
        add_sfx(ctx, "pop", st + 0.12, vol=0.55)
        tweens.append(
            f'tl.fromTo("#sc-{sid} .wa-kicker", {{opacity:0, scale:0.65, y:-16}}, '
            f'{{opacity:1, scale:1, y:0, duration:0.34, ease:"back.out(1.9)"}}, {st + 0.1:.2f});'
        )

    msgs = cfg.get("messages", [])[:4]
    msgs_html = []
    for idx, m in enumerate(msgs, start=1):
        side = "out" if m.get("from", "out") == "out" else "in"
        text = html.escape(m.get("text", ""))
        mtime = html.escape(m.get("time", "3:02"))
        ticks = '<span class="wa-ticks">✓✓</span>' if side == "out" else ""
        msgs_html.append(
            f'<div class="wa-bub {side} wm{idx}">{text}'
            f'<div class="wa-meta"><span>{mtime}</span>{ticks}</div></div>'
        )
        when = st + 0.45 + (idx - 1) * 0.72
        add_sfx(ctx, "pop_soft" if side == "out" else "ding", when, vol=0.45)
        dx = 26 if side == "out" else -26
        tweens.append(
            f'tl.fromTo("#sc-{sid} .wm{idx}", {{opacity:0, x:{dx}, scale:0.95}}, '
            f'{{opacity:1, x:0, scale:1, duration:0.30, ease:"back.out(1.5)"}}, {when:.2f});'
        )

    caption_html = ""
    if cfg.get("bottom_caption"):
        cap_kw = kinetic_words(f"{sid}c", cfg["bottom_caption"], st + 1.1, 0.24, tweens)
        caption_html = f'<div class="wa-caption">{cap_kw}</div>'

    phone_style = f' style="height:{int(cfg["phone_height"])}px"' if cfg.get("phone_height") else ""
    contact = html.escape(cfg.get("contact", "SMSPort Desk"))
    initials = html.escape(cfg.get("initials", "SP"))
    status = html.escape(cfg.get("status", "online"))

    inner = f'''    {header_html}
    <div class="wa-phone"{phone_style}>
      <div class="wa-screen">
        <div class="wa-statusbar">
          <span>9:41</span>
          <div class="wa-cam"></div>
          <span>5G ▂▄▆</span>
        </div>
        <div class="wa-header">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#0f172a" stroke-width="2.4"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>
          <div class="wa-avatar">{initials}</div>
          <div class="wa-contact"><b>{contact}</b><span>{status}</span></div>
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#0f172a" stroke-width="2"><rect x="2" y="6" width="14" height="12" rx="2"/><polygon points="22 8 16 12 22 16 22 8"/></svg>
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#0f172a" stroke-width="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2A19.8 19.8 0 0 1 3.09 5.18 2 2 0 0 1 5.1 3h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L9.1 10.9a16 16 0 0 0 6 6l1.26-1.26a2 2 0 0 1 2.11-.45c.9.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
        </div>
        <div class="wa-wall">
          <div class="wa-today">Today</div>
          {"".join(msgs_html)}
        </div>
        <div class="wa-inputbar">
          <div class="wa-input-pill"><span>☺ Message</span><span>📎  📷</span></div>
          <div class="wa-mic">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2.2"><rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0M12 19v3"/></svg>
          </div>
        </div>
      </div>
    </div>
    {caption_html}'''

    tweens.append(f'tl.fromTo("#sc-{sid} .wa-phone", {{opacity:0, y:36, scale:0.95}}, {{opacity:1, y:0, scale:1, duration:0.38, ease:"power3.out"}}, {st + 0.14:.2f});')
    tweens.append(f'tl.to("#sc-{sid} .wa-phone", {{y:-8, duration:{max(0.5, dur - 1.0):.2f}, ease:"sine.inOut"}}, {st + 0.85:.2f});')

    return wrap_scene(sid, st, dur, inner, tweens, enter=cfg.get("enter", "up"))

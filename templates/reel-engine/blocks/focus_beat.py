"""Scene block: focus_beat — full-frame kinetic motion beats (statement, orbital AI, proof)."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene

BOT_SVG = (
    '<svg width="128" height="128" viewBox="0 0 64 64" fill="none" stroke="#0f172a" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M32 10v8M26 10h6"/><rect x="14" y="18" width="36" height="28" rx="8"/><path d="M9 30v4M55 30v4"/><path d="M25 29v5M39 29v5"/></svg>'
)
BULB_SVG = (
    '<svg width="78" height="78" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M9 18h6M10 22h4M15.09 14c.18-.98.65-1.74 1.41-2.5A4.65 4.65 0 0 0 18 8 6 6 0 0 0 6 8c0 1 .23 2.23 1.5 3.5A4.61 4.61 0 0 1 8.91 14"/></svg>'
)


def _render_chips(sid: str, chips: list[str], start_t: float, tweens: list[str], ctx: dict) -> str:
    if not chips:
        return ""
    out = []
    for idx, ch in enumerate(chips[:3], start=1):
        cls = " accent" if idx == 2 else ""
        when = start_t + (idx - 1) * 0.25
        add_sfx(ctx, "pop_soft", when, vol=0.38)
        out.append(f'<div class="fb-chip{cls} fbc{idx}">{html.escape(ch)}</div>')
        tweens.append(
            f'tl.fromTo("#sc-{sid} .fbc{idx}", {{opacity:0, y:24, scale:0.86}}, '
            f'{{opacity:1, y:0, scale:1, duration:0.32, ease:"back.out(1.7)"}}, {when:.2f});'
        )
    return f'<div class="fb-chips-row">{"".join(out)}</div>'


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    style = cfg.get("style", "statement")
    enter = cfg.get("enter", "zoom")
    chips = cfg.get("chips", [])

    if style == "orb":
        label = kinetic_words(f"{sid}o", cfg.get("title", ""), st + 0.30, 0.22, tweens)
        tag = f'<div class="fb-tag">{html.escape(cfg["tag"])}</div>' if cfg.get("tag") else ""
        chips_html = _render_chips(sid, chips, st + 0.90, tweens, ctx)
        label_html = f'<div class="fb-statement" style="font-size:52px;">{label}</div>' if cfg.get("title") else ""
        add_sfx(ctx, "pop", st + 0.15, vol=0.45)
        inner = f'''    <div class="fb-orb-wrap">
      {tag}
      <div class="fb-orb-stage">
        <div class="fb-orb-ring-outer"></div>
        <div class="fb-orb-ring-inner"></div>
        <div class="fb-orb">{BOT_SVG}</div>
      </div>
      {label_html}
      {chips_html}
    </div>'''
        tweens.append(f'tl.fromTo("#sc-{sid} .fb-orb", {{opacity:0, scale:0.4}}, {{opacity:1, scale:1, duration:0.46, ease:"back.out(1.8)"}}, {st + 0.1:.2f});')
        tweens.append(f'tl.fromTo("#sc-{sid} .fb-orb-ring-outer", {{opacity:0, scale:0.7, rotation:0}}, {{opacity:1, scale:1, rotation:75, duration:{max(0.6, dur - 0.2):.2f}, ease:"none"}}, {st + 0.1:.2f});')
        tweens.append(f'tl.fromTo("#sc-{sid} .fb-orb-ring-inner", {{opacity:0, scale:0.8, rotation:0}}, {{opacity:1, scale:1, rotation:-60, duration:{max(0.6, dur - 0.2):.2f}, ease:"none"}}, {st + 0.1:.2f});')
    elif style == "proof_card":
        head_html = ""
        if cfg.get("title"):
            head_kw = kinetic_words(f"{sid}h", cfg["title"], st + 0.05, 0.22, tweens)
            head_html = f'<div class="head-stack"><div class="h-line">{head_kw}</div></div>'
        ico = html.escape(cfg.get("icon", "📦"))
        lbl = html.escape(cfg.get("label", "Order"))
        val = html.escape(cfg.get("value", "Out for delivery"))
        chips_html = _render_chips(sid, chips, st + 0.95, tweens, ctx)
        add_sfx(ctx, "tick", st + 0.55, vol=0.50)
        inner = f'''    <div class="fb-stage">
      {head_html}
      <div class="fb-proof">
        <div class="fb-proof-ico">{ico}</div>
        <div class="fb-proof-txt"><small>{lbl}</small><b>{val}</b></div>
      </div>
      {chips_html}
    </div>'''
        tweens.append(f'tl.fromTo("#sc-{sid} .fb-proof", {{opacity:0, y:30, scale:0.92}}, {{opacity:1, y:0, scale:1, duration:0.38, ease:"back.out(1.6)"}}, {st + 0.48:.2f});')
    elif style == "bulb":
        head_kw = kinetic_words(f"{sid}b", cfg.get("title", "[it:Kaam ki baat] lagi?"), st + 0.08, 0.22, tweens)
        add_sfx(ctx, "ding", st + 0.45, vol=0.45)
        inner = f'''    <div class="fb-stage">
      <div class="fb-statement">{head_kw}</div>
      <div class="fb-bulb">{BULB_SVG}</div>
    </div>'''
        tweens.append(f'tl.fromTo("#sc-{sid} .fb-bulb", {{opacity:0, scale:0.4}}, {{opacity:1, scale:1, duration:0.42, ease:"back.out(2.0)"}}, {st + 0.35:.2f});')
        tweens.append(f'tl.to("#sc-{sid} .fb-bulb", {{scale:1.08, duration:{max(0.4, dur - 0.9):.2f}, ease:"sine.inOut"}}, {st + 0.85:.2f});')
    else:
        tag_html = ""
        if cfg.get("tag"):
            tag_html = f'<div class="fb-tag">{html.escape(cfg["tag"])}</div>'
            tweens.append(f'tl.fromTo("#sc-{sid} .fb-tag", {{opacity:0, y:-16, scale:0.9}}, {{opacity:1, y:0, scale:1, duration:0.30, ease:"back.out(1.6)"}}, {st + 0.05:.2f});')
        stmt = kinetic_words(f"{sid}s", cfg.get("title", ""), st + 0.18, 0.22, tweens)
        sub_html = ""
        if cfg.get("subtitle"):
            sub_t = st + float(cfg.get("subtitle_at", 1.2))
            sub_kw = kinetic_words(f"{sid}u", cfg["subtitle"], sub_t, 0.2, tweens)
            sub_html = f'<div class="fb-statement" style="font-size:58px;">{sub_kw}</div>'
        chips_html = _render_chips(sid, chips, st + float(cfg.get("chips_at", 0.95)), tweens, ctx)
        add_sfx(ctx, "pop_soft", st + 0.20, vol=0.42)
        inner = f'''    <div class="fb-stage">
      {tag_html}
      <div class="fb-statement">{stmt}</div>
      <div class="fb-sweep"></div>
      {sub_html}
      {chips_html}
    </div>'''
        tweens.append(f'tl.fromTo("#sc-{sid} .fb-sweep", {{scaleX:0, opacity:0}}, {{scaleX:1, opacity:1, duration:0.55, ease:"power2.out"}}, {st + 0.65:.2f});')

    return wrap_scene(sid, st, dur, inner, tweens, enter=enter)

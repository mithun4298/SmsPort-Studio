"""Scene block: cta_actions — full-frame CTA headline, action pill stack & SMSPort logo."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene

ICONS = {
    "save": '<svg width="38" height="38" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2.4"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>',
    "share": '<svg width="38" height="38" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2.4"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>',
    "follow": '<svg width="38" height="38" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2.4"><path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="8.5" cy="7" r="4"/><line x1="20" y1="8" x2="20" y2="14"/><line x1="23" y1="11" x2="17" y2="11"/></svg>',
    "go": '<svg width="38" height="38" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2.4"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>',
}


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    top_html = ""
    if cfg.get("top_title"):
        top_kw = kinetic_words(f"{sid}top", cfg["top_title"], st + 0.05, 0.20, tweens)
        top_html = f'<div class="ca-head">{top_kw}</div>'

    actions = cfg.get("actions", [
        {"icon": "save", "label": "Save"},
        {"icon": "share", "label": "Share"},
        {"icon": "follow", "label": "Follow"},
    ])[:3]

    pills = []
    for idx, act in enumerate(actions, start=1):
        when = st + 0.35 + (idx - 1) * 0.28
        add_sfx(ctx, "pop_soft", when, vol=0.45)
        ico = ICONS.get(act.get("icon", "go"), ICONS["go"])
        lbl = html.escape(act.get("label", ""))
        pills.append(f'<div class="ca-pill cap{idx}">{ico}<span>{lbl}</span></div>')
        tweens.append(
            f'tl.fromTo("#sc-{sid} .cap{idx}", {{opacity:0, y:26, scale:0.9}}, '
            f'{{opacity:1, y:0, scale:1, duration:0.34, ease:"back.out(1.7)"}}, {when:.2f});'
        )

    cap_text = cfg.get("title", "Apne [it:business] wale dost ko bhejiye.")
    cap_kw = kinetic_words(f"{sid}c", cap_text, st + 1.15, 0.22, tweens)
    website = html.escape(cfg.get("website", ctx["brand"]["website"]))
    add_sfx(ctx, "ding", st + 1.55, vol=0.40)

    inner = f'''    {top_html}
    <div class="ca-stack">{"".join(pills)}</div>
    <div class="ca-caption">{cap_kw}</div>
    <div class="ca-brand">
      <img src="assets/logo-wide.png" alt="SMSPort" />
      <span>{website}</span>
    </div>'''

    tweens.append(f'tl.fromTo("#sc-{sid} .ca-brand", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:0.35}}, {st + 1.50:.2f});')
    return wrap_scene(sid, st, dur, inner, tweens, enter=cfg.get("enter", "up"))

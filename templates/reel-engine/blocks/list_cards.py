"""Scene block: list_cards — 2 to 4 staggered problem/benefit cards."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    head = kinetic_words(sid, cfg.get("title", ""), st + 0.05, 0.24, tweens)

    items = cfg.get("items", [])
    cards = []
    span = max(0.55, (dur - 0.9) / max(1, len(items)))
    for idx, it in enumerate(items, start=1):
        status = it.get("status", "check")
        badge_sym = "✕" if status == "x" else "✓"
        badge_cls = "x" if status == "x" else "check"
        cards.append(f'''      <div class="mk-card mk{idx}">
        <div class="mk-ico">{html.escape(it.get("icon", "✓"))}</div>
        <div class="mk-txt"><b>{html.escape(it.get("title", ""))}</b><span>{html.escape(it.get("sub", ""))}</span></div>
        <div class="mk-badge {badge_cls}">{badge_sym}</div>
      </div>''')
        when = st + 0.45 + (idx - 1) * min(0.95, span)
        add_sfx(ctx, "pop", when)
        tweens.append(f'tl.fromTo("#sc-{sid} .mk{idx}", {{opacity:0, y:34, scale:0.95}}, {{opacity:1, y:0, scale:1, duration:0.34, ease:"back.out(1.5)"}}, {when:.2f});')

    tweens.append(f'tl.to("#sc-{sid} .mistake-list", {{y:-8, duration:{max(0.5, dur - 1.2):.2f}, ease:"sine.inOut"}}, {st + 1.0:.2f});')

    inner = f'''    <div class="head-stack"><div class="h-line">{head}</div></div>
    <div class="mistake-list">
{"".join(cards)}
    </div>'''
    return wrap_scene(sid, st, dur, inner, tweens, enter="up")

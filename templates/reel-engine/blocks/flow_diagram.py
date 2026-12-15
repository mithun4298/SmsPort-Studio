"""Scene block: flow_diagram — Wabsyin-style connected system nodes & animated beams."""
import html
from helpers import add_sfx, kinetic_words, wrap_scene


def render(sid: str, cfg: dict, st: float, dur: float, ctx: dict) -> str:
    tweens = ctx["tweens"]
    head = kinetic_words(sid, cfg.get("title", "System kaise [em:kaam] karta hai"), st + 0.05, 0.24, tweens)

    nodes = cfg.get("nodes", [])[:3]
    parts = []
    span = max(0.75, (dur - 0.8) / max(1, len(nodes)))
    for idx, n in enumerate(nodes, start=1):
        hl = " highlight" if n.get("highlight") else ""
        parts.append(f'''      <div class="fd-node{hl} fn{idx}">
        <div class="fd-ico">{html.escape(n.get("icon", "⚡"))}</div>
        <div><b>{html.escape(n.get("title", ""))}</b><span>{html.escape(n.get("sub", ""))}</span></div>
      </div>''')
        when = st + 0.35 + (idx - 1) * min(1.0, span)
        add_sfx(ctx, "pop_soft" if idx < len(nodes) else "confirm", when)
        tweens.append(f'tl.fromTo("#sc-{sid} .fn{idx}", {{opacity:0, y:24, scale:0.94}}, {{opacity:1, y:0, scale:1, duration:0.32, ease:"back.out(1.6)"}}, {when:.2f});')
        if idx < len(nodes):
            parts.append(f'      <div class="fd-beam fb{idx}"></div>')
            tweens.append(f'tl.fromTo("#sc-{sid} .fb{idx}", {{scaleY:0, opacity:0}}, {{scaleY:1, opacity:1, duration:0.26, ease:"power2.out"}}, {when + 0.30:.2f});')

    tweens.append(f'tl.to("#sc-{sid} .flow-stack", {{y:-8, duration:{max(0.4, dur - 1.5):.2f}, ease:"sine.inOut"}}, {st + 1.3:.2f});')

    inner = f'''    <div class="head-stack"><div class="h-line">{head}</div></div>
    <div class="flow-stack">
{"".join(parts)}
    </div>'''
    return wrap_scene(sid, st, dur, inner, tweens, enter="up")
